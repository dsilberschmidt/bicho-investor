import json, sys, os, time
from pathlib import Path
from datetime import datetime, timezone
from eth_abi import encode
from eth_utils import keccak
from transmitir import verificar, rpc
from cartera import consultar

DATA = Path(__file__).resolve().parent / "data"
ORACLE = "0x420000000000000000000000000000000000000F"
USDC = "0x833589fcd6edb6e08f4c7c32d4f71b54bda02913"
TRANSFER = "0x" + keccak(text="Transfer(address,address,uint256)").hex()

def ahora():
    return datetime.now(timezone.utc).isoformat()

def oracle(funcion, valor):
    datos = keccak(text=funcion+"(uint256)")[:4]
    datos += encode(["uint256"], [valor])
    return int(rpc("eth_call", [
        {"to":ORACLE,"data":"0x"+datos.hex()}, "latest"]),16)

def guardar(r):
    with (DATA/"operaciones.jsonl").open("a") as f:
        f.write(json.dumps(r)+chr(10))
        f.flush()
        os.fsync(f.fileno())

def recibido(recibo, token, direccion):
    destino = "0x"+direccion[2:].lower().zfill(64)
    total = 0
    for log in recibo["logs"]:
        t = log["topics"]
        if log["address"].lower() != token.lower():
            continue
        if len(t) != 3 or t[0].lower() != TRANSFER:
            continue
        n = int(log["data"],16)
        total += n if t[2].lower() == destino else 0
        total -= n if t[1].lower() == destino else 0
    return total

def confirmar(h):
    r = rpc("eth_getTransactionReceipt",[h])
    if r is None:
        print("Pendiente:",h)
        return
    registros = [json.loads(x) for x in
        (DATA/"operaciones.jsonl").read_text().splitlines()]
    o = next(x for x in registros
        if x["hash"] == h and x["estado"] == "preparada")
    if any(x["hash"] == h and x["estado"] in
           ("incluida","revertida") for x in registros):
        print("Recibo ya registrado:",h)
        return
    exito = int(r["status"],16) == 1
    n = recibido(r,o["token"],o["wallet"])
    resultado = {"hash":h,"fecha_utc":ahora(),
        "estado":"incluida" if exito else "revertida",
        "recibido_unidades":str(n),
        "gas_l2_wei":str(int(r["gasUsed"],16)*int(r["effectiveGasPrice"],16)),
        "gas_l1_wei":str(int(r["l1Fee"],16)) if "l1Fee" in r else None,
        "recibo":r}
    guardar(resultado)
    print(json.dumps(resultado,indent=2))
    if exito and n < o["minimo_unidades"]:
        print("ATENCION: revisar importe recibido")

def enviar(automatico=False):
    o = json.loads(Path("/orden.json").read_text())
    raw = bytes.fromhex(Path("/firmada.hex").read_text().strip().removeprefix("0x"))
    direccion = verificar(o,raw)
    c = json.loads((DATA/"cartera.json").read_text())
    t = o["tx"]
    token = o["resumen"]["token_out"].lower()
    if direccion.lower() != c["direccion"].lower():
        raise ValueError("Wallet incorrecta")
    if int(rpc("eth_chainId",[]),16) != 8453:
        raise ValueError("Red incorrecta")
    if any(int(rpc("eth_getTransactionCount",[direccion,b]),16) != t["nonce"]
           for b in ("latest","pending")):
        raise ValueError("Nonce incorrecto")
    tx = {k:t[k] for k in ("from","to","value","data")}
    rpc("eth_call",[tx,"latest"])
    if int(rpc("eth_estimateGas",[tx]),16) > t["gas"]:
        raise ValueError("Gas insuficiente")
    l1 = oracle("getL1FeeUpperBound",len(raw))
    operador = oracle("getOperatorFee",t["gas"])
    l2 = t["gas"]*t["maxFeePerGas"]
    coste = l1+l2+operador
    saldo = int(rpc("eth_getBalance",[direccion,"latest"]),16)
    if coste > 10**14 or saldo-int(t["value"],16)-coste < 5*10**14:
        raise ValueError("Coste excesivo o reserva insuficiente")
    h = "0x"+keccak(raw).hex()
    precios = consultar("https://api.kraken.com/0/public/Ticker?pair=ETHEUR,USDCEUR")
    if precios["error"]:
        raise ValueError(precios["error"])
    registro = {"hash":h,"estado":"preparada","fecha_utc":ahora(),
        "motivo":("decision_autonoma" if automatico else "prueba_tecnica"),"wallet":direccion,
        "token":token,"eth_enviado_wei":str(int(t["value"],16)),
        "minimo_unidades":o["minimo_unidades"],
        "saldo_previo_wei":str(saldo),
        "coste_estimado_wei":str(coste),
        "cotizaciones_eur":precios["result"],"orden":o}
    print(json.dumps({**o["resumen"],
        "hash":h,"coste_estimado_wei":str(coste)},indent=2))
    if not automatico and input("Escribi ENVIAR para transmitir: ") != "ENVIAR":
        raise SystemExit("Cancelado")
    verificar(o,raw)
    guardar(registro)
    print("Hash registrado:",h,flush=True)
    enviado = rpc("eth_sendRawTransaction",["0x"+raw.hex()])
    if enviado.lower() != h.lower():
        raise ValueError("Hash inesperado")
    print("Transmitida:",h,flush=True)
    for i in range(10):
        if rpc("eth_getTransactionReceipt",[h]) is not None:
            confirmar(h)
            return
        time.sleep(2)
    print("Consultar recibo posteriormente:",h)

if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        from transmitir import comprobar
        comprobar()
        assert recibido({"logs":[]},USDC,"0x"+"1"*40) == 0
        print("OK: transmisor y registro, sin red")
    elif sys.argv[1:] == ["--enviar"]:
        enviar()
    elif sys.argv[1:]==["--automatico"]:
        enviar(automatico=True)
    elif len(sys.argv)==3 and sys.argv[1]=="--recibo":
        confirmar(sys.argv[2])
    else:
        raise SystemExit("Modo incorrecto")
