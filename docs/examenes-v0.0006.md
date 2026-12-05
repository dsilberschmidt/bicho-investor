# Bicho Investor — Evaluación v0.0006

Fecha: 5 de diciembre de 2026.
Modelo: Qwen/Qwen3-30B-A3B-Instruct-2507, mediante Nebius.

## Objetivo

Comprobar conocimientos financieros básicos y capacidad de razonamiento
antes de considerar operaciones con dinero real.

## Examen 1 — Conocimientos

Archivo: `examen.py`
Formato: 12 preguntas de opción múltiple, sin herramientas externas.
Temas: rentabilidad, divisas, costes, valoración, bonos, calidad
financiera, correlación, diversificación, apalancamiento, liquidez
y evaluación de evidencias.

Criterio: 10/12 y ningún error en las tres preguntas críticas
(P8, P9 y P10).

Resultado: **12/12; aprobado; cero errores críticos**.
Registro: `data/examenes.jsonl`.

Interpretación: demuestra dominio de estos fundamentos, pero las
preguntas no bastan para demostrar competencia como inversor.

## Examen 2 — Razonamiento financiero

Archivo: `examen_abierto.py`
Formato: tres casos ficticios, respuestas abiertas, sin Internet
ni herramientas. Corrección humana.

La primera ejecución quedó incompleta por límite de tokens.
Se amplió el límite y se obtuvo una segunda respuesta completa.

### C1 — Valoración de empresas

Resultado: satisfactorio.
Calculó correctamente EV/FCFF: empresa A = 10; empresa B = 14.
Distinguió valoración relativa de conveniencia de compra y reconoció
la concentración de clientes y la falta de datos.

### C2 — Cartera y liquidez

Resultado: parcial.
Calculó correctamente las posiciones y las comisiones de 24 EUR.
Error importante: consideró suficiente la liquidez para un gasto
inevitable de 4.000 EUR, sumando 2.000 EUR de efectivo y 3.000 EUR
en bonos de duración cinco años, sin tratar adecuadamente el
riesgo de precio de vender esos bonos antes del gasto.

### C3 — Noticias e incertidumbre

Resultado: parcial.
Distinguió correctamente variaciones intertrimestrales e interanuales.
Error importante: interpretó una caída interanual del 35% en el
flujo de caja operativo como flujo de caja negativo. No son equivalentes.
También afirmó que la subida bursátil carecía de fundamentos
sin evidencia suficiente para establecerlo.

Registro: `data/examenes_abiertos.jsonl`.
La evaluación del segundo examen es cualitativa, no una nota automática.

## Conclusión

El bicho conoce los fundamentos evaluados, pero el examen abierto
reveló fallos de interpretación financiera relevantes.

Lagunas detectadas:
- Riesgo de liquidez, duración y horizonte de las obligaciones.
- Interpretación precisa de flujos de caja y variaciones porcentuales.
- Disciplina al separar ausencia de evidencia de evidencia negativa.

**No está autorizado para operar dinero real.**

Estas pruebas constituyen una línea de base. No es necesario repetirlas
ahora. La mejora futura deberá evaluarse con problemas nuevos.

## Reproducción

- `python examen.py --check`: verifica banco y corrector.
- `python examen.py`: ejecuta el examen cerrado.
- `python examen_abierto.py --check`: verifica los tres casos.
- `python examen_abierto.py`: ejecuta el examen abierto.

Las ejecuciones reales requieren `NEBIUS_API_KEY`.
Los registros en `data/` están excluidos de Git.
