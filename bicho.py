import os
import json
from mercados import mercados_eur, cierres_diarios_eur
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
    timeout=99.0,
    max_retries=0,
)

mercados = mercados_eur()

historico = {
    "XBT/EUR": cierres_diarios_eur("XBTEUR"),
    "USDC/EUR": cierres_diarios_eur("USDCEUR"),
}

task = (
    "Sos un inversor experimental que contrasta sus hipótesis.\n"
    "Tu análisis anterior:\n"
    + (last or "No hay análisis anterior.")
    + "\n\nCierres diarios observados:\n"
    + json.dumps(historico, ensure_ascii=False)
    + "\n\nRespondé brevemente:\n"
      "1. ¿Qué muestran estos datos?\n"
      "2. ¿Apoyan o contradicen tu hipótesis sobre USDC?\n"
      "3. ¿Qué conclusión todavía NO podés sacar?\n"
      "4. ¿Qué dato buscarías después?\n"
      "Distingue observaciones de inferencias. "
      "No inventes información. Máximo 150 palabras."
)

response = client.chat.completions.create(
    model=MODEL,
    messages=[
        {"role": "system", "content": "Sos Bicho Investor, un agente experimental. No operás todavía ni tenés datos de mercado."},
        {"role": "user", "content": task},
    ],
    max_tokens=450,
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
