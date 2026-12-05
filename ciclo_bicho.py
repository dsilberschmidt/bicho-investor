import sys, subprocess
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
NOTICIAS = ("informarse.py","recoger_rss.py","analizar_noticias.py",
    "seleccionar_verificaciones.py","contrastar_noticias.py",
    "evaluar_noticias.py")

def local(script,*args):
    subprocess.run([sys.executable,"-u",script,*args],check=True,cwd=ROOT)

def aislado(script,periodo):
    cmd = ["docker","--context","rootless","run","--rm","--read-only",
        "--cap-drop","ALL","--security-opt","no-new-privileges",
        "-e","PYTHONDONTWRITEBYTECODE=1","-e","BICHO_PERIODO="+periodo]
    if script == "estudiar.py":
        cmd += ["-e","NEBIUS_API_KEY","-e","TAVILY_API_KEY"]
    elif script in ("informarse.py","contrastar_noticias.py"):
        cmd += ["-e","TAVILY_API_KEY"]
    elif script != "recoger_rss.py":
        cmd += ["-e","NEBIUS_API_KEY"]
    modulos = {script,"investigar.py","cerebro.py","mercados.py","educacion.py"}
    if script == "estudiar.py":
        modulos.update(("priorizar.py","reformular.py","planear.py","auditar.py","extraer_fuentes.py"))
    for n in modulos:
        cmd += ["-v",str(ROOT/n)+":/app/"+n+":ro"]
    cmd += ["-v",str(ROOT/"data")+":/app/data:rw",
        "bicho-cerebro:local","python","-u",script]
    subprocess.run(cmd,check=True)

def ciclo():
    periodo = datetime.now(timezone.utc).isoformat(timespec="seconds")
    print("INICIO CICLO:",periodo,flush=True)
    local("cartera.py","--guardar")
    for paso in NOTICIAS:
        aislado(paso,periodo)
    aislado("bicho.py",periodo)
    local("atender_cotizacion.py")
    local("ejecutar_decision.py","--ejecutar")
    local("cartera.py","--guardar")
    local("fiscal.py","--guardar")
    aislado("estudiar.py",periodo)
    print("FIN CICLO:",periodo,flush=True)

def horas(n):
    if n <= 3:
        return 2*n
    if n <= 14:
        return 6+6*(n-3)
    return 72+24*(n-14)

if __name__=="__main__":
    if sys.argv[1:]==["--check"]:
        assert [horas(n) for n in range(16)] == [0,2,4,6,12,18,24,30,36,42,48,54,60,66,72,96]
        for n in (*NOTICIAS,"bicho.py","cartera.py",
                  "atender_cotizacion.py","ejecutar_decision.py"):
            compile((ROOT/n).read_text(),n,"exec")
        print("OK: ciclo integrado")
        print("Calendario en horas:",[horas(n) for n in range(16)])
    elif sys.argv[1:]==["--una-vez"]:
        ciclo()
    else:
        raise SystemExit("Modo incorrecto")
