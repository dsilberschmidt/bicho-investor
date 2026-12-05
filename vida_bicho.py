import json, sys, time, fcntl, subprocess
from pathlib import Path
from datetime import datetime, timezone
from ciclo_bicho import horas

ROOT = Path(__file__).resolve().parent
ESTADO = ROOT/"data/vida.json"

def fecha(t):
    return datetime.fromtimestamp(t,timezone.utc).isoformat()

def guardar(estado):
    p = ESTADO.with_suffix(".tmp")
    p.write_text(json.dumps(estado,indent=2))
    p.replace(ESTADO)

def siguiente(n, origen, ahora):
    while origen+horas(n+1)*3600 <= ahora:
        n += 1
    return n

def vivir():
    estado = json.loads(ESTADO.read_text()) if ESTADO.exists() else {
        "origen":time.time(),"siguiente":0}
    origen = estado["origen"]
    while True:
        n = siguiente(estado["siguiente"],origen,time.time())
        momento = origen+horas(n)*3600
        print("Proximo ciclo:",n,fecha(momento),flush=True)
        while time.time()<momento:
            time.sleep(min(60,max(0,momento-time.time())))
        estado["siguiente"] = n+1
        guardar(estado)
        inicio = time.time()
        codigo = subprocess.call([sys.executable,"-u",
            "ciclo_bicho.py","--una-vez"],cwd=ROOT)
        with (ROOT/"data/ciclos.jsonl").open("a") as f:
            f.write(json.dumps({"ciclo":n,"hora_programada":fecha(momento),
                "inicio":fecha(inicio),"fin":fecha(time.time()),
                "codigo":codigo})+chr(10))
        print("Ciclo",n,"resultado:",codigo,flush=True)

if __name__=="__main__":
    if sys.argv[1:]==["--check"]:
        assert siguiente(0,100,100)==0
        assert siguiente(1,100,100+13*3600)==4
        assert siguiente(14,100,100+100*3600)==15
        print("OK: calendario persistente y omision de ciclos atrasados")
    elif sys.argv[1:]==["--vivir"]:
        with (ROOT/"data/vida.lock").open("a") as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            vivir()
    else:
        raise SystemExit("Modo incorrecto")
