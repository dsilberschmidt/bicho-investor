import json
from urllib.request import urlopen

API = "https://api.kraken.com/0/public/"

def consultar(endpoint):
    with urlopen(API + endpoint, timeout=30) as r:
        data = json.load(r)
    if data["error"]:
        raise RuntimeError(str(data["error"]))
    return data["result"]

def mercados_eur(limite=12):
    pares = consultar("AssetPairs")
    precios = consultar("Ticker")
    resultado = []

    for codigo, par in pares.items():
        nombre = par.get("wsname", "")
        if not nombre.endswith("/EUR") or codigo not in precios:
            continue

        ticker = precios[codigo]
        resultado.append({
            "par": nombre,
            "precio_eur": float(ticker["c"][0]),
            "volumen_24h_eur_aprox": round(
                float(ticker["v"][1]) * float(ticker["p"][1])
            ),
        })

    return sorted(
        resultado,
        key=lambda x: x["volumen_24h_eur_aprox"],
        reverse=True,
    )[:limite]

if __name__ == "__main__":
    print(json.dumps(mercados_eur(), indent=2))
