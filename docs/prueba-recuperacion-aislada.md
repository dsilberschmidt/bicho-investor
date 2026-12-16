# Ensayo de recuperación operativa de El Bicho


### Objetivo y límites

El 16 de diciembre de 2026 creamos BichoDos para comprobar que
podíamos recuperar El Bicho después de reiniciar Ubuntu, sin detener
el agente original ni arriesgar su capital.

Conservamos este ensayo para futuros reinicios, migraciones e incidentes.

Requisitos: instalación original activa, Docker rootless, imágenes
bicho-firmante:local y bicho-cerebro:local y cuatro entradas de Bitwarden:

- Bicho - Nebius API
- Bicho - Tavily API
- Bicho - Uniswap API
- Bicho - Firmante
Se utilizan las credenciales reales, pero se crea una cartera nueva no
financiada con un keystore cifrado con la misma contraseña. No copiar el
keystore original. No se transmite ninguna transacción ni se ejecuta un
ciclo financiero completo. Las llamadas a las API consumen créditos.

Trabajar con dos terminales Bash nuevas o libres: T1 para el firmante de
prueba y T2 para las comprobaciones. No cerrar las terminales del original.
Los contenedores de prueba no deben montar datos privados originales.
No lanzar dos simulacros simultáneos con el mismo nombre de contenedor.

### P1. Crear y arrancar el firmante de prueba (T1)

```bash
cd ~/Proyectos/bicho-investor && (
    umask 077
    PRUEBA=$(mktemp -d "$HOME/Proyectos/bicho-dos-prueba.XXXXXX") || exit 1
    echo "Directorio de prueba: $PRUEBA"

    mkdir "$PRUEBA/buzon" "$PRUEBA/data" &&
    cp vida_bicho.py ciclo_bicho.py "$PRUEBA/" &&
    cp data/vida.json "$PRUEBA/data/" &&
    docker --context rootless run --rm -it \
        --network none --read-only --cap-drop ALL \
        --security-opt no-new-privileges \
        -e PYTHONDONTWRITEBYTECODE=1 \
        -v "$PRUEBA:/prueba:rw" \
        bicho-firmante:local python -c '
import json
from pathlib import Path
from getpass import getpass
from eth_account import Account
cuenta = Account.create()
clave = getpass("Contraseña del firmante: ")
assert clave
with Path("/prueba/keystore.json").open("x") as f:
    json.dump(Account.encrypt(cuenta.key, clave), f)
print("Keystore de prueba creado")
' &&
    docker --context rootless run --rm -it \
        --name bicho-dos-firmante \
        --network none --read-only --cap-drop ALL \
        --security-opt no-new-privileges \
        -e PYTHONDONTWRITEBYTECODE=1 \
        -v "$PWD/firmante_autonomo.py:/app/firmante_autonomo.py:ro" \
        -v "$PWD/firmante.py:/app/firmante.py:ro" \
        -v "$PWD/firmar_orden.py:/app/firmar_orden.py:ro" \
        -v "$PWD/orden_venta.py:/app/orden_venta.py:ro" \
        -v "$PWD/venta.py:/app/venta.py:ro" \
        -v "$PWD/transmitir.py:/app/transmitir.py:ro" \
        -v "$PWD/cartera.py:/app/cartera.py:ro" \
        -v "$PRUEBA/keystore.json:/keystore.json:ro" \
        -v "$PRUEBA/buzon:/buzon:rw" \
        bicho-firmante:local python -u firmante_autonomo.py --servicio
)
```

Anotar la ruta de prueba impresa. Pegar dos veces la contraseña de
**Bicho - Firmante**: al crear el keystore y al aparecer `Keystore:`.
Debe aparecer `Firmante autonomo activo:` con una dirección nueva.
Mantener T1 abierta; el servicio queda esperando órdenes.

En T2, comprobar antes de enviar una orden que el contenedor de prueba
usa la red `none`, que sus montajes de buzón y keystore pertenecen al
nuevo directorio y que el original sigue separado:

