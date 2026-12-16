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

## Arranque, parada y recuperación

Este procedimiento se refiere a un reinicio de la instalación existente en
Ubuntu, no a una instalación desde cero ni a una migración. Usar Bash y
el directorio `~/Proyectos/bicho-investor`. Conservar `data/`, el keystore
cifrado, los directorios privados de órdenes y buzón y las imágenes Docker.
No copiar secretos al repositorio. Seguir las secciones 1 a 5 en orden. La sección 6 es opcional.

### 1. Credenciales

En Bitwarden, las cuatro entradas operativas son:

- Bicho - Nebius API
- Bicho - Tavily API
- Bicho - Uniswap API
- Bicho - Firmante

Las credenciales se copian mediante el botón de copia del
campo Password. Nunca se escriben directamente en comandos.

### 2. Parada ordenada

Comprobar que no hay ciclos activos, órdenes en el buzón ni transacciones sin reconciliar:

```bash
cd ~/Proyectos/bicho-investor && (
    if pgrep -af "[c]iclo_bicho.py --una-vez"; then
        echo "Ciclo activo: no detener"; exit 1
    fi
    test -d "$HOME/.bicho-buzon" || exit 1
    test -z "$(ls -A "$HOME/.bicho-buzon")" || {
        echo "Buzon no vacio: revisar, no borrar"; exit 1;
    }
    /usr/bin/python3 -c '
import json, time
from pathlib import Path
from ciclo_bicho import horas
p = Path("data/operaciones.jsonl")
rs = [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []
pendientes = {r["hash"] for r in rs if r["estado"] == "preparada"} - {r["hash"] for r in rs if r["estado"] in ("incluida", "revertida")}
print("Pendientes:", len(pendientes))
assert not pendientes, "No detener: reconciliar primero"
e = json.loads(Path("data/vida.json").read_text())
assert e["origen"] + horas(e["siguiente"])*3600 > time.time()+120, "Ciclo inminente: esperar a que termine"
print("OK: margen para parada")
' || exit 1
    cat data/vida.json
    tail -n 2 data/ciclos.jsonl
)
```

Si alguna comprobación falla, no detener ni vaciar el buzón por fuerza.
Si hay un ciclo activo o inminente, dejarlo terminar y repetir.
Si hay transacciones pendientes, reconciliarlas antes de continuar.
Realizar la parada inmediatamente después de las comprobaciones (no son
un bloqueo atómico del calendario).

Detener primero el proceso vital con Ctrl+C en su terminal.
Detener después el firmante con Ctrl+C en la suya.

Verificar:

```bash
pgrep -af "[v]ida_bicho.py --vivir"
docker --context rootless ps
```

El proceso vital y el contenedor bicho-firmante-activo
ya no deben aparecer. `pgrep` sin coincidencias es normal.
Volver a comprobar el buzón y las transacciones pendientes con las
comprobaciones anteriores (si el ciclo ya está vencido, la comprobación
del margen puede fallar; revisar el estado antes de continuar).
Solo entonces reiniciar Ubuntu mediante el mecanismo habitual e iniciar
sesión de usuario. No eliminar datos ni regenerar el keystore.

### 3. Arranque del firmante

Antes de arrancar, comprobar en una terminal que la instalación sigue presente:

```bash
cd ~/Proyectos/bicho-investor && (
    systemctl --user is-active docker.service || exit 1
    docker --context rootless image inspect --format "{{.Id}}" bicho-firmante:local bicho-cerebro:local || exit 1
    test -r "$HOME/.bicho-firmante/keystore.json" || exit 1
    test -d "$HOME/.bicho-buzon" || exit 1
    test -d "$HOME/.bicho-ordenes" || exit 1
    test -s data/vida.json || exit 1
    if pgrep -af "[v]ida_bicho.py --vivir"; then exit 1; fi
    docker --context rootless ps -a --format "{{.Names}}" || exit 1
)
```

No debe existir un contenedor `bicho-firmante-activo` ni otro proceso vital.
Si Docker no está activo, comprobar `systemctl --user status docker.service`;
si está simplemente detenido, `systemctl --user start docker.service` y
repetir las comprobaciones. Si faltan archivos o imágenes, no improvisar
una nueva instalación ni crear una nueva cartera.

En una terminal dedicada:

