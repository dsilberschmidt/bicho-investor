import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from openai import OpenAI
from cerebro import MODEL, parametros_modelo

EDUCACION = Path("data/educacion.jsonl")
INVESTIGACIONES = Path("data/investigaciones.jsonl")
DECISIONES = Path("data/priorizaciones.jsonl")

def leer(path):
    if not path.exists():
        return []
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()]

def main():
    anteriores = {x["pregunta"] for x in leer(DECISIONES)}
    pendientes = [
        x for x in leer(EDUCACION)
        if x["estado"] == "pendiente"
        and x["pregunta"] not in anteriores
    ]

    if not pendientes:
        print("No hay preguntas nuevas para evaluar")
        return

    investigaciones = leer(INVESTIGACIONES)
    candidatos = []
    for x in pendientes:
        previas = [
            {"fecha": r["fecha"], "conclusion": r["conclusion"][:1200]}
            for r in investigaciones
            if r["pregunta"] == x["pregunta"]
        ]
        candidatos.append({
            "pregunta": x["pregunta"],
            "fecha": x["fecha"],
            "investigaciones_previas": previas
        })

    if "--check" in sys.argv:
        print("Preguntas por evaluar:", len(candidatos))
        for x in candidatos:
            print("-", x["pregunta"])
        return

    cliente = OpenAI(
        base_url="https://api.tokenfactory.nebius.com/v1/",
        api_key=os.environ["NEBIUS_API_KEY"],
        timeout=99.0,
        max_retries=0,
    )

    respuesta = cliente.chat.completions.create(
        model=MODEL,
        **parametros_modelo(),
        messages=[
            {
                "role": "system",
                "content": (
                    "Sos Bicho Investor, un inversor paciente y autodidacta. "
                    "Evaluá qué preguntas vale la pena investigar para mejorar "
                    "tus decisiones futuras. No priorices una pregunta solo "
                    "porque es reciente o contiene números. Considerá "
                    "utilidad, generalidad, disponibilidad de evidencia y "
                    "trabajo ya realizado. Podés rechazar todas. "
                    "Para cada pregunta elegí estudiar, posponer o ignorar. "
                    "Respondé SOLO JSON: un objeto con clave evaluaciones, "
                    "lista de objetos con pregunta, decision, razon y prioridad. "
                    "Prioridad: 5=riesgo critico de seguridad o fondos; 4=imprescindible para la proxima operacion; 3=importante y debe resolverse antes de ampliar el temario; 2=util sin urgencia; 1=posponer; 0=ignorar. Decisiones: estudiar para 2-5, posponer para 1, ignorar para 0. No inventes una operacion proxima si no existe. "
                    "Incluí exactamente todas las preguntas recibidas."
                )
            },
            {
                "role": "user",
                "content": json.dumps(candidatos, ensure_ascii=False)
            }
        ],
        max_tokens=2400,
    )

    bruto = respuesta.choices[0].message.content or ""
    datos = json.loads(bruto)
    evaluaciones = datos["evaluaciones"]

    esperadas = {x["pregunta"] for x in candidatos}
    recibidas = [x["pregunta"] for x in evaluaciones]
    assert len(recibidas) == len(esperadas)
    assert set(recibidas) == esperadas

    for x in evaluaciones:
        assert x["decision"] in ("estudiar", "posponer", "ignorar")
        assert type(x["prioridad"]) is int
        assert (x["decision"] == "estudiar" and x["prioridad"] in (2, 3, 4, 5)) or (x["decision"], x["prioridad"]) in (("posponer", 1), ("ignorar", 0))
        assert isinstance(x["razon"], str) and x["razon"].strip()

    DECISIONES.parent.mkdir(exist_ok=True)
    with DECISIONES.open("a", encoding="utf-8") as f:
        for x in evaluaciones:
            registro = {
                "fecha": datetime.now(timezone.utc).isoformat(),
                "modelo": MODEL,
                **x
            }
            f.write(json.dumps(registro, ensure_ascii=False) + "\n")
            print(x["decision"].upper(), x["prioridad"],
                  x["pregunta"], "\nMotivo:", x["razon"])

    print("Decisiones guardadas:", DECISIONES)

if __name__ == "__main__":
    main()
