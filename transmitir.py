import json, sys, os, time
from pathlib import Path
from eth_account import Account
from eth_account.typed_transactions import TypedTransaction
from eth_utils import keccak
from hexbytes import HexBytes
from firmar_orden import validar
from cartera import consultar

def verificar(orden, raw):
    direccion = Account.recover_transaction(raw)
    esperado = validar(orden, direccion)
    firmado = TypedTransaction.from_bytes(HexBytes(raw)).as_dict()
    for k, v in esperado.items():
        valor = firmado[k]
        if k == "to":
            valor = "0x" + bytes(valor).hex()
            v = v.lower()
        if valor != v:
            raise ValueError("Firma no coincide: " + k)
    if firmado.get("accessList"):
        raise ValueError("Access list inesperada")
    return direccion

def rpc(m, params):
    r = consultar("https://mainnet.base.org",
        {"jsonrpc":"2.0","id":1,"method":m,"params":params})
    if "error" in r:
        raise RuntimeError(r["error"])
    return r["result"]

def comprobar():
    from firmante import compra_v3, ROUTER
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
    assert verificar(o,firma.raw_transaction)==c.address
    print("OK: transaccion firmada coincide con la orden")

if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        comprobar()
    else:
        raise SystemExit("Transmision todavia deshabilitada")