```bash
cd ~/Proyectos/bicho-investor && \
docker --context rootless run --rm -it \
    --name bicho-firmante-activo \
    --network none \
    --read-only \
    --cap-drop ALL \
    --security-opt no-new-privileges \
    -e PYTHONDONTWRITEBYTECODE=1 \
    -v "$PWD/firmante_autonomo.py:/app/firmante_autonomo.py:ro" \
    -v "$PWD/firmante.py:/app/firmante.py:ro" \
    -v "$PWD/firmar_orden.py:/app/firmar_orden.py:ro" \
    -v "$PWD/orden_venta.py:/app/orden_venta.py:ro" \
    -v "$PWD/venta.py:/app/venta.py:ro" \
    -v "$PWD/transmitir.py:/app/transmitir.py:ro" \
    -v "$PWD/cartera.py:/app/cartera.py:ro" \
    -v "$HOME/.bicho-firmante/keystore.json:/keystore.json:ro" \
    -v "$HOME/.bicho-buzon:/buzon:rw" \
    bicho-firmante:local \
    python -u firmante_autonomo.py --servicio
```

Cuando aparezca `Keystore:`, pegar la contraseña de **Bicho - Firmante**
desde Bitwarden y pulsar Intro. No se muestra al escribirla.
Confirmar `Firmante autonomo activo:` seguido de la dirección esperada
(compararla localmente con `data/cartera.json`, sin publicar la dirección).
El servicio queda esperando órdenes: que no vuelva el prompt es normal.
Mantener abierta esta terminal.

### 4. Arranque del ciclo vital

En otra terminal:

```bash
cd ~/Proyectos/bicho-investor && (
    set -o pipefail
    test -s data/vida.json || exit 1
    test "$(docker --context rootless inspect --format "{{.State.Running}}" bicho-firmante-activo)" = true || exit 1
    if pgrep -af "[v]ida_bicho.py --vivir"; then exit 1; fi

    IFS= read -rs -p "Bicho - Nebius API: " NEBIUS_API_KEY || exit 1
    echo
    IFS= read -rs -p "Bicho - Tavily API: " TAVILY_API_KEY || exit 1
    echo
    IFS= read -rs -p "Bicho - Uniswap API: " UNISWAP_API_KEY || exit 1
    echo

    test -n "$NEBIUS_API_KEY" &&
    test -n "$TAVILY_API_KEY" &&
    test -n "$UNISWAP_API_KEY" || exit 1

    export NEBIUS_API_KEY TAVILY_API_KEY UNISWAP_API_KEY

    systemd-inhibit --what=sleep:idle --mode=block \
        --why="Bicho Investor activo" \
        /usr/bin/python3 -u vida_bicho.py --vivir \
        2>&1 | tee -a data/vida.log
)
```

Pegar cada clave mediante Copiar contraseña en Bitwarden, pulsando Intro
tras cada una. Las claves permanecen ocultas durante su introducción
y no se guardan en el historial de Bash. Cancelar cualquiera interrumpe
el arranque. Las variables exportadas quedan en la subshell y sus hijos;
no son inaccesibles a procesos con permisos suficientes. Mantener abierta
esta segunda terminal. Debe mostrar `Proximo ciclo:` seguido de número
y fecha UTC; si hay un ciclo vencido, el programa puede iniciarlo en seguida.

No borrar data/vida.json: contiene el origen y el calendario
del agente. No lanzar un ciclo manual para recuperar el servicio.

### 5. Verificación

```bash
cd ~/Proyectos/bicho-investor && (
    pgrep -af "[v]ida_bicho.py --vivir"
    docker --context rootless ps
    systemd-inhibit --list --no-pager
    systemctl --user is-active docker.service
    systemctl --user is-active bicho-publicador.timer
    cat data/vida.json
    tail -n 3 data/vida.log
    tail -n 2 data/ciclos.jsonl
)
```

Confirmar un solo proceso Python vital (puede aparecer también su
`systemd-inhibit`), un firmante original activo, inhibidor `sleep:idle`,
Docker y temporizador activos, y que el origen y calendario se conservan.
El calendario omite ciclos antiguos según `vida_bicho.py`; si el próximo
ciclo está vencido, puede comenzar al arrancar. No forzar ciclos manuales.
Si el temporizador del publicador está simplemente detenido, ejecutar
`systemctl --user start bicho-publicador.timer` y comprobar de nuevo.
Docker rootless y el temporizador del publicador están habilitados para
iniciarse con la sesión de usuario. Verificar el código del siguiente ciclo
natural en `data/ciclos.jsonl` para confirmar la recuperación completa.

### 6. Funcionamiento con la tapa cerrada

Si el ordenador anfitrión es un portátil y debe continuar
funcionando con la tapa cerrada, utilizar una terminal dedicada:

```bash
systemd-inhibit --what=handle-lid-switch --mode=block \
    --why="Bicho nocturno" bash
```

Mantener abierta esa terminal mientras sea necesario.
No requiere modificar la configuración permanente del sistema.
