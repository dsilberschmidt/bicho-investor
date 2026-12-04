import os
import json
from mercados import mercados_eur
from pathlib import Path
from datetime import datetime, timezone
from openai import OpenAI

MODEL = "Qwen/Qwen3-30B-A3B-Instruct-2507"
HISTORY = Path("data/experiencias.jsonl")

HISTORY.parent.mkdir(exist_ok=True)

last = None
if HISTORY.exists():
    records = HISTORY.read_text(encoding="utf-8").splitlines()
    if records:
        last = json.loads(records[-1])["respuesta"]

client = OpenAI(
    base_url="https://api.tokenfactory.nebius.com/v1/",
    api_key=os.environ["NEBIUS_API_KEY"],
    timeout=30.0,
    max_retries=0,
)

mercados = mercados_eur()

mercados = mercados_eur()

task = (
    "Estos son los mercados actuales de Kraken:\n"
    + json.dumps(mercados, ensure_ascii=False)
    + "\n\nTu análisis anterior fue:\n"
    + (last if last else "Todavía no hay análisis anterior.")
    + "\n\nRespondé en tres apartados:\n"
      "1. REVISIÓN: ¿Mantenés o rectificás tu análisis anterior? ¿Por qué?\n"
      "2. ELECCIÓN: ¿Qué dos activos investigarías ahora?\n"
      "3. HIPÓTESIS: ¿Qué esperás descubrir y cómo lo comprobarías?\n"
      "No confundas volumen con rentabilidad. "
      "No inventes noticias ni datos. "
      "Si no hay evidencia nueva, reconocelo. "
      "Máximo 150 palabras."
)

response = client.chat.completions.create(
    model=MODEL,
    messages=[
        {"role": "system", "content": "Sos Bicho Investor, un agente experimental. No operás todavía ni tenés datos de mercado."},
        {"role": "user", "content": task},
    ],
    max_tokens=300,
)

answer = response.choices[0].message.content or ""

with HISTORY.open("a", encoding="utf-8") as f:
    f.write(json.dumps({
        "fecha": datetime.now(timezone.utc).isoformat(),
        "modelo": MODEL,
        "respuesta": answer,
	"mercados": mercados,
    }, ensure_ascii=False) + "\n")

print("Bicho:", answer)
print("Experiencias guardadas:", len(HISTORY.read_text().splitlines()))
