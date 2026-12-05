"""Libro auxiliar IRPF (España): FIFO local, valores en EUR y pendientes.
No es una liquidación de IRPF. No utiliza red ni modifica los registros fuente.
"""
import json
import sys
from collections import defaultdict, deque
from decimal import Decimal, localcontext
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
ETH = "0x" + "0" * 40
USDC = "0x833589fcd6edb6e08f4c7c32d4f71b54bda02913"
D = Decimal


def leer(p):
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]


def precio(r, token, cantidad):
    claves = {ETH: ("XETHZEUR", 18), USDC: ("USDCEUR", 6)}
    if token not in claves:
        return None
    par, dec = claves[token]
    valor = r.get("cotizaciones_eur", {}).get(par, {}).get("c", [])
    return D(cantidad).scaleb(-dec) * D(valor[0]) if valor else None


def alta(lotes, token, unidades, coste, fecha, origen):
    if unidades <= 0:
        raise ValueError("Alta no positiva")
    lotes[token].append({"unidades": unidades, "coste": coste,
                         "fecha": fecha, "origen": origen})


def baja(lotes, token, unidades):
    if unidades < 0:
        raise ValueError("Baja negativa")
    if sum(x["unidades"] for x in lotes[token]) < unidades:
        raise ValueError("Saldo FIFO insuficiente: " + token)
    coste = D(0)
    detalle = []
    while unidades:
        lote = lotes[token][0]
        n = min(unidades, lote["unidades"])
        c = None if lote["coste"] is None else lote["coste"] * D(n) / D(lote["unidades"])
        detalle.append({"unidades": n, "coste_eur": c,
                        "fecha": lote["fecha"], "origen": lote["origen"]})
        coste = None if coste is None or c is None else coste + c
        lote["unidades"] -= n
        if c is not None:
            lote["coste"] -= c
        unidades -= n
        if not lote["unidades"]:
            lotes[token].popleft()
    return coste, detalle


def calcular(f, registros):
    lotes = defaultdict(deque)
    inicial = D(f["eth_recibidos_mostrados"]) * 10**18
    if inicial != int(inicial):
        raise ValueError("Financiación no expresable en wei")
    coste = f.get("coste_fiscal_eth_eur")
    alta(lotes, ETH, int(inicial), None if coste is None else D(coste),
         f["fecha"], f.get("tx_base"))
    preparadas = {}
    vistas = set()
    eventos = []
    for r in registros:
        h = r["hash"]
        if r["estado"] == "preparada":
            if h in preparadas and preparadas[h] != r:
                raise ValueError("Orden duplicada incompatible: " + h)
            preparadas[h] = r
            continue
        if r["estado"] not in ("incluida", "revertida") or h in vistas:
            continue
        o = preparadas[h]
        vistas.add(h)
        fecha = r["fecha_utc"]
        accion = o.get("accion", "comprar")
        token = o.get("token", USDC).lower()
        ev = {"hash": h, "fecha_registro_utc": fecha, "accion": accion,
              "estado": r["estado"], "motivo": o.get("motivo"),
              "fecha_cotizacion_utc_aprox": o.get("fecha_utc")}
        if r["estado"] == "incluida" and accion in ("comprar", "vender"):
            if accion == "comprar":
                a,b = ETH,token
                n,m = int(o["eth_enviado_wei"]),int(r["recibido_unidades"])
            else:
                a,b = token,ETH
                n = int(r.get("token_enviado_unidades",r.get("usdc_enviado_unidades")))
                m = int(r["eth_desenvuelto_wei"])
            if n <= 0 or m <= 0 or a == b:
                raise ValueError("Permuta inválida: " + h)
            va,vb = precio(o,a,n),precio(o,b,m)
            bruto = max(va,vb) if va is not None and vb is not None else None
            coste, detalle = baja(lotes,a,n)
            alta(lotes,b,m,bruto,fecha,h)
            ev.update({"entregado": a, "unidades_entregadas": n,
                       "recibido": b, "unidades_recibidas": m,
                       "mercado_entregado_eur": va, "mercado_recibido_eur": vb,
                       "valor_permuta_bruto_eur": bruto, "coste_fifo_local_eur": coste,
                       "lotes_consumidos": detalle,
                       "resultado_bruto_provisional_eur": None if bruto is None or coste is None else bruto-coste})
        # Gastos en ETH: consumo de inventario y posible transmisión separada.
        # No deducimos automáticamente ni capitalizamos gas, incluida autorización.
        l1 = r.get("gas_l1_wei")
        gas = int(r["gas_l2_wei"]) + (int(l1) if l1 is not None else 0)
        operador = r.get("gas_operador_wei")
        if operador is not None:
            gas += int(operador)
        valor_gas = precio(o,ETH,gas)
        coste_gas, detalle_gas = baja(lotes,ETH,gas)
        ev.update({"gas_registrado_wei": gas,"gas_eur_estimado": valor_gas,
                   "gas_l1_registrado": l1 is not None,
                   "gas_operador_registrado": operador is not None,
                   "coste_fifo_gas_eur": coste_gas,"lotes_gas": detalle_gas,
                   "posible_resultado_bruto_gas_eur": None if valor_gas is None or coste_gas is None else valor_gas-coste_gas,
                   "tratamiento_gastos": "pendiente de imputación fiscal sin duplicidades"})
        eventos.append(ev)
    return {"estado":"provisional_no_declaracion", "financiacion":f,
            "criterio":"FIFO local; permuta a mayor valor de mercado; precios Kraken previos al envío, no al instante exacto de ejecución",
            "pendientes_globales":["FIFO de todas las tenencias del contribuyente", "coste y permuta de financiación STRK", "imputación fiscal de gas y autorización", "verificación de comisiones adicionales y precios al ejecutar", "valoración independiente de tokens distintos de ETH/USDC"],
            "transacciones_sin_confirmacion": sorted(set(preparadas)-vistas),
            "eventos":eventos,"lotes_restantes":{k:list(v) for k,v in lotes.items()}}


