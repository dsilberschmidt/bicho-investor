import os

import json
import sys
from pathlib import Path
from datetime import datetime, timezone
from investigar import buscar

DESTINO = Path("data/evidencias_noticias.jsonl")


def leer(p):
    return [json.loads(x) for x in p.read_text().splitlines()
            if x.strip()] if p.exists() else []


def main():
    dia = os.environ.get("BICHO_PERIODO", datetime.now(timezone.utc).date().isoformat())
    selecciones = [
        r for r in leer(Path("data/verificaciones_pendientes.jsonl"))
        if r["dia"] == dia
    ]
    if not selecciones:
        raise SystemExit("Falta la seleccion de hoy")

    hechas = {r["afirmacion"] for r in leer(DESTINO)
              if r["dia"] == dia}
    pendientes = [r for r in selecciones[-1]["seleccion"]
                  if r["afirmacion"] not in hechas]

    if len(pendientes) > 3:
        raise ValueError("Limite diario excedido")

    print("Consultas pendientes:", len(pendientes))

    for r in pendientes:
        print(r["consulta"])
        if "--check" in sys.argv:
            continue

        fuentes = buscar(r["consulta"], max_results=5)
        registro = {
            "dia": dia,
            "fecha": datetime.now(timezone.utc).isoformat(),
            **r,
            "fuentes": fuentes,
        }
        with DESTINO.open("a", encoding="utf-8") as f:
            f.write(json.dumps(registro, ensure_ascii=False) + "\n")

        print("Fuentes:", len(fuentes))
        for fuente in fuentes:
            print("-", fuente.get("title", ""),
                  fuente.get("url", ""))


if __name__ == "__main__":
    main()
