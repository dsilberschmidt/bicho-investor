from eth_abi import encode, decode
from eth_utils import keccak, to_checksum_address
import sys, time

ROUTER_V3 = "0x2626664c2603336E57B271c5C0b26F421741e481"
WETH = "0x4200000000000000000000000000000000000006"

def llamada(nombre, tipos, valores):
    return keccak(text=nombre)[:4] + encode(tipos, valores)

def autorizar(cantidad):
    if not 0 < cantidad < 2**256:
        raise ValueError("Importe incorrecto")
    return llamada("approve(address,uint256)",
        ["address","uint256"], [ROUTER_V3,cantidad])

def vender(destino, token, fee, cantidad, minimo, plazo):
    token = to_checksum_address(token)
    destino = to_checksum_address(destino)
    if not 0 < fee < 1000000 or cantidad <= 0 or minimo <= 0:
        raise ValueError("Parametros incorrectos")
    tipo = "(address,address,uint24,address,uint256,uint256,uint160)"
    swap = llamada("exactInputSingle("+tipo+")", [tipo],
        [(token,WETH,fee,ROUTER_V3,cantidad,minimo,0)])
    unwrap = llamada("unwrapWETH9(uint256,address)",
        ["uint256","address"], [minimo,destino])
    return llamada("multicall(uint256,bytes[])",
        ["uint256","bytes[]"], [plazo,[swap,unwrap]])

def comprobar():
    a = autorizar(1341660)
    assert a[:4].hex() == "095ea7b3"
    assert decode(["address","uint256"],a[4:])[1] == 1341660
    v = vender("0x"+"1"*40,
        "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913",
        100,1341660,990000000000000,int(time.time())+300)
    assert v[:4].hex() == "5ae401dc"
    _, llamadas = decode(["uint256","bytes[]"],v[4:])
    assert len(llamadas) == 2
    assert llamadas[0][:4].hex() == "04e45aaf"
    assert llamadas[1][:4].hex() == "49404b7c"
    print("OK: autorizacion exacta, venta y conversion WETH a ETH")

if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        comprobar()
