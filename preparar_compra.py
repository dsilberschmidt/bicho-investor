import json, os, sys, time, subprocess
from pathlib import Path
from urllib.request import Request, urlopen
from cotizar import activo, decimales, unidades, resumir, ETH, USDC
from cartera import consultar

ROOT = Path(__file__).resolve().parent
ROUTER = "0xd6145b2D3F379919E8CdEda7B97e37c4b2Ca9c40"
WETH = "0x4200000000000000000000000000000000000006"

def pool_directo(q, token, cantidad):
    rutas = q["route"]
    if len(rutas) != 1 or len(rutas[0]) != 1:
        raise ValueError("Por ahora solo rutas V3 directas")
    p = rutas[0][0]
    if (p["type"] != "v3-pool"
        or p["tokenIn"]["address"].lower() != WETH
        or p["tokenOut"]["address"].lower() != token
        or int(p["amountIn"]) != int(cantidad)
        or int(p["amountOut"]) != int(q["output"]["amount"])):
        raise ValueError("Pool inesperado")
    fee = int(p["fee"])
    if not 0 < fee < 1000000:
        raise ValueError("Comision incorrecta")
    return fee

def rpc(m, params):
    return consultar("https://mainnet.base.org",
        {"jsonrpc":"2.0","id":1,"method":m,"params":params})["result"]

def main():
    if sys.argv[1:] == ["--check"]:
        q = {"route": [[{"type":"v3-pool",
            "tokenIn":{"address":WETH},
            "tokenOut":{"address":USDC},
            "amountIn":"100","amountOut":"200","fee":"100"}]],
            "output":{"amount":"200"}}
        assert pool_directo(q, USDC.lower(), "100") == 100
        try:
            pool_directo(q, USDC.lower(), "101")
        except ValueError:
            pass
        else:
            raise AssertionError("Importe incorrecto aceptado")
        print("OK: validacion de pool directo, sin red")
        return
    if len(sys.argv) != 3:
        raise SystemExit("Uso: preparar_compra.py TOKEN IMPORTE_ETH")
    token = activo(sys.argv[1])
    if token in (ETH, WETH):
        raise ValueError("Token de salida incorrecto")
    cantidad = unidades(sys.argv[2], 18)
    c = json.loads((ROOT / "data/cartera.json").read_text())
    if c["chain_id"] != 8453 or int(rpc("eth_chainId", []),16) != 8453:
        raise ValueError("Red incorrecta")
    direccion = c["direccion"]
    payload = {"type":"EXACT_INPUT","amount":cantidad,
        "tokenInChainId":8453,"tokenOutChainId":8453,
        "tokenIn":ETH,"tokenOut":token,"swapper":direccion,
        "slippageTolerance":0.5,"routingPreference":"BEST_PRICE",
        "protocols":["V3"]}
    req = Request("https://trade-api.gateway.uniswap.org/v1/quote",
        data=json.dumps(payload).encode(),
        headers={"Content-Type":"application/json",
                 "x-api-key":os.environ["UNISWAP_API_KEY"]})
    with urlopen(req, timeout=30) as r:
        respuesta = json.load(r)
    q = respuesta["quote"]
    if respuesta["routing"] != "CLASSIC" or q.get("txFailureReasons"):
        raise ValueError("Ruta no admitida")
    resumen = resumir(q,direccion,ETH,token,cantidad,18,decimales(token))
    fee = pool_directo(q,token,cantidad)
    minimo = int(q["output"]["minimumAmount"])
    plazo = int(time.time()) + 300
    codigo = "import sys; from firmante import compra_v3; print(compra_v3(sys.argv[1],sys.argv[2],*map(int,sys.argv[3:])).hex())"
    datos = subprocess.check_output([
        "docker","--context","rootless","run","--rm",
        "--network","none","--read-only","--cap-drop","ALL",
        "--security-opt","no-new-privileges",
        "-e","PYTHONDONTWRITEBYTECODE=1",
        "-v",str(ROOT/"firmante.py")+":/app/firmante.py:ro",
        "bicho-firmante:local","python","-c",codigo,
        direccion,token,str(fee),cantidad,str(minimo),str(plazo)
    ],text=True).strip()
    tx = {"from":direccion,"to":ROUTER,
          "value":hex(int(cantidad)),"data":"0x"+datos}
    rpc("eth_call",[tx,"latest"])
    gas = (int(rpc("eth_estimateGas",[tx]),16)*120+99)//100
    orden = {"resumen":resumen,"fee_pool":fee,
        "minimo_unidades":minimo,"vencimiento":plazo,
        "tx":{**tx,"chainId":8453,
            "nonce":int(rpc("eth_getTransactionCount",[direccion,"pending"]),16),
            "gas":gas,"maxFeePerGas":int(q["maxFeePerGas"]),
            "maxPriorityFeePerGas":int(q["maxPriorityFeePerGas"]),
            "type":2}}
    destino = Path.home()/".bicho-ordenes"
    destino.mkdir(mode=0o700,exist_ok=True)
    p = destino/(str(time.time_ns())+".json")
    with os.fdopen(os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),"w") as f:
        json.dump(orden,f,indent=2)
    print(json.dumps({**resumen,"gas_limite":gas,
        "orden_sin_firma":str(p),"vencimiento":plazo},indent=2))

if __name__ == "__main__":
    main()
