import json
import sys
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from urllib.request import Request, urlopen

DATA = Path(__file__).resolve().parent / "data"

def consultar(url, payload=None):
    body = None if payload is None else json.dumps(payload).encode()
    req = Request(url, data=body, headers={"Content-Type": "application/json", "User-Agent": "BichoInvestor/1.0"})
    with urlopen(req, timeout=15) as respuesta:
        return json.load(respuesta)

def valorar(c, f):
    r = consultar("https://mainnet.base.org", {"jsonrpc": "2.0", "method": "eth_getBalance", "params": [c["direccion"], "latest"], "id": 1})
    wei = int(r["result"], 16)
    eth = Decimal(wei) / Decimal(10**18)
    k = consultar("https://api.kraken.com/0/public/Ticker?pair=ETHEUR")
    if k["error"]:
        raise RuntimeError(k["error"])
    precio = Decimal(k["result"]["XETHZEUR"]["c"][0])
    valor = eth * precio
    inicial = Decimal(f["capital_inicial_eur"])
    indice = valor / inicial * 100
    return {"fecha_utc": datetime.now(timezone.utc).isoformat(), "direccion": c["direccion"], "red": "Base", "wei": str(wei), "eth": str(eth), "eth_eur": str(precio), "valor_eur": str(valor), "indice": str(indice.quantize(Decimal("0.0001"))), "rentabilidad_pct": str((indice-100).quantize(Decimal("0.0001")))}

def main():
    c = json.loads((DATA / "cartera.json").read_text())
    f = json.loads((DATA / "financiacion.json").read_text())
    if c["chain_id"] != 8453:
        raise ValueError("Red incorrecta")
    if "--check" in sys.argv:
        print("OK: Base, configuracion y financiacion; sin red")
        return
    resultado = valorar(c, f)
    from posiciones import completar
    resultado = completar(resultado, f)
    ref = json.loads((DATA / "referencias.json").read_text())
    k = consultar("https://api.kraken.com/0/public/Ticker?pair=XBTEUR")
    if k["error"]:
        raise RuntimeError(k["error"])
    btc = Decimal(next(iter(k["result"].values()))["c"][0])
    ib = 100 * btc / Decimal(ref["btc_eur"])
    ie = 100 * Decimal(resultado["eth_eur"]) / Decimal(f["eth_eur"])
    resultado["btc_eur"] = str(btc)
    resultado["referencias"] = {
        nombre: str(valor.quantize(Decimal("0.0001")))
        for nombre, valor in {
            "BTC": ib, "ETH": ie, "50_50": (ib + ie) / 2
        }.items()
    }
    if "--guardar" in sys.argv:
        with (DATA / "patrimonio.jsonl").open("a", encoding="utf-8") as archivo:
            archivo.write(json.dumps(resultado) + chr(10))
    print(json.dumps(resultado, indent=2))

if __name__ == "__main__":
    main()
