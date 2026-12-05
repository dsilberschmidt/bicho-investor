import json, os, sys
from decimal import Decimal
from pathlib import Path
from urllib.request import Request, urlopen
from cotizar import activo, decimales, humano, resumir, ETH
from cartera import consultar

DATA = Path(__file__).resolve().parent / "data"

def tokens_registrados(registros):
    return sorted({activo(r["token"]) for r in registros
        if r.get("token") and activo(r["token"]) != ETH})

def saldo_token(token, direccion):
    r = consultar("https://mainnet.base.org", {
        "jsonrpc":"2.0","id":1,"method":"eth_call",
        "params":[{"to":token,
            "data":"0x70a08231"+direccion[2:].lower().zfill(64)},
            "latest"]})
    return int(r["result"],16)

def valorar_token(token, saldo, direccion, precio_eth):
    d = decimales(token)
    payload = {"type":"EXACT_INPUT","amount":str(saldo),
        "tokenInChainId":8453,"tokenOutChainId":8453,
        "tokenIn":token,"tokenOut":ETH,"swapper":direccion,
        "slippageTolerance":0.5,"routingPreference":"BEST_PRICE",
        "protocols":["V2","V3","V4"]}
    req = Request("https://trade-api.gateway.uniswap.org/v1/quote",
        data=json.dumps(payload).encode(),
        headers={"Content-Type":"application/json",
                 "x-api-key":os.environ["UNISWAP_API_KEY"]})
    with urlopen(req,timeout=30) as r:
        respuesta = json.load(r)
    if respuesta["routing"] != "CLASSIC":
        raise ValueError("Ruta no admitida")
    q = resumir(respuesta["quote"],direccion,token,ETH,str(saldo),d,18)
    return {"token":token,"cantidad":humano(str(saldo),d),
        "valor_eur":str(Decimal(q["recibir"])*precio_eth),
        "cotizacion":q}

def completar(resultado, financiacion):
    p = DATA/"operaciones.jsonl"
    registros = [json.loads(x) for x in p.read_text().splitlines()
                 if x.strip()] if p.exists() else []
    posiciones = [{"token":ETH,"cantidad":resultado["eth"],
                   "valor_eur":resultado["valor_eur"]}]
    for token in tokens_registrados(registros):
        saldo = saldo_token(token,resultado["direccion"])
        if saldo:
            posiciones.append(valorar_token(token,saldo,
                resultado["direccion"],Decimal(resultado["eth_eur"])))
    total = sum(Decimal(x["valor_eur"]) for x in posiciones)
    indice = total/Decimal(financiacion["capital_inicial_eur"])*100
    resultado.update({"activos":posiciones,"valor_eur":str(total),
        "indice":str(indice.quantize(Decimal("0.0001"))),
        "rentabilidad_pct":str((indice-100).quantize(Decimal("0.0001")))})
    return resultado

if __name__ == "__main__" and sys.argv[1:] == ["--check"]:
    assert tokens_registrados([{"token":"USDC"},{"token":"USDC"}]) == [activo("USDC")]
    assert tokens_registrados([]) == []
    print("OK: identificacion de activos, sin red")
