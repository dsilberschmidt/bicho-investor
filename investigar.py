import os
import json
from pathlib import Path
from urllib.request import Request, urlopen

EDUCACION = Path("data/educacion.jsonl")


def buscar(pregunta, **opciones):
    datos = json.dumps({
        "query": pregunta,
        "search_depth": "basic",
        "max_results": 3,
        **opciones,
    }).encode()

    solicitud = Request(
        "https://api.tavily.com/search",
        data=datos,
        headers={
            "Authorization": "Bearer " + os.environ["TAVILY_API_KEY"],
            "Content-Type": "application/json",
        },
        method="POST",
    )

    with urlopen(solicitud, timeout=30) as respuesta:
        return json.load(respuesta).get("results", [])


if __name__ == "__main__":
    registros = [
        json.loads(linea)
        for linea in EDUCACION.read_text(encoding="utf-8").splitlines()
    ]
    pendientes = [r for r in registros if r["estado"] == "pendiente"]

    if not pendientes:
        raise SystemExit("No hay preguntas pendientes")

    pregunta = pendientes[0]["pregunta"]
    print("INVESTIGANDO:", pregunta)

    for resultado in buscar(pregunta):
        print("\n", resultado["title"])
        print(resultado["url"])
        print(resultado.get("content", "")[:300])
