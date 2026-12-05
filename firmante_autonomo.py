import json, sys, time, os
from pathlib import Path
from getpass import getpass
from eth_account import Account
from firmar_orden import validar as validar_compra
from orden_venta import validar as validar_venta

def firmar(cuenta, orden):
    if orden.get("accion") in ("autorizar","vender"):
        tx = validar_venta(orden,cuenta.address)
    else:
        tx = validar_compra(orden,cuenta.address)
    campos = {"chainId","type","to","value","data","nonce",
        "gas","maxFeePerGas","maxPriorityFeePerGas"}
    if set(tx) != campos:
        raise ValueError("Campos inesperados")
    firma = cuenta.sign_transaction(tx)
    return "0x"+firma.raw_transaction.hex()

def escribir(p, texto):
    temporal = p.with_suffix(".tmp")
    temporal.write_text(texto)
    temporal.replace(p)

def servicio():
    os.umask(0o077)
    k = json.loads(Path("/keystore.json").read_text())
    cuenta = Account.from_key(Account.decrypt(k,getpass("Keystore: ")))
    print("Firmante autonomo activo:",cuenta.address,flush=True)
    usados = set()
    while True:
        for p in sorted(Path("/buzon").glob("*.orden.json")):
            salida = p.with_suffix(".hex")
            error = p.with_suffix(".error")
            if salida.exists() or error.exists():
                continue
            try:
                orden = json.loads(p.read_text())
                nonce = orden["tx"]["nonce"]
                if nonce in usados:
                    raise ValueError("Nonce ya firmado")
                raw = firmar(cuenta,orden)
                escribir(salida,raw)
                usados.add(nonce)
                print("Orden firmada:",p.name,flush=True)
            except Exception as e:
                escribir(error,str(e))
        time.sleep(1)

if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        from firmar_orden import comprobar
        comprobar()
        print("OK: firmante autonomo importado")
    elif sys.argv[1:] == ["--servicio"]:
        servicio()
    else:
        raise SystemExit("Modo incorrecto")
