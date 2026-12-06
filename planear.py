import json
import re
import os
from pathlib import Path
from openai import OpenAI
from cerebro import MODEL, parametros_modelo
from datetime import date, datetime, timezone
from mercados import volumen_diario_eur
from investigar import buscar


registros = [
    json.loads(linea)
    for linea in Path("data/educacion.jsonl").read_text().splitlines()
]

archivo = Path("data/priorizaciones.jsonl")
if not archivo.exists():
    print("Primero hay que evaluar las preguntas con priorizar.py")
    raise SystemExit(0)

decisiones = {}
for linea in archivo.read_text().splitlines():
    if linea.strip():
        d = json.loads(linea)
        decisiones[d["pregunta"]] = d

historial = Path("data/investigaciones.jsonl")
investigaciones = [
    json.loads(linea)
    for linea in historial.read_text().splitlines()
    if linea.strip()
] if historial.exists() else []

investigadas = {
    r["pregunta"] for r in investigaciones
    if r.get("estado") in ("completa","parcial")
}

elegibles = [
    r for r in registros
    if r["estado"] == "pendiente"
    and decisiones.get(r["pregunta"], {}).get("decision") == "estudiar"
    and r["pregunta"] not in investigadas
]

if not elegibles:
    print("Ninguna pregunta aprobada para estudiar. No se investiga.")
    raise SystemExit(0)

pendiente = max(
    elegibles,
    key=lambda r: decisiones[r["pregunta"]]["prioridad"]
)
pregunta = pendiente["pregunta"]
fecha_registro = pendiente["fecha"][:10]

herramientas = [
    {
        "type": "function",
        "function": {
            "name": "volumen_diario_eur",
            "description": "Consulta el volumen diario de un par en Kraken, en euros.",
            "parameters": {
                "type": "object",
                "properties": {
                    "par": {"type": "string", "description": "Código Kraken, por ejemplo USDCEUR"},
                    "fecha": {"type": "string", "description": "Fecha YYYY-MM-DD"}
                },
                "required": ["par", "fecha"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "buscar_web",
            "description": "Busca información adicional en Internet.",
            "parameters": {
                "type": "object",
                "properties": {
                    "consulta": {"type": "string"}
                },
                "required": ["consulta"]
            }
        }
    }
]

client = OpenAI(
    base_url="https://api.tokenfactory.nebius.com/v1/",
    api_key=os.environ["NEBIUS_API_KEY"],
    timeout=99,
    max_retries=0,
)

respuesta = client.chat.completions.create(
    model=MODEL,
    **parametros_modelo(),
    messages=[
        {
            "role": "system",
            "content": "Sos un investigador autónomo. Elegí las herramientas necesarias para responder. No inventes datos."
        },
        {
            "role": "user",
            "content": (
                          f"Pregunta registrada el {fecha_registro}:\n{pregunta}\n"
                           "Interpretá las fechas sin año según el contexto temporal "
                           "de la pregunta. Utilizá códigos Kraken sin barras."
                        ),
        },
    ],
    tools=herramientas,
    tool_choice="required",
    max_tokens=1800,
)

mensaje = respuesta.choices[0].message

print("PREGUNTA:", pregunta)

evidencias = []
ejecucion = datetime.now(timezone.utc).isoformat()

def registrar_evidencia(item):
    registro = {
        "ejecucion": ejecucion,
        "pregunta": pregunta,
        "modelo": MODEL,
        "evidencia": item,
    }
    with Path("data/consultas_investigacion.jsonl").open(
        "a", encoding="utf-8"
    ) as archivo:
        archivo.write(json.dumps(registro, ensure_ascii=False) + "\n")
    evidencias.append(item)

for llamada in (mensaje.tool_calls or [])[:3]:
    nombre = llamada.function.name
    args = json.loads(llamada.function.arguments)

    print("\nHERRAMIENTA:", nombre)
    print("PARÁMETROS:", args)

    if nombre == "buscar_web":
        consulta = args.get("consulta")
        if not isinstance(consulta, str) or not 0 < len(consulta.strip()) <= 400:
            raise ValueError("Consulta web inválida")

        resultados = buscar(consulta)
        fuentes = [
            {
                "titulo": r.get("title", ""),
                "url": r["url"],
                "extracto": r.get("content", "")[:1000],
                "fecha_publicacion": r.get("published_date")
            }
            for r in resultados
            if isinstance(r, dict) and r.get("url")
        ]

        if not fuentes:
            raise RuntimeError("Búsqueda web sin fuentes")

        registrar_evidencia({
            "herramienta": "buscar_web",
            "consulta": consulta,
            "fecha_consulta": date.today().isoformat(),
            "fuentes": fuentes
        })
        print("FUENTES WEB:", len(fuentes))
        continue

    if nombre != "volumen_diario_eur":
        raise RuntimeError(f"Herramienta desconocida: {nombre}")

    par = args.get("par", "")
    fecha = args.get("fecha", "")

    if not isinstance(par, str) or not re.fullmatch(r"[A-Z0-9]+(?:/EUR|EUR)", par):
        raise ValueError(f"Par inválido: {par}")
    par = par.replace("/EUR", "EUR")

    dia = date.fromisoformat(fecha)
    if dia > date.today():
        raise ValueError(f"Fecha futura: {fecha}")

    resultado = volumen_diario_eur(par, fecha)
    print("RESULTADO:", resultado, "EUR")

    if resultado is not None:
        registrar_evidencia({
             "par": par,
             "fecha": fecha,
             "volumen_eur_aprox": resultado,
             "fuente": "Kraken OHLC diario",
         })
    else:
        registrar_evidencia({
            "herramienta": "volumen_diario_eur",
            "par": par,
            "fecha": fecha,
            "estado": "sin_datos",
            "advertencia": "Kraken no devolvio datos; no significa volumen cero"
        })

if not mensaje.tool_calls:
    print("RESPUESTA:", mensaje.content)

if not evidencias:
    raise SystemExit("No se obtuvo evidencia")

esperadas = min(3,len(mensaje.tool_calls or []))
print(f"CONSULTAS REGISTRADAS: {len(evidencias)}/{esperadas}")
if len(evidencias) != esperadas:
    raise RuntimeError("Faltan resultados de herramientas")

informe = client.chat.completions.create(
    model=MODEL,
    **parametros_modelo(),
    messages=[
        {
            "role": "system",
            "content": (
                "Sos Bicho Investor. Respondé utilizando únicamente "
                "la evidencia proporcionada. Distingue hechos de "
                "inferencias. Reconocé lo que no podés concluir."
            ),
        },
        {
            "role": "user",
            "content": (
                f"Pregunta: {pregunta}\n"
                f"Evidencia: {json.dumps(evidencias)}\n"
                "Respondé la pregunta, señalá las limitaciones "
                "y proponé qué investigarías después. "
                "Máximo 150 palabras."
            ),
        },
    ],
    max_tokens=1800,
)

print("\nCONCLUSIÓN DEL BICHO:")
print(informe.choices[0].message.content)

from datetime import datetime, timezone

conclusion = informe.choices[0].message.content or ""
if not conclusion.strip():
    raise RuntimeError("Conclusion vacia")

registro = {
    "fecha": datetime.now(timezone.utc).isoformat(),
    "pregunta": pregunta,
    "modelo": MODEL,
    "estado": "parcial",
    "evidencias": evidencias,
    "conclusion": conclusion,
}

destino = Path("data/investigaciones.jsonl")
with destino.open("a", encoding="utf-8") as archivo:
    archivo.write(json.dumps(registro, ensure_ascii=False) + "\n")

print("INVESTIGACION GUARDADA:", destino)
