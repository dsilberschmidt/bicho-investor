import json, sys, time
from pathlib import Path
from getpass import getpass
from eth_account import Account
from eth_utils import to_checksum_address
from venta import autorizar, vender, llamada, ROUTER_V3, WETH
from transmitir import rpc

USDC = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"
QUOTER = "0x3d4e44Eb1374240CE5F1B871ab261CD16335B76a"
CANTIDAD = 1341660

def datos(o):
    token = to_checksum_address(o["token"])
    cantidad, fee = o["cantidad"], o["fee"]
    if token.lower() in ("0x"+"0"*40,WETH.lower()):
        raise ValueError("Token incorrecto")
    if not 0 < cantidad < 2**256 or not 0 < fee < 1000000:
        raise ValueError("Parametros incorrectos")
    if o["accion"] == "autorizar":
        return token, autorizar(cantidad)
    if o["accion"] == "vender" and o["minimo"] > 0:
        return ROUTER_V3, vender(o["wallet"],token,fee,
            cantidad,o["minimo"],o["plazo"])
    raise ValueError("Accion incorrecta")

def validar(o, direccion):
    t = o["tx"]
    destino, calldata = datos(o)
    if (o["wallet"].lower() != direccion.lower()
        or t["chainId"] != 8453 or t["type"] != 2
        or t["to"].lower() != destino.lower()
        or t["value"] != 0
        or t["data"] != "0x"+calldata.hex()
        or not time.time() < o["plazo"] <= time.time()+300
        or not 0 < t["gas"] <= 600000
        or not 0 <= t["maxPriorityFeePerGas"] <= t["maxFeePerGas"]
        or not 0 < t["gas"]*t["maxFeePerGas"] <= 5*10**13
        or t["nonce"] < 0):
        raise ValueError("Orden incorrecta")
    return t

def call(a, to, data):
    return rpc("eth_call", [
        {"from":a,"to":to,"data":"0x"+data.hex()}, "latest"])

def preparar(accion, token, cantidad, fee):
    token = to_checksum_address(token)
    a = json.load(open("/cartera.json"))["direccion"]
    if int(rpc("eth_chainId",[]),16) != 8453:
        raise ValueError("Red incorrecta")
    saldo = int(call(a,token,llamada("balanceOf(address)",
        ["address"],[a])),16)
    permiso = int(call(a,token,llamada("allowance(address,address)",
        ["address","address"],[a,ROUTER_V3])),16)
    if saldo < cantidad:
        raise ValueError("Saldo insuficiente")
    if accion == "autorizar" and permiso != 0:
        raise ValueError("Ya existe autorizacion")
    minimo = 0
    if accion == "vender":
        if permiso != cantidad:
            raise ValueError("Autorizacion incorrecta")
        ruta = bytes.fromhex(token[2:])+fee.to_bytes(3,"big")+bytes.fromhex(WETH[2:])
        q = call(a,QUOTER,llamada("quoteExactInput(bytes,uint256)",
            ["bytes","uint256"],[ruta,cantidad]))
        minimo = int(q[2:66],16)*995//1000
    o = {"accion":accion,"wallet":a,"cantidad":cantidad,"token":token,"fee":fee,
         "minimo":minimo,"plazo":int(time.time())+300}
    destino, calldata = datos(o)
    tx = {"from":a,"to":destino,"value":"0x0",
          "data":"0x"+calldata.hex()}
    r = rpc("eth_call",[tx,"latest"])
    if accion == "autorizar" and int(r,16) != 1:
        raise ValueError("Autorizacion fallida")
    gas = (int(rpc("eth_estimateGas",[tx]),16)*120+99)//100
    base = int(rpc("eth_getBlockByNumber",["latest",False])["baseFeePerGas"],16)
    propina = int(rpc("eth_maxPriorityFeePerGas",[]),16)
    o["tx"] = {"chainId":8453,"type":2,"to":destino,
        "value":0,"data":tx["data"],"gas":gas,
        "nonce":int(rpc("eth_getTransactionCount",[a,"pending"]),16),
        "maxFeePerGas":2*base+propina,
        "maxPriorityFeePerGas":propina}
    validar(o,a)
    with Path("/salida/orden.json").open("x") as f:
        json.dump(o,f,indent=2)
    print(json.dumps(o,indent=2))

def firmar():
    o = json.load(open("/orden.json"))
    k = json.load(open("/keystore.json"))
    validar(o,"0x"+k["address"].removeprefix("0x"))
    print(json.dumps(o,indent=2))
    if input("Escribi FIRMAR: ") != "FIRMAR":
        raise SystemExit("Cancelado")
    c = Account.from_key(Account.decrypt(k,getpass("Keystore: ")))
    firma = c.sign_transaction(validar(o,c.address))
    with Path("/salida/firmada.hex").open("x") as f:
        f.write("0x"+firma.raw_transaction.hex())
    print("Firmada, NO transmitida:",firma.hash.hex())

if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        from venta import comprobar
        comprobar()
        assert datos({"accion":"autorizar","cantidad":CANTIDAD,"token":USDC,"fee":100})[0] == USDC
        print("OK: preparador de autorizacion y venta")
    elif sys.argv[1:] == ["--firmar"]:
        firmar()
    elif len(sys.argv)==5 and sys.argv[1] in ("autorizar","vender"):
        preparar(sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]))
    else:
        raise SystemExit("Modo incorrecto")
