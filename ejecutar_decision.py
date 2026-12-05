import json, sys, time, subprocess, tempfile, hashlib, fcntl
from pathlib import Path
from datetime import datetime
from atender_decision import interpretar
from cotizar import unidades, decimales
from preparar_compra import rpc

ROOT = Path(__file__).resolve().parent
DATA = ROOT/"data"
PRIV = Path.home()/".bicho-ordenes"
BUZON = Path.home()/".bicho-buzon"
ROUTER = "0x2626664c2603336E57B271c5C0b26F421741e481"
BASE = ["docker","--context","rootless","run","--rm","--read-only",
    "--cap-drop","ALL","--security-opt","no-new-privileges",
    "-e","PYTHONDONTWRITEBYTECODE=1"]
MODULOS = ("venta.py","orden_venta.py","firmante.py","firmar_orden.py",
    "transmitir.py","cartera.py","ejecutar_compra.py","ejecutar_venta.py")

def docker(script, args, mounts):
    cmd = BASE.copy()
    for n in MODULOS:
        cmd += ["-v",str(ROOT/n)+":/app/"+n+":ro"]
    for m in mounts:
        cmd += ["-v",m]
    subprocess.run(cmd+["bicho-firmante:local","python","-u",script,*args],check=True)

def registros():
    p = DATA/"operaciones.jsonl"
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []

def pendientes(rs):
    return {r["hash"] for r in rs if r["estado"]=="preparada"} - {r["hash"] for r in rs if r["estado"] in ("incluida","revertida")}

def compras(rs):
    incluidas = {r["hash"] for r in rs if r["estado"]=="incluida"}
    return {r["token"].lower():r["orden"]["fee_pool"] for r in rs
        if r["estado"]=="preparada" and r["hash"] in incluidas
        and "eth_enviado_wei" in r}

def permiso(a,token):
    d = "0xdd62ed3e"+a[2:].lower().zfill(64)+ROUTER[2:].lower().zfill(64)
    return int(rpc("eth_call",[{"to":token,"data":d},"latest"]),16)

def transmitir(orden, script, nombre):
    p = BUZON/(nombre+".orden.json")
    tmp = p.with_suffix(".tmp")
    tmp.write_bytes(orden.read_bytes())
    tmp.replace(p)
    salida, error = p.with_suffix(".hex"),p.with_suffix(".error")
    for _ in range(90):
        if error.exists():
            raise RuntimeError(error.read_text())
        if salida.exists():
            break
        time.sleep(1)
    else:
        raise RuntimeError("Firmante no responde; no reintentar automaticamente")
    antes = len(registros())
    docker(script,["--automatico"],[str(p)+":/orden.json:ro",
        str(salida)+":/firmada.hex:ro",str(DATA)+":/app/data:rw"])
    nuevos = registros()[antes:]
    preparadas = [r for r in nuevos if r["estado"]=="preparada"]
    if len(preparadas)!=1:
        raise RuntimeError("Registro de transmision inesperado")
    h = preparadas[0]["hash"]
    finales = [r for r in nuevos if r["hash"]==h and r["estado"]=="incluida"]
    if len(finales)!=1:
        raise RuntimeError("Transaccion no confirmada: "+h)
    return finales[0]

def venta(accion,token,cantidad,fee,nombre):
    with tempfile.TemporaryDirectory(dir=PRIV) as d:
        docker("orden_venta.py",[accion,token,cantidad,str(fee)],
            [str(DATA/"cartera.json")+":/cartera.json:ro",d+":/salida:rw"])
        return transmitir(Path(d)/"orden.json","ejecutar_venta.py",nombre)

def ejecutar():
    r = json.loads((DATA/"experiencias.jsonl").read_text().splitlines()[-1])
    d = interpretar(r["respuesta"])
    if d is None:
        print("Sin orden valida")
        return
    edad = time.time()-datetime.fromisoformat(r["fecha"]).timestamp()
    if not 0 <= edad <= 1800:
        raise ValueError("Decision antigua")
    ident = hashlib.sha256(json.dumps(r,sort_keys=True).encode()).hexdigest()
    rs = registros()
    if pendientes(rs):
        raise RuntimeError("Hay transacciones pendientes de reconciliar")
    a = json.loads((DATA/"cartera.json").read_text())["direccion"]
    pools = compras(rs)
    if any(permiso(a,t) for t in pools):
        raise RuntimeError("Autorizacion residual: detener operaciones")
    marca = PRIV/(ident+".decision")
    try:
        with marca.open("x") as f:
            json.dump(d,f)
    except FileExistsError:
        print("Decision ya atendida")
        return
    if d["accion"]=="comprar":
        texto = subprocess.check_output([sys.executable,"preparar_compra.py",
            d["salida"],d["importe"]],text=True)
        p = Path(json.loads(texto)["orden_sin_firma"])
        resultado = transmitir(p,"ejecutar_compra.py",ident+"-compra")
        if int(resultado["recibido_unidades"]) < json.loads(p.read_text())["minimo_unidades"]:
            raise RuntimeError("Importe recibido inesperado")
    else:
        token = d["entrada"]
        fee = pools[token]
        cantidad = unidades(d["importe"],decimales(token))
        venta("autorizar",token,cantidad,fee,ident+"-permiso")
        if permiso(a,token)!=int(cantidad):
            raise RuntimeError("Permiso inesperado")
        resultado = venta("vender",token,cantidad,fee,ident+"-venta")
        if permiso(a,token)!=0 or int(resultado["token_enviado_unidades"])!=int(cantidad):
            raise RuntimeError("Venta requiere reconciliacion")
    print("Decision ejecutada:",ident)

if __name__=="__main__":
    if sys.argv[1:]==["--check"]:
        assert pendientes([{"hash":"x","estado":"preparada"}])=={"x"}
        assert pendientes([{"hash":"x","estado":"preparada"},{"hash":"x","estado":"incluida"}])==set()
        assert compras([])=={}
        print("OK: control de operaciones pendientes")
    elif sys.argv[1:]==["--ejecutar"]:
        PRIV.mkdir(mode=0o700,exist_ok=True)
        if not BUZON.is_dir():
            raise SystemExit("Falta buzon privado")
        with (PRIV/"ejecucion.lock").open("a") as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            ejecutar()
    else:
        raise SystemExit("Modo incorrecto")
