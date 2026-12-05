import json
from urllib.request import urlopen
from datetime import datetime, timezone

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

def cierres_diarios_eur(par, dias=7):
    datos = consultar(f"OHLC?pair={par}&interval=1440")
    velas = next(v for k, v in datos.items() if k != "last")

    return [
        {
            "fecha": datetime.fromtimestamp(
                v[0], timezone.utc
            ).date().isoformat(),
            "cierre_eur": float(v[4]),
        }
        for v in velas[:-1][-dias:]
    ]

def volumen_diario_eur(par, fecha):
    datos = consultar(f"OHLC?pair={par}&interval=1440")
    velas = next(v for k, v in datos.items() if k != "last")

    for v in velas[:-1]:
        dia = datetime.fromtimestamp(
            v[0], timezone.utc
        ).date().isoformat()

        if dia == fecha:
            return round(float(v[5]) * float(v[6]), 2)

    return None
