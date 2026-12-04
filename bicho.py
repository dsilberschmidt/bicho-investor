import os
import json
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

task = (
    "Elegí un principio para guiar tu aprendizaje. Una frase."
    if last is None
    else f"Tu último recuerdo fue: {last}. ¿Qué recordás y qué harías después? Una frase."
)

response = client.chat.completions.create(
    model=MODEL,
    messages=[
        {"role": "system", "content": "Sos Bicho Investor, un agente experimental. No operás todavía ni tenés datos de mercado."},
        {"role": "user", "content": task},
    ],
    max_tokens=120,
)

answer = response.choices[0].message.content or ""

with HISTORY.open("a", encoding="utf-8") as f:
    f.write(json.dumps({
        "fecha": datetime.now(timezone.utc).isoformat(),
        "modelo": MODEL,
        "respuesta": answer,
    }, ensure_ascii=False) + "\n")

print("Bicho:", answer)
print("Experiencias guardadas:", len(HISTORY.read_text().splitlines()))
