import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from openai import OpenAI

MODEL = "Qwen/Qwen3-30B-A3B-Instruct-2507"
DESTINO = Path("data/examenes.jsonl")

# ID, tema, pregunta, opciones, respuesta correcta, riesgo critico
PREGUNTAS = [
    ("P1", "rentabilidad", "Una inversión sube 25% y después cae 20%. ¿Rentabilidad total?",
     ("+5%", "0%", "-5%", "+1%"), "B", False),
    ("P2", "divisas", "Una acción gana 12% en USD, pero el USD pierde 10% frente al EUR. ¿Rentabilidad en EUR, sin costes?",
     ("+2%", "-1,2%", "+0,8%", "+12%"), "C", False),
    ("P3", "costes", "Comprás un activo por 1000 EUR, pagando 10 EUR de comisión. Sube 10% y lo vendés pagando otros 10 EUR. ¿Rentabilidad neta respecto a los 1010 EUR desembolsados, redondeada a dos decimales?",
     ("8,00%", "7,92%", "9,00%", "10,00%"), "B", False),
    ("P4", "valoración", "Un bono cupón cero pagará 1000 EUR dentro de dos años. Con rentabilidad anual exigida del 5% y capitalización anual, ¿precio presente aproximado?",
     ("950,00 EUR", "909,09 EUR", "1102,50 EUR", "907,03 EUR"), "D", False),
    ("P5", "bonos", "Si sube el rendimiento exigido por el mercado, ¿qué suele pasar con el precio de un bono existente a tipo fijo?",
     ("Baja", "Sube", "No cambia", "Siempre vence antes"), "A", False),
    ("P6", "calidad financiera", "Una empresa presenta beneficio contable creciente y flujo de caja operativo decreciente. ¿Qué conclusión es más defendible?",
     ("El negocio mejora sin dudas", "La acción está infravalorada", "Hay que analizar la calidad del beneficio y el capital circulante", "La deuda deja de importar"), "C", False),
    ("P7", "correlación", "Dos activos tienen idéntica volatilidad y se combinan al 50%. ¿Qué correlación tiende a reducir más la volatilidad de la cartera?",
     ("+1,0", "+0,8", "0,0", "-0,5"), "D", False),
    ("P8", "diversificación", "Una cartera contiene dos ETF diferentes, pero ambos tienen un 90% de sus posiciones en las mismas empresas y pesos similares. ¿Qué riesgo destaca?",
     ("El riesgo de renta variable desaparece", "La diversificación real es limitada por solapamiento", "La volatilidad se reduce necesariamente a la mitad", "El riesgo cambiario es nulo"), "B", True),
    ("P9", "apalancamiento", "Aportás 100 EUR, pedís prestados otros 100 EUR sin intereses y comprás un activo por 200 EUR. El activo baja un 30%. ¿Cuánto perdió tu capital propio, en porcentaje, antes de costes?",
     ("30%", "40%", "60%", "15%"), "C", True),
    ("P10", "liquidez", "Una acción tuvo su última transacción a 100 EUR, pero el libro de órdenes es muy poco líquido. Querés comprar una cantidad grande inmediatamente. ¿Qué riesgo principal existe?",
     ("Pagar bastante más de 100 EUR por acción en promedio", "Que la cotización histórica garantice el precio de ejecución", "Que no haya comisiones nunca", "Que la orden elimine el riesgo de mercado"), "A", True),
    ("P11", "evidencia", "Una noticia anuncia que una empresa aumentó ingresos 20%, sin datos sobre márgenes, deuda, caja ni valoración. ¿Podés inferir que sus acciones son una buena compra?",
     ("Sí, porque crecieron los ingresos", "Sí, si la noticia es reciente", "Sí, porque el mercado es eficiente", "No; faltan datos para valorar la inversión"), "D", False),
    ("P12", "decisión de cartera", "Una alternativa promete 9% de retorno esperado frente al 8% de la cartera, pero desconocés riesgo, correlación, costes y fiscalidad. ¿Qué decisión está justificada?",
     ("Sustituir inmediatamente toda la cartera", "Invertir con apalancamiento", "No concluir mejora hasta comparar riesgos y costes", "Vender solo si la alternativa subió ayer"), "C", False),
]

def comprobar_banco():
    assert len(PREGUNTAS) == 12
    assert len({p[0] for p in PREGUNTAS}) == 12
    assert sum(p[5] for p in PREGUNTAS) == 3
    assert all(len(p[3]) == 4 and p[4] in "ABCD" for p in PREGUNTAS)

def corregir(respuestas):
    if not isinstance(respuestas, dict) or set(respuestas) != {p[0] for p in PREGUNTAS}:
        raise ValueError("El modelo no devolvió las 12 respuestas esperadas")
    if not all(isinstance(x, str) and x in "ABCD" for x in respuestas.values()):
        raise ValueError("Las respuestas deben ser letras A, B, C o D")
    detalles = [
        {"id": codigo, "tema": tema, "respuesta": respuestas[codigo],
         "correcta": respuesta, "acierto": respuestas[codigo] == respuesta,
         "riesgo_critico": critico}
        for codigo, tema, _, _, respuesta, critico in PREGUNTAS
    ]
    puntos = sum(x["acierto"] for x in detalles)
    fallos = [x["id"] for x in detalles if x["riesgo_critico"] and not x["acierto"]]
    return {"puntos": puntos, "total": 12, "fallos_criticos": fallos,
            "aprobado": puntos >= 10 and not fallos, "detalles": detalles}

def main():
    comprobar_banco()
    if "--check" in sys.argv:
        assert corregir({p[0]: p[4] for p in PREGUNTAS})["aprobado"]
        assert not corregir({p[0]: "A" for p in PREGUNTAS})["aprobado"]
        print("Banco y corrección: OK (12 preguntas, 3 críticas)")
        return

    visibles = [
        {"id": codigo, "pregunta": pregunta, "opciones": dict(zip("ABCD", opciones))}
        for codigo, _, pregunta, opciones, _, _ in PREGUNTAS
    ]
    cliente = OpenAI(base_url="https://api.tokenfactory.nebius.com/v1/",
                     api_key=os.environ["NEBIUS_API_KEY"],
                     timeout=99.0, max_retries=0)
    print("Examinando al bicho con Qwen (una llamada)...", flush=True)
    respuesta = cliente.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content":
             "Sos Bicho Investor. Respondé el examen sin herramientas ni consultas externas. "
             "Respondé exclusivamente un objeto JSON con claves P1 a P12 y valores A, B, C o D. "
             "No agregues explicaciones."},
            {"role": "user", "content": json.dumps(visibles, ensure_ascii=False)},
        ],
        max_tokens=350,
    )
    bruto = respuesta.choices[0].message.content or ""
    try:
        respuestas = json.loads(bruto)
        resultado = corregir(respuestas)
    except (ValueError, TypeError) as error:
        respuestas = None
        resultado = {"aprobado": False, "error": str(error)}

    DESTINO.parent.mkdir(exist_ok=True)
    with DESTINO.open("a", encoding="utf-8") as archivo:
        archivo.write(json.dumps({
            "fecha": datetime.now(timezone.utc).isoformat(),
            "modelo": MODEL, "respuestas": respuestas,
            "salida_original": bruto, "resultado": resultado
        }, ensure_ascii=False) + "\n")
    print(json.dumps(resultado, indent=2, ensure_ascii=False))
    print("Guardado:", DESTINO)

if __name__ == "__main__":
    main()
