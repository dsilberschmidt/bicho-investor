import os

import json
import sys
import re
from pathlib import Path
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET
from html import unescape

DESTINO = Path("data/noticias.jsonl")

CANALES = {
    "CGTN": "https://www.cgtn.com/subscribe/rss/section/business.xml",
    "SCMP": "https://www.scmp.com/rss/4/feed",
    "Banco de Rusia": "https://www.cbr.ru/rss/EngRssNews",
    "ESMA": "https://www.esma.europa.eu/rss.xml",
    "SEC": "https://www.sec.gov/news/pressreleases.rss",
}


def extraer(xml, ahora):
    resultados = []
    for item in ET.fromstring(xml).findall("./channel/item"):
        fecha = item.findtext("pubDate", "")
        try:
            publicada = parsedate_to_datetime(fecha)
            if publicada.tzinfo is None:
                publicada = publicada.replace(tzinfo=timezone.utc)
        except (ValueError, TypeError):
            continue

        if not ahora - timedelta(days=3) <= publicada <= ahora:
            continue

        url = item.findtext("link", "").strip()
        if not url.startswith(("https://", "http://")):
            continue

        resultados.append({
            "title": item.findtext("title", ""),
            "url": url,
            "published_date": fecha,
            "content": unescape(re.sub(r"<[^>]+>", "",
                         item.findtext("description", "")))[:1200],
        })

    return resultados[:5]


def main():
    ahora = datetime.now(timezone.utc)
    dia = os.environ.get("BICHO_PERIODO", ahora.date().isoformat())
    previas = [json.loads(x) for x in DESTINO.read_text().splitlines()
               if x.strip()] if DESTINO.exists() else []
    hechas = {r["categoria"] for r in previas if r["dia"] == dia}

    for nombre, url in CANALES.items():
        categoria = "rss:" + nombre

        if categoria in hechas:
            print(nombre, "ya consultado")
            continue

        print(nombre, url)

        if "--check" in sys.argv:
            continue

        try:
            req = Request(url, headers={
                "User-Agent": "BichoInvestor/0.1 (RSS reader)"
            })
            with urlopen(req, timeout=15) as respuesta:
                xml = respuesta.read(2_000_001)

            if len(xml) > 2_000_000:
                raise ValueError("RSS demasiado grande")

            resultados = extraer(xml, ahora)

            if not resultados:
                print("Sin noticias RSS recientes compatibles")
                continue

        except Exception as e:
            print("ERROR:", type(e).__name__, str(e))
            continue

        DESTINO.parent.mkdir(exist_ok=True)
        with DESTINO.open("a", encoding="utf-8") as f:
            f.write(json.dumps({
                "dia": dia,
                "fecha": ahora.isoformat(),
                "categoria": categoria,
                "consulta": url,
                "resultados": resultados
            }, ensure_ascii=False) + "\n")

        print("Noticias:", len(resultados))
        for r in resultados:
            print("-", r["title"], r["published_date"])


if __name__ == "__main__":
    main()
