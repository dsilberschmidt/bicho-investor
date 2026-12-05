
import json
import sys
import subprocess
from pathlib import Path
from datetime import datetime, timezone

PASOS = (
    'informarse.py',
    'recoger_rss.py',
    'analizar_noticias.py',
    'seleccionar_verificaciones.py',
    'contrastar_noticias.py',
    'evaluar_noticias.py',
    'bicho.py',
)


def analisis_realizado(dia):
    p = Path('data/experiencias.jsonl')
    if not p.exists():
        return False
    return any(
        r.get('fecha', '')[:10] == dia
        and r.get('respuesta', '').strip()
        for r in (
            json.loads(x)
            for x in p.read_text().splitlines() if x.strip()
        )
    )


def main():
    dia = datetime.now(timezone.utc).date().isoformat()
    check = '--check' in sys.argv

    for paso in PASOS:
        if not Path(paso).is_file():
            raise SystemExit('Falta ' + paso)

    for paso in PASOS:
        if paso == 'bicho.py' and analisis_realizado(dia):
            print('Analisis del bicho ya realizado hoy', flush=True)
            continue

        print('\n=== ' + paso + ' ===', flush=True)

        if not check:
            subprocess.run([sys.executable, '-u', paso], check=True)

    print('Plan comprobado' if check else 'Ciclo terminado')


if __name__ == '__main__':
    main()
