import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from openai import OpenAI
from cerebro import MODEL, parametros_modelo

def leer(nombre):
    p = Path("data") / nombre
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []

def main():
    educacion = leer("educacion.jsonl")
    originales = {x["pregunta"] for x in educacion if "origen" not in x}
    procesadas = {x["origen"] for x in leer("reformulaciones.jsonl")}

    candidatos = [
        x for x in leer("priorizaciones.jsonl")
        if x["decision"] in ("ignorar", "posponer")
        and x["pregunta"] in originales
        and x["pregunta"] not in procesadas
    ]

    if not candidatos:
        print("No hay preguntas para reformular")
        return

    if "--check" in sys.argv:
        print("Candidatas:", len(candidatos))
        for x in candidatos:
            print("-", x["pregunta"])
        return

    cliente = OpenAI(
        base_url="https://api.tokenfactory.nebius.com/v1/",
        api_key=os.environ["NEBIUS_API_KEY"],
        timeout=99.0,
        max_retries=0,
    )

    respuesta = cliente.chat.completions.create(
        model=MODEL,
        **parametros_modelo(),
        messages=[
            {
                "role": "system",
                "content": (
                    "Sos Bicho Investor. Para cada pregunta puntual descartada "
                    "o pospuesta, decidí si puede transformarse en UNA pregunta "
                    "general, aplicable a futuras decisiones de inversión. "
                    "Priorizá utilidad operativa, comisiones, liquidez, riesgo "
                    "y ciberseguridad cuando sean pertinentes. No fuerces "
                    "esas categorías ni inventes una próxima operación. "
                    "Si no hay aprendizaje valioso, devolvé null. "
                    "Respondé solamente JSON: objeto con clave resultados, "
                    "lista de objetos con origen y nueva. Incluí todos los "
                    "orígenes exactamente una vez."
                )
            },
            {
                "role": "user",
                "content": json.dumps(candidatos, ensure_ascii=False)
            }
        ],
        max_tokens=1800,
    )

    datos = json.loads(respuesta.choices[0].message.content or "")
    resultados = datos["resultados"]
    esperadas = {x["pregunta"] for x in candidatos}
    assert len(resultados) == len(esperadas)
    assert {x["origen"] for x in resultados} == esperadas

    conocidas = {x["pregunta"].casefold() for x in educacion}
    nuevas = []
    fecha = datetime.now(timezone.utc).isoformat()

    for x in resultados:
        pregunta = x["nueva"]
        assert pregunta is None or (isinstance(pregunta, str) and pregunta.strip())
        if pregunta:
            pregunta = pregunta.strip()
            assert pregunta.casefold() not in conocidas, "Pregunta duplicada"
            conocidas.add(pregunta.casefold())
            nuevas.append({"fecha": fecha, "pregunta": pregunta,
                           "estado": "pendiente", "origen": x["origen"]})

    with Path("data/educacion.jsonl").open("a") as f:
        for x in nuevas:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")

    with Path("data/reformulaciones.jsonl").open("a") as f:
        for x in resultados:
            f.write(json.dumps({"fecha": fecha, "modelo": MODEL, **x},
                               ensure_ascii=False) + "\n")
            print("ORIGINAL:", x["origen"])
            print("PROPUESTA:", x["nueva"])

    print("Preguntas nuevas:", len(nuevas))

if __name__ == "__main__":
    main()
