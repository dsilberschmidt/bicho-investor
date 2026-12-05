# Comparación de modelos — 2026-12-05

Objetivo: seleccionar el cerebro de Bicho Investor.

Prueba: los tres casos abiertos de examen_abierto.py,
sin herramientas externas y con corrección humana.

## Qwen3-30B
Examen básico: 12/12.
Examen abierto: C1 correcto; C2 confundió liquidez con
disponibilidad segura; C3 confundió caída del flujo de caja
con flujo negativo. Primera ejecución truncada.

## DeepSeek V4 Pro
C1 y C2 satisfactorios. Primera ejecución truncada en C3.
C3 se completó en una llamada separada, con interpretación correcta.
No es una prueba íntegra completada en una sola llamada.

## Kimi K3.1 Pro
Dos primeras ejecuciones sin respuesta útil.
En la segunda: 3500 tokens consumidos en razonamiento,
finish_reason=length.
Con reasoning_effort=low completó los tres casos:
C1 correcto, C2 correcto, C3 correcto.
finish_reason=stop; completion_tokens=1789.
Es el favorito provisional por calidad del análisis.

## GLM-5.4
Completó los tres casos al primer intento.
Buen análisis de valoración, liquidez y noticias.
Imprecisiones: deuda neta cero descrita como ausencia
de deuda; presentación de posiciones que no descuenta
las comisiones aunque sí descuenta el patrimonio total.
finish_reason=stop; completion_tokens=3279.

## Conclusión provisional
Preferencia: Kimi K3.1 Pro con reasoning_effort=low.
Alternativa: GLM-5.4.
No se ha cambiado todavía el modelo del agente.
Ningún resultado autoriza operaciones reales.

Los resultados originales están en data/examenes_abiertos.jsonl,
excluido de Git. La respuesta adicional de DeepSeek C3
se conserva en el chat de evaluación.
