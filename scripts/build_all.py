"""Regenera TODO el dashboard en un paso.

Uso (desde la raíz del repositorio):
    python scripts/build_all.py

Lee de data/raw/:
    estufas.xlsx        -> exportación Kobo "Diagnóstico-estufas-VMG-2025" (XLS, labels, todas las versiones)
    reforestacion.xlsx  -> exportación Kobo "Monitoreo_Reforestacion_1_VMG"
    corredor.json       -> corredor biocultural (Esri JSON de ArcGIS)
"""
import subprocess, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
raw, proc = 'data/raw', 'data/processed'
need = ['estufas.xlsx', 'reforestacion.xlsx', 'corredor.json']
missing = [f for f in need if not os.path.exists(os.path.join(raw, f))]
if missing:
    sys.exit(f'Faltan archivos en {raw}/: {", ".join(missing)}')
os.makedirs(proc, exist_ok=True)
steps = [
    ['scripts/corredor.py', f'{raw}/corredor.json', f'{proc}/corredor.json'],
    ['scripts/prep.py', f'{raw}/estufas.xlsx', f'{raw}/reforestacion.xlsx', f'{proc}/data.json', f'{proc}/corredor.json'],
    ['scripts/logos.py', 'assets/logos', f'{proc}/logos.json'],
    ['scripts/build.py'],
]
for s in steps:
    print(f'\n▶ {s[0]}')
    subprocess.run([sys.executable] + s, check=True)
print('\n✔ Listo: abre index.html en el navegador.')
