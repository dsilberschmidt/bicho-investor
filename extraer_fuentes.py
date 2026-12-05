import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

URLS = [
    "https://www.bis.org/publ/bppdf/bispap138.pdf",
    "https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr1073.pdf",
]
DESTINO = Path("data/fuentes_extraidas.jsonl")

def main():
    urls = [x for x in sys.argv[1:] if x != "--check"] or URLS
    assert 0 < len(urls) <= 2
    print("Fuentes seleccionadas:", len(urls))
    for url in urls:
        print("-", url)

    if "--check" in sys.argv:
        return

    solicitud = Request(
        "https://api.tavily.com/extract",
        data=json.dumps({
            "urls": urls,
            "extract_depth": "basic"
        }).encode(),
        headers={
            "Authorization": "Bearer " + os.environ["TAVILY_API_KEY"],
            "Content-Type": "application/json",
        },
        method="POST",
    )

    with urlopen(solicitud, timeout=60) as respuesta:
        datos = json.load(respuesta)

    fecha = datetime.now(timezone.utc).isoformat()
    registros = [
        {
            "fecha": fecha,
            "url": r["url"],
            "estado": "extraido",
            "contenido": r.get("raw_content", "")
        }
        for r in datos.get("results", [])
    ]
    registros += [
        {
            "fecha": fecha,
            "url": r["url"],
            "estado": "fallo_extraccion",
            "error": r.get("error", "")
        }
        for r in datos.get("failed_results", [])
    ]

    for r in registros:
        with DESTINO.open("a", encoding="utf-8") as f:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(r["estado"], r["url"],
              "caracteres:", len(r.get("contenido", "")))

    print("Registros guardados:", len(registros))

if __name__ == "__main__":
    main()
