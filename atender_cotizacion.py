import json, re, sys, subprocess
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def solicitud(texto):
    lineas = [x.partition(":")[2].strip() for x in texto.splitlines()
              if x.startswith("COTIZAR:")]
    if len(lineas) != 1 or lineas[0] == "NINGUNA":
        return None
    args = lineas[0].split()
    if len(args) != 3:
        return None
    if not all(re.fullmatch("ETH|USDC|0x[0-9a-fA-F]{40}", a) for a in args[:2]):
        return None
    if not re.fullmatch("[0-9]{1,20}([.][0-9]{1,36})?", args[2]):
        return None
    return args if Decimal(args[2]) > 0 else None

def main():
    if sys.argv[1:] == ["--check"]:
        assert solicitud("COTIZAR: ETH USDC 0.001") == ["ETH", "USDC", "0.001"]
        assert solicitud("COTIZAR: NINGUNA") is None
        assert solicitud("COTIZAR: ETH USDC -1") is None
        assert solicitud("COTIZAR: ETH USDC 1;ls") is None
        assert solicitud("COTIZAR: ETH USDC 1\nCOTIZAR: ETH USDC 2") is None
        print("OK: solicitudes validadas, sin red")
        return
    ultimo = json.loads((ROOT / "data/experiencias.jsonl").read_text().splitlines()[-1])
    args = solicitud(ultimo["respuesta"])
    if args is None:
        print("Sin solicitud de cotizacion valida")
        return
    cmd = ["docker", "--context", "rootless", "run", "--rm", "--read-only",
           "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
           "-e", "PYTHONDONTWRITEBYTECODE=1", "-e", "UNISWAP_API_KEY"]
    for nombre in ("cotizar.py", "cartera.py"):
        cmd += ["-v", str(ROOT / nombre) + ":/app/" + nombre + ":ro"]
    cmd += ["-v", str(ROOT / "data") + ":/app/data:rw",
            "bicho-cerebro:local", "python", "cotizar.py", *args]
    subprocess.run(cmd, check=True)

if __name__ == "__main__":
    main()
