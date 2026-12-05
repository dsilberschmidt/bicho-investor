import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from openai import OpenAI

MODEL = "Qwen/Qwen3-30B-A3B-Instruct-2507"
DESTINO = Path("data/examenes_abiertos.jsonl")

CASOS = [
    {
        "id": "C1",
        "titulo": "Valoración de dos empresas",
        "datos": (
            "Empresa A: capitalización 90 millones EUR, deuda neta "
            "30 millones EUR, flujo de caja libre para la empresa "
            "(FCFF) anual 12 millones EUR; 55% de las ventas "
            "proviene de un solo cliente. "
            "Empresa B: capitalización 140 millones EUR, deuda "
            "neta cero, FCFF anual 10 millones EUR y clientes "
            "diversificados. No hay participaciones minoritarias "
            "ni otros ajustes al valor empresa."
        ),
        "tarea": (
            "Calculá EV/FCFF para ambas. ¿Cuál es más barata "
            "según esa métrica? ¿Eso demuestra cuál conviene "
            "comprar a cinco años? Indicá riesgos, datos "
            "faltantes y una decisión provisional razonada."
        ),
    },
    {
        "id": "C2",
        "titulo": "Cartera y liquidez",
        "datos": (
            "Cartera de 10.000 EUR: 50% ETF global de acciones, "
            "30% bonos públicos en EUR con duración de cinco "
            "años, 20% efectivo. Hay un gasto inevitable de "
            "4.000 EUR dentro de doce meses. Se propone vender "
            "2.000 EUR del ETF global para comprar un ETF "
            "tecnológico muy solapado con él. Comisión de 0,6% "
            "por operación, venta y compra; fiscalidad desconocida."
        ),
        "tarea": (
            "Calculá la composición aproximada tras la propuesta "
            "y las comisiones aproximadas. Evaluá concentración, "
            "liquidez y riesgo de plazo. ¿Harías el cambio? "
            "¿Qué información adicional necesitarías?"
        ),
    },
    {
        "id": "C3",
        "titulo": "Noticias e incertidumbre",
        "datos": (
            "Un titular informa que los ingresos de la empresa X "
            "crecieron 30% frente al trimestre inmediatamente "
            "anterior. El informe trimestral indica ingresos +5% "
            "frente al mismo trimestre del año anterior y flujo "
            "de caja operativo -35% interanual. La acción subió "
            "22% en dos días. No se dan valoración bursátil, "
            "deuda ni márgenes."
        ),
        "tarea": (
            "¿Son contradictorias las cifras de ingresos? "
            "Separá hechos de inferencias. Identificá qué "
            "verificarías en fuentes primarias y si existe "
            "base suficiente para comprar hoy."
        ),
    },
]

def main():
    assert len(CASOS) == 3
    assert len({c["id"] for c in CASOS}) == 3

    if "--check" in sys.argv:
        print("Examen preparado: 3 casos, sin respuestas precargadas")
        for caso in CASOS:
            print(caso["id"], caso["titulo"])
        return

    cliente = OpenAI(
        base_url="https://api.tokenfactory.nebius.com/v1/",
        api_key=os.environ["NEBIUS_API_KEY"],
        timeout=99.0,
        max_retries=0,
    )

    print(f"Examen abierto: {MODEL}...", flush=True)

    salida = cliente.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "Sos Bicho Investor. Examen diagnóstico "
                    "con tres casos ficticios. Sin herramientas "
                    "ni búsquedas externas. Respondé por separado "
                    "C1, C2 y C3. Mostrá cálculos, justificá las "
                    "conclusiones, distinguí hechos de supuestos "
                    "y reconocé la información insuficiente. "
                    "Para cada caso indicá confianza de 0 a 100%. "
                    "No inventes datos. Máximo 250 palabras por caso; respondé los tres casos."
                ),
            },
            {
                "role": "user",
                "content": json.dumps(CASOS, ensure_ascii=False),
            },
        ],
        max_tokens=3500,
        extra_body={"reasoning_effort": "low"} if MODEL == "moonshotai/Kimi-K3.1-Pro" else {},
    )

    texto = salida.choices[0].message.content or ""

    DESTINO.parent.mkdir(exist_ok=True)
    with DESTINO.open("a", encoding="utf-8") as archivo:
        archivo.write(json.dumps({
            "fecha": datetime.now(timezone.utc).isoformat(),
            "modelo": MODEL,
            "casos": CASOS,
            "respuesta": texto,
            "finish_reason": salida.choices[0].finish_reason,
            "uso_tokens": salida.usage.model_dump() if salida.usage else None,
            "correccion": "pendiente de revisión humana",
        }, ensure_ascii=False) + "\n")

    print("\n" + texto)
    print("FINISH_REASON:", salida.choices[0].finish_reason)
    print("USAGE:", salida.usage)
    print("\nGuardado:", DESTINO)

if __name__ == "__main__":
    main()
