import json, sys, time, os
from pathlib import Path
from getpass import getpass
from eth_account import Account
from firmante import compra_v3, ROUTER

def validar(o, direccion):
    t = o["tx"]
    cantidad = int(t["value"], 16)
    plazo = o["vencimiento"]
    token = o["resumen"]["token_out"]
    if (t["chainId"] != 8453 or t["type"] != 2
        or t["from"].lower() != direccion.lower()
        or t["to"].lower() != ROUTER.lower()
        or not 0 < cantidad <= 2*10**15
        or not time.time() < plazo <= time.time()+300
        or not 0 < t["gas"] <= 600000
        or not 0 <= t["maxPriorityFeePerGas"] <= t["maxFeePerGas"]
        or not 0 < t["gas"]*t["maxFeePerGas"] <= 5*10**13
        or t["nonce"] < 0):
        raise ValueError("Orden fuera de limites")
    datos = compra_v3(direccion, token, o["fee_pool"],
        cantidad, o["minimo_unidades"], plazo)
    if t["data"].lower() != "0x"+datos.hex():
        raise ValueError("Instrucciones alteradas")
    return {"chainId":8453, "type":2, "to":ROUTER,
        "value":cantidad, "data":datos, "nonce":t["nonce"],
        "gas":t["gas"], "maxFeePerGas":t["maxFeePerGas"],
        "maxPriorityFeePerGas":t["maxPriorityFeePerGas"]}

def comprobar():
    c = Account.create()
    token = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"
    plazo = int(time.time())+200
    datos = compra_v3(c.address,token,100,10**15,1300000,plazo)
    o = {"resumen":{"token_out":token},"fee_pool":100,
        "minimo_unidades":1300000,"vencimiento":plazo,
        "tx":{"chainId":8453,"type":2,"from":c.address,
        "to":ROUTER,"value":hex(10**15),"data":"0x"+datos.hex(),
        "nonce":0,"gas":200000,"maxFeePerGas":10000000,
        "maxPriorityFeePerGas":1000000}}
    firma = c.sign_transaction(validar(o,c.address))
    assert Account.recover_transaction(firma.raw_transaction)==c.address
    o["tx"]["data"] = "0x00"
    try:
        validar(o,c.address)
    except ValueError:
        print("OK: firma aislada y rechazo de instrucciones alteradas")
    else:
        raise AssertionError("Orden alterada aceptada")

def firmar():
    o = json.loads(Path("/orden.json").read_text())
    k = json.loads(Path("/keystore.json").read_text())
    direccion = "0x"+k["address"].removeprefix("0x")
    t = validar(o,direccion)
    print(json.dumps({"wallet":direccion,
        "token":o["resumen"]["token_out"],
        "importe_wei":t["value"],
        "minimo_token_unidades":o["minimo_unidades"],
        "gas_L2_max_wei":t["gas"]*t["maxFeePerGas"]},indent=2))
    if input("Escribi FIRMAR para autorizar: ") != "FIRMAR":
        raise SystemExit("Cancelado")
    c = Account.from_key(Account.decrypt(k,getpass("Keystore: ")))
    firma = c.sign_transaction(validar(o,c.address))
    os.umask(0o077)
    with Path("/salida/firmada.hex").open("x") as f:
        f.write("0x"+firma.raw_transaction.hex())
    print("Firmada, NO transmitida:", firma.hash.hex())

if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        comprobar()
    elif sys.argv[1:] == ["--firmar"]:
        firmar()
    else:
        raise SystemExit("Modo incorrecto")
