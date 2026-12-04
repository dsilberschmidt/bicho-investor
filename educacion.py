import json
from pathlib import Path

experiencias = Path("data/experiencias.jsonl")
educacion = Path("data/educacion.jsonl")

anteriores = (
    [json.loads(x) for x in educacion.read_text().splitlines()]
    if educacion.exists() else []
)

conocidas = {x["pregunta"].casefold() for x in anteriores}
nuevas = 0

with educacion.open("a", encoding="utf-8") as destino:
    for linea in experiencias.read_text().splitlines():
        experiencia = json.loads(linea)
        respuesta = experiencia["respuesta"]

        if "APRENDER:" not in respuesta:
            continue

        pregunta = respuesta.split("APRENDER:", 1)[1].strip().splitlines()[0]

        if pregunta.casefold() in conocidas:
            continue

        registro = {
            "fecha": experiencia["fecha"],
            "pregunta": pregunta,
            "estado": "pendiente",
        }

        destino.write(json.dumps(registro, ensure_ascii=False) + "\n")
        conocidas.add(pregunta.casefold())
        nuevas += 1

print("Preguntas nuevas:", nuevas)
print("Programa educativo:", len(conocidas), "preguntas")
