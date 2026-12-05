# Bicho Investor

Agente autónomo de inversión y aprendizaje.

Objetivo: observar mercados, investigar, decidir, recordar y aprender.
Cada bicho conserva su identidad, cerebro, memoria e historial.

## Estado actual — 6 de diciembre de 2026

- Capital real inicial: 6,733425159 EUR.
- Cerebro Kimi mediante Nebius.
- Informacion internacional mediante Tavily y RSS.
- Contraste de noticias y continuidad temporal de opiniones.
- Memoria persistente y tesis de inversion revisables.
- Compraventa real ETH/ERC-20 mediante Uniswap en Base.
- Circuito ETH-USDC-ETH probado con fondos reales.
- Firmante aislado, sin acceso a Internet.
- Ejecucion autonoma sin aprobacion humana por operacion.
- Valoracion multiactivo y referencias BTC, ETH y 50/50.
- Registro automatico de transacciones y comisiones.
- Contabilidad fiscal provisional mediante FIFO.
- Aprendizaje autonomo integrado en el ciclo vital.
- Calendario: inicio inmediato, tres intervalos de dos horas,
  once de seis horas y posteriormente uno diario.
- Primer ciclo autonomo completo, sin errores.
- Primera decision autonoma del ciclo: mantener ETH.
- Web publica: https://dsilberschmidt.github.io/bicho-investor-live/

### Validaciones pendientes

- Primera compraventa decidida autonomamente, cuando corresponda.
- Valoracion real con posiciones ERC-20.
- Primera sesion automatica completa de estudio profundo.
- Completar costes fiscales de adquisicion y tratamiento de comisiones.
- Actualizacion automatica de la web.

Las operaciones se limitan provisionalmente a pools V3 directos.
El cotizador admite tambien V2 y V4.
No se fuerza ninguna compraventa para demostrar funcionalidad.

## Historial de primeras versiones

- v0.0001: nacimiento, memoria persistente y conexión con Qwen mediante Nebius.
- v0.0002: consulta de mercados y precios en euros mediante Kraken.
- v0.0003: consulta de cierres diarios y comparación histórica.
- v0.0004: registro de preguntas que el bicho quiere investigar.
- v0.0005: investigación con herramientas, datos históricos de Kraken,
  búsqueda web independiente mediante Tavily y conclusiones persistentes.
- v0.0006: dos exámenes diagnósticos de inversiones: 12/12 en fundamentos y revisión humana de tres casos abiertos.
  Resultados: [Evaluación v0.0006](docs/examenes-v0.0006.md).

En aquellas primeras versiones todavia no realizaba operaciones financieras.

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

## Ideas originales de evolucion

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

## Roadmap para la entrega

1. Grabar el video.
2. Consolidar la presentacion en ETHGlobal.
3. Revisar las decisiones y el aprendizaje nocturno.
4. Mejorar la web publica y automatizar su actualizacion.
5. Entregar antes de las 18:00 de Barcelona del 6 de diciembre.

## Despues del hackaton

- Cartera virtual independiente de 10000 EUR.
- Migracion a Google Cloud.
- Ampliacion de mercados y rutas de compraventa.
- Evaluacion independiente del aprendizaje y coherencia.
- Perfeccionamiento de la contabilidad fiscal.
