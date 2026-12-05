import subprocess
import sys
import os
import json
from mercados import mercados_eur, cierres_diarios_eur
from pathlib import Path
from datetime import datetime, timezone
from openai import OpenAI
from cerebro import MODEL, parametros_modelo

HISTORY = Path("data/experiencias.jsonl")

HISTORY.parent.mkdir(exist_ok=True)

last = None
if HISTORY.exists():
    records = HISTORY.read_text(encoding="utf-8").splitlines()
    if records:
        last = json.loads(records[-1])["respuesta"]

revisiones = Path("data/revisiones.jsonl")
conocimientos = []
if revisiones.exists():
    for linea in revisiones.read_text(encoding="utf-8").splitlines():
        if linea.strip():
            registro = json.loads(linea)
            conocimientos.append(registro["resultado"])

def memoria_reciente(nombre, limite):
    p = Path("data") / nombre
    if not p.exists():
        return []
    return [json.loads(x) for x in p.read_text().splitlines()
            if x.strip()][-limite:]

informes = memoria_reciente("informes.jsonl", 1)
verificaciones = memoria_reciente("verificaciones.jsonl", 7)

if "--check" in sys.argv:
    print("Informes disponibles:", len(informes))
    print("Verificaciones disponibles:", len(verificaciones))

    print("Revisiones disponibles:", len(conocimientos))
    raise SystemExit(0)

client = OpenAI(
    base_url="https://api.tokenfactory.nebius.com/v1/",
    api_key=os.environ["NEBIUS_API_KEY"],
    timeout=99.0,
    max_retries=0,
)

mercados = mercados_eur()

historico = {
    "XBT/EUR": cierres_diarios_eur("XBTEUR"),
    "USDC/EUR": cierres_diarios_eur("USDCEUR"),
}

task = (
    "Sos un inversor experimental autodidacta.\n"
    "Tu análisis anterior:\n"
    + (last or "No hay análisis anterior.")
    + "\n\nEstudios anteriores (incluyen hipótesis y limitaciones):\n"
    + json.dumps(conocimientos, ensure_ascii=False)
    + "\n\nInformacion del mundo:\n"
    + json.dumps(informes, ensure_ascii=False)
    + "\n\nVerificaciones y sus limitaciones:\n"
    + json.dumps(verificaciones, ensure_ascii=False)
    + "\n\nMercados actuales:\n"
    + json.dumps(mercados, ensure_ascii=False)
    + "\n\nDatos históricos:\n"
    + json.dumps(historico, ensure_ascii=False)
    + "\n\nRevisá tus hipótesis e identificá qué conocimiento "
      "te falta para decidir mejor. Elegí libremente el tema.\n"
      "Respondé con este formato:\n"
      "ANALISIS: tu evaluación breve.\n"
      "APRENDER: una pregunta concreta que investigarías.\n"
      "No inventes información. Máximo 130 palabras."
)

response = client.chat.completions.create(
    model=MODEL,
    **parametros_modelo(),
    messages=[
        {"role": "system", "content": "Sos Bicho Investor, agente autodidacta. Todavía no operás. Analizás datos reales, cuestionás tus hipótesis y planificás tu aprendizaje."},
        {"role": "user", "content": task},
    ],
    max_tokens=1400,
)

answer = response.choices[0].message.content or ""

with HISTORY.open("a", encoding="utf-8") as f:
    f.write(json.dumps({
        "fecha": datetime.now(timezone.utc).isoformat(),
        "modelo": MODEL,
        "respuesta": answer,
	"mercados": mercados,
	"historico": historico,
    }, ensure_ascii=False) + "\n")

print("Bicho:", answer)
print("Experiencias guardadas:", len(HISTORY.read_text().splitlines()))

subprocess.run([sys.executable, "educacion.py"], check=True)