```bash
cd ~/Proyectos/bicho-investor && (
    docker --context rootless inspect --format '{{.HostConfig.NetworkMode}} {{range .Mounts}}{{.Source}} -> {{.Destination}} RW={{.RW}}; {{end}}' bicho-dos-firmante bicho-firmante-activo
)
```

No continuar si hay un montaje privado compartido o si la red del
firmante de prueba no es `none`.

### P2. Firmar y verificar una orden sin transmitir (T2)

```bash
cd ~/Proyectos/bicho-investor && \
docker --context rootless exec bicho-dos-firmante python -u -c '
import json, time
from pathlib import Path
from eth_account import Account
from firmante import compra_v3, ROUTER
k = json.loads(Path("/keystore.json").read_text())
direccion = "0x"+k["address"].removeprefix("0x")
token = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"
plazo = int(time.time())+200
datos = compra_v3(direccion,token,100,10**15,1300000,plazo)
orden = {"resumen":{"token_out":token},"fee_pool":100,
    "minimo_unidades":1300000,"vencimiento":plazo,
    "tx":{"chainId":8453,"type":2,"from":direccion,"to":ROUTER,
    "value":hex(10**15),"data":"0x"+datos.hex(),"nonce":0,
    "gas":200000,"maxFeePerGas":10000000,"maxPriorityFeePerGas":1000000}}
p = Path("/buzon/prueba.orden.json")
salida = p.with_suffix(".hex")
error = p.with_suffix(".error")
assert not any(x.exists() for x in (p,salida,error))
tmp = p.with_suffix(".tmp")
tmp.write_text(json.dumps(orden))
tmp.replace(p)
print("Orden de prueba depositada")
for _ in range(20):
    if error.exists():
        raise RuntimeError(error.read_text())
    if salida.exists():
        recuperada = Account.recover_transaction(salida.read_text().strip())
        assert recuperada.lower() == direccion.lower()
        print("OK: firma autonoma verificada")
        break
    time.sleep(1)
else:
    raise RuntimeError("No se obtuvo la firma")
'
```

El criterio es `OK: firma autonoma verificada`. La firma identifica la
cuenta de prueba; no se prueba inclusión en blockchain. No transmitir
el archivo `.hex`. Esta orden usa nonce 0; no repetirla sobre el mismo
firmante/buzón. Si hace falta repetir P2, crear un simulacro nuevo tras
una parada y limpieza controladas.

### P3-P5. Operaciones reales con Nebius, Tavily y Uniswap (T2)

```bash
cd ~/Proyectos/bicho-investor && (
    IFS= read -rs -p "Bicho - Nebius API: " NEBIUS_API_KEY || exit 1
    echo
    IFS= read -rs -p "Bicho - Tavily API: " TAVILY_API_KEY || exit 1
    echo
    IFS= read -rs -p "Bicho - Uniswap API: " UNISWAP_API_KEY || exit 1
    echo
    test -n "$NEBIUS_API_KEY" && test -n "$TAVILY_API_KEY" &&
    test -n "$UNISWAP_API_KEY" || exit 1
    export NEBIUS_API_KEY TAVILY_API_KEY UNISWAP_API_KEY

    SWAPPER=$(docker --context rootless exec bicho-dos-firmante python -c '
import json
from eth_utils import to_checksum_address
print(to_checksum_address(json.load(open("/keystore.json"))["address"]))
') || exit 1
    export SWAPPER

    docker --context rootless run --rm --read-only \
        --cap-drop ALL --security-opt no-new-privileges \
        -e PYTHONDONTWRITEBYTECODE=1 \
        -e NEBIUS_API_KEY -e TAVILY_API_KEY -e UNISWAP_API_KEY -e SWAPPER \
        -v "$PWD/cerebro.py:/app/cerebro.py:ro" \
        bicho-cerebro:local python -u -c '
import os, json
from urllib.request import Request, urlopen
from openai import OpenAI
from cerebro import MODEL, parametros_modelo

def post(url, datos, headers):
    req = Request(url, json.dumps(datos).encode(),
        {"Content-Type":"application/json", **headers})
    with urlopen(req, timeout=60) as r:
        return json.load(r)

def nebius():
    c = OpenAI(base_url="https://api.tokenfactory.nebius.com/v1/",
        api_key=os.environ["NEBIUS_API_KEY"], timeout=60, max_retries=0)
    r = c.chat.completions.create(model=MODEL, **parametros_modelo(),
        messages=[{"role":"user","content":"Responde solamente OK"}],
        max_tokens=512)
    assert r.choices[0].message.content

def tavily():
    r = post("https://api.tavily.com/search",
        {"query":"Ethereum official documentation","max_results":1},
        {"Authorization":"Bearer "+os.environ["TAVILY_API_KEY"]})
    assert r["results"]

def uniswap():
    r = post("https://trade-api.gateway.uniswap.org/v1/quote",
        {"type":"EXACT_INPUT","amount":"1000000000000000",
         "tokenInChainId":8453,"tokenOutChainId":8453,
         "tokenIn":"0x0000000000000000000000000000000000000000",
         "tokenOut":"0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913",
         "swapper":os.environ["SWAPPER"],"slippageTolerance":0.5},
        {"x-api-key":os.environ["UNISWAP_API_KEY"]})
    assert r["quote"]

fallos = 0
for nombre, prueba in [("Nebius",nebius),("Tavily",tavily),("Uniswap",uniswap)]:
    try:
        prueba()
        print(nombre+": OK")
    except Exception as e:
        fallos += 1
        print(nombre+": ERROR", type(e).__name__,
              getattr(e,"status_code",getattr(e,"code","")))
raise SystemExit(1 if fallos else 0)
'
)
```