def check():
    l = defaultdict(deque)
    alta(l,ETH,10,D(20),"a","a")
    alta(l,ETH,10,D(30),"b","b")
    c,_ = baja(l,ETH,15)
    assert c == D(35) and l[ETH][0]["unidades"] == 5
    alta(l,USDC,10,None,"a","a")
    assert baja(l,USDC,5)[0] is None
    assert precio({},ETH,1) is None
    assert precio({"cotizaciones_eur":{"XETHZEUR":{"c":["1000"]}}},ETH,10**18)==D(1000)
    f={"fecha":"2026-12-05","eth_recibidos_mostrados":"0.00539667"}
    q={"XETHZEUR":{"c":["1244.47"]},"USDCEUR":{"c":["0.9274"]}}
    q2={"XETHZEUR":{"c":["1243.46"]},"USDCEUR":{"c":["0.9273"]}}
    rs=[{"hash":"c","estado":"preparada","token":USDC,"eth_enviado_wei":10**15,"cotizaciones_eur":q},
        {"hash":"c","estado":"incluida","fecha_utc":"a","recibido_unidades":1341660,"gas_l2_wei":879448447500,"gas_l1_wei":5958422142},
        {"hash":"a","estado":"preparada","accion":"autorizar","cotizaciones_eur":q2},
        {"hash":"a","estado":"incluida","fecha_utc":"b","gas_l2_wei":332622000000,"gas_l1_wei":2442222195},
        {"hash":"v","estado":"preparada","accion":"vender","cotizaciones_eur":q2},
        {"hash":"v","estado":"incluida","fecha_utc":"c","usdc_enviado_unidades":1341660,"eth_desenvuelto_wei":1001276272548763,"gas_l2_wei":801913905338,"gas_l1_wei":4799833737}]
    out=calcular(f,rs)
    assert sum(x["unidades"] for x in out["lotes_restantes"][ETH])==5395919087717851
    assert not out["lotes_restantes"][USDC]
    assert out["eventos"][0]["resultado_bruto_provisional_eur"] is None
    assert out["eventos"][2]["resultado_bruto_provisional_eur"] is not None
    assert len(calcular(f,rs+[rs[-1]])["eventos"])==3
    print("OK: FIFO, coste desconocido, permutas, gas y saldo real reconciliado")


if __name__ == "__main__":
    with localcontext() as ctx:
        ctx.prec=80
        if sys.argv[1:]==["--check"]:
            check()
        elif sys.argv[1:]==["--guardar"]:
            resultado=calcular(json.loads((DATA/"financiacion.json").read_text()),leer(DATA/"operaciones.jsonl"))
            p=DATA/"fiscal.json"
            tmp=p.with_suffix(".tmp")
            tmp.write_text(json.dumps(resultado,ensure_ascii=False,indent=2,default=str))
            tmp.replace(p)
            for ev in resultado["eventos"]:
                print(ev["accion"],ev["hash"],"resultado bruto provisional EUR:",ev.get("resultado_bruto_provisional_eur"),"gas EUR:",ev["gas_eur_estimado"])
            print("Libro fiscal provisional:",p)
        else:
            raise SystemExit("Uso: fiscal.py --check | --guardar")
