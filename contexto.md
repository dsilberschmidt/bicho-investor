# Bicho Investor — Contexto de continuidad

Actualizado: 2026-12-06.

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

Las secciones siguientes documentan etapas historicas del desarrollo.

## Filosofía

Estudia mucho, se informa todos los días, opera poco, aprende.

Estudiar para decidir mejor, no para acumular conocimiento.
Horizonte de inversión de medio y largo plazo.
Mantener la cartera es una decisión válida.

## Roadmap acordado

1. Migración a Kimi: completada.
2. Aprendizaje autónomo: primera etapa funcional.
3. Información del mundo: primera etapa funcional.
4. Gestión de cartera: oportunidades, riesgos, costes e impuestos.
5. Operaciones reales: capital inicial de 10 EUR, seguridad y supervisión.
6. Autonomía continua: ejecución periódica y evaluación de resultados.

Las posibilidades adicionales están en Future del README.
No constituyen cambios del roadmap.

## Estado técnico

- Repositorio: dsilberschmidt/bicho-investor.
- Directorio: ~/Proyectos/bicho-investor.
- Python: .venv/bin/python.
- Base de este desarrollo: 738b1ec.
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

Estos cambios fueron incorporados en 738b1ec.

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


## Estado actual: información del mundo

- 17 noticias Tavily y 18 RSS recuperadas.
- Cuatro canales RSS operativos; ESMA pendiente.
- Primer informe diario guardado.
- Tres afirmaciones contrastadas: confirmada, parcial y no demostrada.
- Memoria informativa y verificaciones incorporadas a bicho.py.
- Ciclo diario integrado; --check superado.
- Componentes probados individualmente.
- Pendiente probar el ciclo completo en una nueva jornada.
- Evaluaciones de Kimi no verificadas independientemente.
- Persiste una atención excesiva a Bitcoin y stablecoins.
- Twitter/X y ampliación de fuentes quedan pendientes.
- No se realizan operaciones financieras.

## Estado actual: cartera y Uniswap

- Nacimiento: 5 de diciembre de 2026.
- Capital inicial real: 6,733425159 EUR.
- Wallet independiente en Base con firmante aislado.
- Keystore cifrado y respaldado.
- Docker rootless operativo.
- Patrimonio real consultado directamente en Base.
- Referencias pasivas BTC, ETH y 50/50 operativas.
- Cerebro informado de su patrimonio y rendimiento.
- Decisiones de inversion: mantener, comprar o vender.
- Exploracion de oportunidades en cualquier mercado.
- Solicitud de acceso a mercados no disponibles.
- Catalogo inicial de 197 activos en Base, no restrictivo.
- Cotizador general Uniswap V2, V3 y V4.
- Solicitudes de cotizacion conectadas al cerebro.
- Simulacion ETH a USDC exitosa en Base.
- Sin compraventas reales realizadas.
- Financiacion documentada; valoracion fiscal pendiente.
- Datos privados y credenciales fuera de GitHub.

## Estado actual: firma y ejecucion

- Construccion independiente de transacciones Uniswap V3.
- Simulacion exitosa contra el contrato real en Base.
- Preparacion de ordenes con cotizacion, nonce, gas y vencimiento.
- Firmante aislado en Docker sin conexion a Internet.
- Firma verificada con clave descartable y con wallet real.
- Verificacion de correspondencia entre orden y transaccion firmada.
- Rechazo de instrucciones alteradas.
- Compras limitadas provisionalmente a pools V3 directos.
- Transmision todavia deshabilitada.
- Ventas ERC-20 pendientes.
- Ninguna compraventa real ejecutada.

## Compraventa real verificada

- Compra ETH a USDC exitosa en Base.
- Autorizacion exacta de USDC exitosa.
- Venta USDC a ETH exitosa.
- Tres transacciones registradas automaticamente.
- Saldo final: 0.005395919087717851 ETH.
- USDC y autorizacion restante: cero.
- Perdida neta de la prueba: 0.0139% en ETH.
- Operaciones tecnicas autorizadas por el usuario,
  no decisiones autonomas del bicho.
- Pendiente generalizar ejecucion a otros tokens,
  valorar cartera multiactivo y calcular fiscalidad.
- Ejecucion autonoma todavia no habilitada.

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

## 6 de diciembre — Primera noche

- Cuatro ciclos ejecutados, tres decisiones financieras.
- Publicacion automatica cada dos minutos mediante systemd.
- Descarte individual de verificaciones invalidas.
- Uso obligatorio de herramientas durante la investigacion educativa.
- Validacion funcional pendiente en el proximo ciclo.