Pegar las tres credenciales según el prompt. Los resultados esperados
son `Nebius: OK`, `Tavily: OK` y `Uniswap: OK`. El contenedor tiene red
para las consultas, pero no monta keystores, buzones ni datos de cartera.
Uniswap utiliza solo la dirección pública de prueba y solicita una
cotización; no crea ni envía una transacción.

Si falla Tavily con `URLError`, repetir solo esa operación con diagnóstico:

```bash
cd ~/Proyectos/bicho-investor && (
    IFS= read -rs -p "Bicho - Tavily API: " TAVILY_API_KEY || exit 1
    echo
    test -n "$TAVILY_API_KEY" || exit 1
    export TAVILY_API_KEY
    docker --context rootless run --rm --read-only \
        --cap-drop ALL --security-opt no-new-privileges \
        -e PYTHONDONTWRITEBYTECODE=1 -e TAVILY_API_KEY \
        bicho-cerebro:local python -u -c '
import os, json
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
req = Request("https://api.tavily.com/search",
    json.dumps({"query":"Ethereum official documentation","max_results":1}).encode(),
    {"Content-Type":"application/json","Authorization":"Bearer "+os.environ["TAVILY_API_KEY"]})
try:
    with urlopen(req, timeout=60) as r:
        assert json.load(r)["results"]
    print("Tavily: OK")
except HTTPError as e:
    print("Tavily: HTTP",e.code)
    raise SystemExit(1)
except URLError as e:
    print("Tavily:",type(e.reason).__name__,str(e.reason))
    raise SystemExit(1)
'
)
```

No continuar si queda alguna API sin comprobar. Estas consultas no
prueban todos los métodos ni el ciclo integrado de producción.

### P6. Recuperar el calendario sin ejecutar un ciclo (T2)

```bash
cd ~/Proyectos/bicho-investor && (
    ORIGINAL="$PWD"
    BUZON=$(docker --context rootless inspect \
        --format '{{range .Mounts}}{{if eq .Destination "/buzon"}}{{.Source}}{{end}}{{end}}' \
        bicho-dos-firmante) || exit 1
    PRUEBA=$(dirname "$BUZON")
    [[ "$PRUEBA" == "$HOME/Proyectos/bicho-dos-prueba."* ]] || exit 1
    cd "$PRUEBA" || exit 1
    cmp data/vida.json "$ORIGINAL/data/vida.json" || exit 1
    test ! -e cartera.py || exit 1
    python3 -c '
import json, time
from pathlib import Path
from ciclo_bicho import horas
e = json.loads(Path("data/vida.json").read_text())
assert e["origen"] + horas(e["siguiente"])*3600 > time.time()+120
print("OK: calendario recuperado, sin ciclo inmediato")
' || exit 1
    set -o pipefail
    systemd-inhibit --what=sleep:idle --mode=block \
        --why="BichoDos prueba" \
        timeout --foreground --signal=INT --kill-after=3s 10s \
        /usr/bin/python3 -u vida_bicho.py --vivir \
        2>&1 | tee -a data/vida.log
    resultado=$?
    test "$resultado" -eq 124 || exit 1
    cmp data/vida.json "$ORIGINAL/data/vida.json" &&
    echo "OK: estado vital conservado"
)
```

