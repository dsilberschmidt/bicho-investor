import os
import json
import sys
from pathlib import Path
from datetime import datetime, timezone
from investigar import buscar

DESTINO = Path("data/noticias.jsonl")
CONSULTAS = {
    "economia": "Global economic news central banks inflation growth",
    "mercados": "Global financial markets stocks bonds currencies crypto news",
    "tecnologia": "Major technology science energy industry developments",
    "geopolitica": "Major international geopolitical events trade policy conflicts",
}


def main():
    dia = os.environ.get("BICHO_PERIODO", datetime.now(timezone.utc).date().isoformat())
    previas = [json.loads(x) for x in DESTINO.read_text().splitlines()
               if x.strip()] if DESTINO.exists() else []
    hechas = {r["categoria"] for r in previas if r["dia"] == dia}
    pendientes = [(k, q) for k, q in CONSULTAS.items() if k not in hechas]

    print("Busquedas pendientes:", len(pendientes))
    for categoria, consulta in pendientes:
        print(categoria, consulta)

    if "--check" in sys.argv:
        return

    DESTINO.parent.mkdir(exist_ok=True)
    for categoria, consulta in pendientes:
        resultados = buscar(consulta, topic="news", time_range="day",
                            max_results=5, filter_by_published_date=True)
        registro = {
            "dia": dia,
            "fecha": datetime.now(timezone.utc).isoformat(),
            "categoria": categoria,
            "consulta": consulta,
            "resultados": resultados,
        }
        with DESTINO.open("a", encoding="utf-8") as f:
            f.write(json.dumps(registro, ensure_ascii=False) + "\n")
        print(categoria, "resultados:", len(resultados))
        for r in resultados:
            print("-", r.get("title", ""), r.get("published_date"))


if __name__ == "__main__":
    main()
