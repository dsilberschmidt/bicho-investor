import json, sys, time
from pathlib import Path
from eth_account import Account
from eth_account.typed_transactions import TypedTransaction
from eth_utils import keccak
from hexbytes import HexBytes
from orden_venta import validar, datos, USDC, CANTIDAD
from venta import WETH, ROUTER_V3
from ejecutar_compra import rpc, oracle, guardar, ahora, recibido
from cartera import consultar

DATA = Path(__file__).resolve().parent / "data"

def verificar(o, raw):
    a = Account.recover_transaction(raw)
    esperado = validar(o,a)
    firmado = TypedTransaction.from_bytes(HexBytes(raw)).as_dict()
    for k,v in esperado.items():
        valor = firmado[k]
        if k in ("to","data"):
            valor = "0x"+bytes(valor).hex()
            v = v.lower()
        if valor != v:
            raise ValueError("Firma incorrecta: "+k)
    if firmado.get("accessList"):
        raise ValueError("Access list inesperada")
    return a

def confirmar(h):
    r = rpc("eth_getTransactionReceipt",[h])
    if r is None:
        print("Pendiente:",h)
        return
    registros = [json.loads(x) for x in
        (DATA/"operaciones.jsonl").read_text().splitlines()]
    o = next(x for x in registros if x["hash"]==h
        and x["estado"]=="preparada")
    if any(x["hash"]==h and x["estado"] in
           ("incluida","revertida") for x in registros):
        print("Recibo ya registrado")
        return
    exito = int(r["status"],16)==1
    token = o.get("token",USDC)
    salida = -recibido(r,token,o["wallet"])
    entrada = 0
    evento = "0x"+keccak(text="Withdrawal(address,uint256)").hex()
    origen = "0x"+ROUTER_V3[2:].lower().zfill(64)
    for log in r["logs"]:
        if (log["address"].lower()==WETH.lower()
            and log["topics"]==[evento,origen]):
            entrada += int(log["data"],16)
    resultado = {"hash":h,"fecha_utc":ahora(),
        "accion":o["accion"],
        "estado":"incluida" if exito else "revertida",
        "token":token,"token_enviado_unidades":str(salida),
        "eth_desenvuelto_wei":str(entrada),
        "gas_l2_wei":str(int(r["gasUsed"],16)*int(r["effectiveGasPrice"],16)),
        "gas_l1_wei":str(int(r["l1Fee"],16)) if "l1Fee" in r else None,
        "recibo":r}
    guardar(resultado)
    print(json.dumps({k:v for k,v in resultado.items()
        if k!="recibo"},indent=2))

def enviar(automatico=False):
    o = json.load(open("/orden.json"))
    raw = bytes.fromhex(Path("/firmada.hex").read_text().strip().removeprefix("0x"))
    a = verificar(o,raw)
    c = json.load(open(DATA/"cartera.json"))
    t = o["tx"]
    if a.lower()!=c["direccion"].lower():
        raise ValueError("Wallet incorrecta")
    if int(rpc("eth_chainId",[]),16)!=8453:
        raise ValueError("Red incorrecta")
    if any(int(rpc("eth_getTransactionCount",[a,b]),16)!=t["nonce"]
           for b in ("latest","pending")):
        raise ValueError("Nonce incorrecto")
    tx = {"from":a,"to":t["to"],"data":t["data"],"value":"0x0"}
    r = rpc("eth_call",[tx,"latest"])
    if o["accion"]=="autorizar" and int(r,16)!=1:
        raise ValueError("Autorizacion fallida")
    if int(rpc("eth_estimateGas",[tx]),16)>t["gas"]:
        raise ValueError("Gas insuficiente")
    coste = (oracle("getL1FeeUpperBound",len(raw))
        +oracle("getOperatorFee",t["gas"])
        +t["gas"]*t["maxFeePerGas"])
    saldo = int(rpc("eth_getBalance",[a,"latest"]),16)
    if coste>10**14 or saldo-coste<5*10**14:
        raise ValueError("Coste excesivo o reserva insuficiente")
    h = "0x"+keccak(raw).hex()
    precios = consultar("https://api.kraken.com/0/public/Ticker?pair=ETHEUR,USDCEUR")
    if precios["error"]:
        raise ValueError(precios["error"])
    print(json.dumps({"accion":o["accion"],"token":o["token"],"cantidad_unidades":o["cantidad"],
        "minimo_eth_wei":o["minimo"],"coste_estimado_wei":coste,
        "hash":h},indent=2))
    if not automatico and input("Escribi ENVIAR: ")!="ENVIAR":
        raise SystemExit("Cancelado")
    verificar(o,raw)
    guardar({"hash":h,"estado":"preparada","fecha_utc":ahora(),
        "motivo":("decision_autonoma" if automatico else "prueba_tecnica"),"accion":o["accion"],
        "wallet":a,"token":o["token"],"orden":o,"saldo_previo_wei":str(saldo),
        "cotizaciones_eur":precios["result"]})
    print("Hash registrado:",h,flush=True)
    if rpc("eth_sendRawTransaction",["0x"+raw.hex()]).lower()!=h:
        raise ValueError("Hash inesperado")
    for _ in range(10):
        if rpc("eth_getTransactionReceipt",[h]) is not None:
            confirmar(h)
            return
        time.sleep(2)
    print("Pendiente:",h)

def comprobar():
    c = Account.create()
    o = {"accion":"autorizar","wallet":c.address,
        "cantidad":CANTIDAD,"token":USDC,"fee":100,"minimo":0,"plazo":int(time.time())+200}
    destino,d = datos(o)
    o["tx"] = {"chainId":8453,"type":2,"to":destino,
        "value":0,"data":"0x"+d.hex(),"gas":80000,"nonce":0,
        "maxFeePerGas":10000000,"maxPriorityFeePerGas":1000000}
    firma = c.sign_transaction(validar(o,c.address))
    assert verificar(o,firma.raw_transaction)==c.address
    print("OK: verificacion de autorizacion firmada")

if __name__=="__main__":
    if sys.argv[1:]==["--check"]:
        comprobar()
    elif sys.argv[1:]==["--enviar"]:
        enviar()
    elif sys.argv[1:]==["--automatico"]:
        enviar(automatico=True)
    elif len(sys.argv)==3 and sys.argv[1]=="--recibo":
        confirmar(sys.argv[2])
    else:
        raise SystemExit("Modo incorrecto")