El programa debe anunciar el mismo próximo ciclo que el original. Tras
diez segundos se espera `KeyboardInterrupt`, estado 124 de `timeout`
y `OK: estado vital conservado`. El estado copiado no debe modificarse.
No se cargan API en esta prueba. Si cambió el calendario original o está
por vencer, no forzar un ciclo: repetir con un simulacro actualizado,
tras detener y limpiar el anterior. Solo se copiaron los dos módulos de
calendario, no los módulos financieros ni el resto de datos.

### P7. Parada y limpieza (T1 y T2)

Antes de detener el firmante, conservar en T2 la ruta exacta impresa en P1
(o recuperarla mediante la inspección de montajes de P1). Confirmar que
P6 terminó. Pulsar Ctrl+C en T1, exclusivamente en BichoDos. Verificar
desde T2:

```bash
cd ~/Proyectos/bicho-investor && (
    docker --context rootless ps -a --format '{{.Names}}'
    pgrep -af '[v]ida_bicho.py --vivir'
    systemd-inhibit --list --no-pager
)
```

Debe quedar el firmante original `bicho-firmante-activo` y su proceso
vital, pero no `bicho-dos-firmante` ni el inhibidor `BichoDos prueba`.
Comprobar además que la ruta de trabajo del proceso Python vital que
queda es la del original (`readlink /proc/PID/cwd`, sustituyendo PID por
el PID de Python mostrado por pgrep). No confundirlo con su inhibidor.

Solo tras verificar la parada, limpiar el directorio exacto de P1. El
siguiente comando pide esa ruta, comprueba su ubicación y nombre, y
muestra su contenido antes de pedir confirmación. No usar comodines
para eliminar directorios. Nunca introducir la ruta del original.

```bash
cd ~/Proyectos/bicho-investor && (
    if docker --context rootless container inspect bicho-dos-firmante >/dev/null 2>&1; then
        echo "Firmante de prueba aun existente"; exit 1
    fi
    docker --context rootless ps >/dev/null || exit 1
    IFS= read -r -p "Ruta exacta de BichoDos: " PRUEBA || exit 1
    [[ -d "$PRUEBA" && ! -L "$PRUEBA" ]] || exit 1
    [[ "$(dirname "$(realpath "$PRUEBA")")" == "$(realpath "$HOME/Proyectos")" ]] || exit 1
    [[ "$(basename "$PRUEBA")" =~ ^bicho-dos-prueba\.[[:alnum:]]{6}$ ]] || exit 1
    test -f "$PRUEBA/vida_bicho.py" && test -f "$PRUEBA/keystore.json" && test -d "$PRUEBA/buzon" || exit 1
    ls -la -- "$PRUEBA"
    IFS= read -r -p "Escribi BORRAR para eliminar solo esta prueba: " confirmar || exit 1
    [[ "$confirmar" == BORRAR ]] || exit 1
    rm -r -- "$PRUEBA" && echo "Directorio de prueba eliminado"
)
```

### Registro de validación

16 de diciembre de 2026: P1 y P2 correctas; Nebius y Uniswap correctas;
Tavily produjo un `URLError` de causa no determinada y respondió bien
al repetir; P6 correcto (ciclo 22 y estado conservado). P7 todavía
pendiente al redactar esta sección. La recuperación real tras reiniciar
Ubuntu también está pendiente. Las comprobaciones adicionales y la
limpieza documentadas aquí deben validarse localmente antes de marcar
el procedimiento completo como probado. No se hizo una transacción
real ni se probó un ciclo integrado completo en BichoDos.
