import json, os, sys, re
from decimal import Decimal, localcontext
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from cartera import consultar

DATA = Path(__file__).resolve().parent / "data"
ETH = "0x" + "0" * 40
USDC = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"

def activo(s):
    s = {"ETH": ETH, "USDC": USDC}.get(s.upper(), s)
    if not re.fullmatch("0x[0-9a-fA-F]{40}", s):
        raise ValueError("Direccion invalida")
    return s.lower()

def decimales(token):
    if token == ETH:
        return 18
    r = consultar("https://mainnet.base.org", {"jsonrpc": "2.0", "id": 1,
        "method": "eth_call", "params": [{"to": token, "data": "0x313ce567"}, "latest"]})
    d = int(r["result"], 16)
    if not 0 <= d <= 36:
        raise ValueError("Decimales no admitidos")
    return d

def unidades(cantidad, d):
    n, den = Decimal(cantidad).as_integer_ratio()
    u, resto = divmod(n * 10**d, den)
    if resto or not 0 < u < 2**256:
        raise ValueError("Importe invalido")
    return str(u)

def humano(n, d):
    with localcontext() as ctx:
        ctx.prec = 100
        return format(Decimal(n).scaleb(-d), "f")

def resumir(q, direccion, entrada, salida, cantidad, di, do):
    i, o = q["input"], q["output"]
    if (q["chainId"] != 8453 or q["tradeType"] != "EXACT_INPUT"
        or i["token"].lower() != entrada or i["amount"] != cantidad
        or o["token"].lower() != salida or o["recipient"].lower() != direccion.lower()
        or not 0 < int(o["minimumAmount"]) <= int(o["amount"])):
        raise ValueError("Cotizacion inesperada")
    return {"fecha_utc": datetime.now(timezone.utc).isoformat(), "red": "Base",
        "token_in": entrada, "token_out": salida,
        "importe": humano(cantidad, di), "recibir": humano(o["amount"], do),
        "minimo": humano(o["minimumAmount"], do),
        "gas_eth_estimado": humano(q["gasFee"], 18),
        "impacto_pct": q.get("priceImpact"), "quote_id": q["quoteId"],
        "fallos": q.get("txFailureReasons", [])}

def simular(respuesta, direccion, entrada, cantidad):
    if entrada != ETH or respuesta.get("permitData") or respuesta.get("permitTransaction"):
        raise ValueError("La simulacion inicial requiere ETH nativo")
    t = respuesta["swapTransaction"]
    if (t["chainId"] != 8453 or t["from"].lower() != direccion.lower()
        or t["to"].lower() != "0xd6145b2d3f379919e8cdeda7b97e37c4b2ca9c40"
        or int(t["value"], 16) != int(cantidad)
        or not re.fullmatch("0x([0-9a-fA-F]{2})+", t["data"])
        or respuesta["quote"].get("txFailureReasons")):
        raise ValueError("Transaccion inesperada")
    def rpc(metodo, params):
        r = consultar("https://mainnet.base.org", {"jsonrpc": "2.0", "id": 1,
            "method": metodo, "params": params})
        if "error" in r:
            raise RuntimeError(r["error"])
        return r["result"]
    if int(rpc("eth_chainId", []), 16) != 8453:
        raise ValueError("RPC de otra red")
    tx = {k: t[k] for k in ("from", "to", "value", "data")}
    rpc("eth_call", [tx, "latest"])
    gas = int(rpc("eth_estimateGas", [tx]), 16)
    return {"estado": "sin_reversion", "gas_unidades": gas}

def main():
    simulacion = "--simular" in sys.argv
    if simulacion:
        sys.argv.remove("--simular")

    if sys.argv[1:] == ["--check"]:
        assert unidades("0.001", 18) == "1000000000000000"
        assert humano("1328432", 6) == "1.328432"
        print("OK: conversion de importes, sin red")
        return
    if len(sys.argv) != 4:
        raise SystemExit("Uso: cotizar.py TOKEN_IN TOKEN_OUT IMPORTE")
    entrada, salida = map(activo, sys.argv[1:3])
    if entrada == salida:
        raise ValueError("Activos iguales")
    c = json.loads((DATA / "cartera.json").read_text())
    if c["chain_id"] != 8453:
        raise ValueError("Red incorrecta")
    di, do = decimales(entrada), decimales(salida)
    cantidad = unidades(sys.argv[3], di)
    payload = {"type": "EXACT_INPUT", "amount": cantidad,
        "tokenInChainId": 8453, "tokenOutChainId": 8453,
        "tokenIn": entrada, "tokenOut": salida, "swapper": c["direccion"],
        "slippageTolerance": 0.5, "routingPreference": "BEST_PRICE",
        "protocols": ["V2", "V3", "V4"]}
    req = Request("https://trade-api.gateway.uniswap.org/v1/quote",
        data=json.dumps(payload).encode(), headers={"Content-Type": "application/json",
        "x-api-key": os.environ["UNISWAP_API_KEY"]})
    with urlopen(req, timeout=30) as r:
        respuesta = json.load(r)
    if respuesta["routing"] != "CLASSIC":
        raise ValueError("Ruta no admitida")
    resumen = resumir(respuesta["quote"], c["direccion"], entrada, salida, cantidad, di, do)
    if simulacion:
        resumen["simulacion"] = simular(respuesta, c["direccion"], entrada, cantidad)
    with (DATA / "cotizaciones.jsonl").open("a") as f:
        f.write(json.dumps(resumen) + chr(10))
    print(json.dumps(resumen, indent=2))

if __name__ == "__main__":
    main()
