# Bicho Investor

Agente autónomo de inversión y aprendizaje.

Objetivo: observar mercados, investigar, decidir, recordar y aprender.
Cada bicho conserva su identidad, cerebro, memoria e historial.

## Implementado

- v0.0001: nacimiento, memoria persistente y conexión con Qwen mediante Nebius.
- v0.0002: consulta de mercados y precios en euros mediante Kraken.
- v0.0003: consulta de cierres diarios y comparación histórica.
- v0.0004: registro de preguntas que el bicho quiere investigar.
- v0.0005: investigación con herramientas, datos históricos de Kraken,
  búsqueda web independiente mediante Tavily y conclusiones persistentes.
- v0.0006: dos exámenes diagnósticos de inversiones: 12/12 en fundamentos y revisión humana de tres casos abiertos.
  Resultados: [Evaluación v0.0006](docs/examenes-v0.0006.md).

Todavía no realiza operaciones financieras.

Comparación de modelos: [evaluación](docs/comparacion-modelos.md).

## Cerebro

- Modelo actual: `moonshotai/Kimi-K3.1-Pro`.
- Configuración: `reasoning_effort=low`.
- Seleccionado tras comparar Qwen, DeepSeek, Kimi y GLM-5.4.
- Modelo configurable mediante la variable `BICHO_MODEL`.
- Configuración centralizada en `cerebro.py`.
- Primera experiencia con Kimi: 2026-12-05, verificada.
- Memoria histórica conservada; `data/` está excluido de Git.
- El cambio de modelo no autoriza operaciones reales.

## Future

- Aprendizaje autónomo: estudiar, revisar errores y medir progresos.
- Información: integrar noticias, web y fuentes primarias en sus investigaciones.
- Carteras: comparar inversiones y oportunidades de medio y largo plazo,
  considerando riesgos, costes e impuestos.
- Operaciones: capital inicial pequeño, controles de seguridad y supervisión.
- Autonomía: funcionamiento periódico y evaluación de resultados.
- Posible evolución: varios bichos independientes, con cerebros y memorias
  propios, capaces de intercambiar información voluntariamente.
- Docente y examinador: agentes con modelos diferentes que detecten lagunas,
  cuestionen hipótesis y evalúen conocimientos mediante evidencia independiente.
- Evaluación longitudinal: nuevos exámenes comparables para medir mejoras reales.
- Evolución del cerebro: explorar fine-tuning, LoRA y aprendizaje por refuerzo
  a partir de experiencias y correcciones seleccionadas. Cada bicho podría
  desarrollar adaptaciones propias de sus pesos.
- Herencia e intercambio de conocimientos entre individuos, sin modificar
  directamente las memorias ajenas.
- Posible integración futura en OpenCnidarios-DeFi.
- Respaldo y recuperación de las memorias individuales.

## Criterios de desarrollo

Versiones pequeñas, pruebas verificables y memoria persistente.
Las ideas exploradas no modifican el roadmap hasta que se acuerdan.

## Información del mundo

- Recogida diaria mediante Tavily y RSS.
- Memoria informativa con continuidad entre jornadas.
- Selección y contraste de afirmaciones relevantes.
- Verificaciones incorporadas al razonamiento del agente.
- Ejecución integrada mediante ciclo_diario.py.

Pendiente de perfeccionamiento:
- Twitter/X y ampliación de fuentes internacionales.
- Mayor cobertura tecnológica, regulatoria, fiscal y de seguridad.
- Seguimiento específico de los activos en cartera.
- Evaluación de la continuidad informativa entre jornadas.
