import json, sys
from pathlib import Path
from atender_cotizacion import solicitud
from cotizar import activo, ETH

def interpretar(texto):
    lineas = [x for x in texto.splitlines() if x.startswith("OPERAR:")]
    if len(lineas) != 1:
        return None
    args = solicitud(lineas[0].replace("OPERAR:","COTIZAR:",1))
    if args is None:
        return None
    a,b = map(activo,args[:2])
    if (a == ETH) == (b == ETH):
        return None
    return {"accion":"comprar" if a==ETH else "vender",
        "entrada":a,"salida":b,"importe":args[2]}

if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        assert interpretar("OPERAR: ETH USDC 0.001")["accion"]=="comprar"
        assert interpretar("OPERAR: USDC ETH 1")["accion"]=="vender"
        assert interpretar("OPERAR: NINGUNA") is None
        assert interpretar("OPERAR: ETH ETH 1") is None
        assert interpretar("OPERAR: ETH USDC -1") is None
        assert interpretar("OPERAR: ETH USDC 1;ls") is None
        print("OK: decisiones interpretadas sin ejecutar")
    else:
        r = json.loads(Path("data/experiencias.jsonl").read_text().splitlines()[-1])
        print(json.dumps(interpretar(r["respuesta"]),indent=2))
