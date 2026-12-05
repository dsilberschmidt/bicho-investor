from eth_account import Account
from eth_abi import encode, decode
from eth_utils import keccak, to_checksum_address
import sys, time

ROUTER = "0xd6145b2D3F379919E8CdEda7B97e37c4b2Ca9c40"
WETH = "0x4200000000000000000000000000000000000006"
ETH = "0x" + "0" * 40

def compra_v3(destino, token, fee, cantidad, minimo, vencimiento):
    destino = to_checksum_address(destino)
    token = to_checksum_address(token)
    if token.lower() in (ETH, WETH.lower()):
        raise ValueError("Token de salida incorrecto")
    if not 0 < fee < 1000000 or cantidad <= 0 or minimo <= 0:
        raise ValueError("Parametros incorrectos")
    ruta = bytes.fromhex(WETH[2:]) + fee.to_bytes(3, "big") + bytes.fromhex(token[2:])
    envolver = encode(["address", "uint256"], ["0x" + "0"*39 + "2", cantidad])
    intercambio = encode(
        ["address", "uint256", "uint256", "bytes", "bool", "uint256[]"],
        [destino, cantidad, minimo, ruta, False, []])
    devolver = encode(["address", "address", "uint256"], [ETH, destino, 0])
    selector = keccak(text="execute(bytes,bytes[],uint256)")[:4]
    return selector + encode(
        ["bytes", "bytes[]", "uint256"],
        [bytes.fromhex("0b0004"), [envolver, intercambio, devolver], vencimiento])

def comprobar():
    cuenta = Account.create()
    datos = compra_v3(cuenta.address,
        "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913",
        100, 10**15, 1300000, int(time.time()) + 300)
    assert datos[:4].hex() == "3593564c"
    comandos, entradas, plazo = decode(
        ["bytes", "bytes[]", "uint256"], datos[4:])
    assert comandos.hex() == "0b0004"
    tx = {"chainId": 8453, "nonce": 0, "to": ROUTER,
          "value": 10**15, "data": datos, "gas": 300000,
          "maxFeePerGas": 10000000,
          "maxPriorityFeePerGas": 1000000, "type": 2}
    firma = cuenta.sign_transaction(tx)
    assert Account.recover_transaction(firma.raw_transaction) == cuenta.address
    print("OK: codificacion y firma con clave descartable")

if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        comprobar()
    else:
        raise SystemExit("Firma real todavia deshabilitada")
