# Bicho Investor — Contexto de continuidad

Actualizado: 2026-12-05.

## Filosofía

Estudia mucho, se informa todos los días, opera poco, aprende.

Estudiar para decidir mejor, no para acumular conocimiento.
Horizonte de inversión de medio y largo plazo.
Mantener la cartera es una decisión válida.

## Roadmap acordado

1. Migración a Kimi: completada.
2. Aprendizaje autónomo: en desarrollo avanzado.
3. Información del mundo: noticias, web, fuentes primarias y mercados.
4. Gestión de cartera: oportunidades, riesgos, costes e impuestos.
5. Operaciones reales: capital inicial de 10 EUR, seguridad y supervisión.
6. Autonomía continua: ejecución periódica y evaluación de resultados.

Las posibilidades adicionales están en Future del README.
No constituyen cambios del roadmap.

## Estado técnico

- Repositorio: dsilberschmidt/bicho-investor.
- Directorio: ~/Proyectos/bicho-investor.
- Python: .venv/bin/python.
- Base confirmada: main y origin/main en 4b3c22a.
- Modelo: moonshotai/Kimi-K3.1-Pro, reasoning_effort=low.
- Configuración centralizada en cerebro.py.
- Nebius para inferencia, Tavily para web, Kraken para mercados.
- Variables de entorno: NEBIUS_API_KEY y TAVILY_API_KEY.
- Las memorias de data/ están excluidas de Git.
- Todavía no se realizan operaciones financieras.

## Desarrollo posterior a 4b3c22a

- priorizar.py: priorización de preguntas educativas.
- reformular.py: preguntas generalizables y útiles para invertir.
- planear.py: investigación con herramientas y fuentes web.
- auditar.py: evaluación crítica de la evidencia.
- extraer_fuentes.py: extracción de dos documentos primarios.
- bicho.py: incorporación de revisiones educativas al contexto.

Estos cambios están locales y pendientes de commit.

## Criterios educativos

Prioridades:

- 5: seguridad crítica y protección de fondos.
- 4: indispensable para la próxima operación.
- 3: importante antes de ampliar el temario.
- 2: útil sin urgencia.
- 1: posponer.
- 0: ignorar.

Consultar fuentes primarias cuando aporte valor.
Reutilizar evidencia y limitar el gasto por pregunta.
Distinguir hechos, hipótesis e incertidumbres.
Cerrar sesiones de estudio sin exigir respuestas exhaustivas.
Comprobar el aprendizaje mediante problemas nuevos y decisiones posteriores.

## Última investigación

Liquidez, costes, flujos y riesgo de contraparte durante estrés de mercado.

- Investigación inicial auditada: parcial.
- Documentos BIS Papers 138 y NY Fed Staff Report 1073 extraídos.
- Contenido total recuperado: 249149 caracteres.
- Revisión con Kimi realizada: 8317 tokens totales.
- Resultado guardado en data/revisiones.jsonl.
- Sesión terminada; conocimiento todavía parcial.
- No repetir la extracción ni la revisión.
- No emprender el estudio exhaustivo sugerido por el auditor.

bicho.py ya incorpora las revisiones.
Comprobación local: Revisiones disponibles: 1.
Ejecución real exitosa: 9 experiencias y 4 preguntas educativas.
El análisis reconoce los límites de la evidencia sobre flujos.
La mejora causal atribuible al estudio todavía no está demostrada.
Primera etapa educativa funcional; siguiente etapa: información del mundo.


## Próximo paso concreto

1. Ejecutar bicho.py y comprobar cómo utiliza lo estudiado.
2. Evaluar si corresponde una prueba breve de aplicación del conocimiento.
3. Revisar los cambios y actualizar esta documentación.
4. Commit y push realizados por el usuario.
5. Continuar con información del mundo.

No se ha demostrado todavía una mejora efectiva en decisiones.
La selección documental fue heurística y la revisión conserva incertidumbres.
La carga de todas las revisiones deberá limitarse cuando crezca la memoria.

## Método de trabajo obligatorio

- Separar diseño de programación.
- Una pregunta del usuario no modifica el plan ni autoriza cambios.
- No ampliar el alcance sin acuerdo explícito.
- Un paso pequeño y comprobado por vez.
- Código visible y probado antes de proponer su ejecución.
- Usar --check antes de llamadas reales.
- Avisar previamente del consumo de créditos.
- Reutilizar datos existentes; no repetir consultas innecesarias.
- GitHub exclusivamente para lectura por parte del asistente.
- El usuario ejecuta modificaciones, commits y pushes desde su portátil.
- No restaurar, fusionar, borrar ni reconstruir trabajo sin autorización.
- Actualizar contexto.md antes de cada commit relevante.
- Priorizar un agente funcional frente a arquitecturas prematuras.
