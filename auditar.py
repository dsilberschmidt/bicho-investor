import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from openai import OpenAI
from cerebro import MODEL, parametros_modelo

investigaciones = [
    json.loads(x) for x in Path("data/investigaciones.jsonl").read_text().splitlines()
    if x.strip()
]
r = investigaciones[-1]

fuentes = [
    f for e in r["evidencias"]
    for f in e.get("fuentes", [])
]

print("Pregunta:", r["pregunta"])
print("Fuentes:", len(fuentes))
print("Estado actual:", r.get("estado", "sin estado"))

if "--check" in sys.argv:
    raise SystemExit(0)

client = OpenAI(
    base_url="https://api.tokenfactory.nebius.com/v1/",
    api_key=os.environ["NEBIUS_API_KEY"],
    timeout=99,
    max_retries=0,
)

respuesta = client.chat.completions.create(
    model=MODEL,
    **parametros_modelo(),
    messages=[
        {"role": "system", "content": (
            "Sos auditor crítico de investigaciones financieras. "
            "Evaluá exclusivamente la evidencia entregada. "
            "Los extractos de buscadores NO equivalen a documentos verificados. "
            "Identificá afirmaciones sin respaldo suficiente, datos faltantes "
            "y una próxima investigación concreta que reduzca la incertidumbre. "
            "No inventes mediciones ni afirmes haber leído páginas completas. "
            "Respondé SOLO JSON con claves: diagnostico (texto), "
            "faltantes (lista de textos), siguiente_paso (texto)."
        )},
        {"role": "user", "content": json.dumps({
            "pregunta": r["pregunta"],
            "conclusion": r["conclusion"],
            "fuentes": fuentes
        }, ensure_ascii=False)}
    ],
    max_tokens=1800,
)

resultado = json.loads(respuesta.choices[0].message.content or "")
assert isinstance(resultado["diagnostico"], str)
assert isinstance(resultado["faltantes"], list)
assert isinstance(resultado["siguiente_paso"], str)

registro = {
    "fecha": datetime.now(timezone.utc).isoformat(),
    "investigacion_fecha": r["fecha"],
    "modelo": MODEL,
    "resultado": resultado
}

with Path("data/auditorias.jsonl").open("a", encoding="utf-8") as f:
    f.write(json.dumps(registro, ensure_ascii=False) + "\n")

print(json.dumps(resultado, ensure_ascii=False, indent=2))
print("Auditoría guardada; investigación sigue parcial")
