"""Arma index.html autocontenido: plantilla + librerías (vendor/) + datos procesados.

Uso: python scripts/build.py   (desde la raíz del repositorio)
"""
import re, base64, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
rd = lambda p: re.sub(r'//# sourceMappingURL=.*', '', open(p, encoding='utf-8').read())

css = rd(P('vendor', 'leaflet.css'))
css = re.sub(r'url\((images/[^)]+\.png)\)',
             lambda m: 'url(data:image/png;base64,' + base64.b64encode(open(P('vendor', m.group(1)), 'rb').read()).decode() + ')', css)
css += rd(P('vendor', 'MarkerCluster.css')) + rd(P('vendor', 'MarkerCluster.Default.css'))
js = '\n'.join(rd(P('vendor', f)) for f in ['leaflet.js', 'leaflet.markercluster.js', 'leaflet-heat.js', 'chart.umd.js'])

t = open(P('src', 'template.html'), encoding='utf-8').read()
t = t.replace('<style>', '<style>\n' + css + '\n', 1)
t = t.replace('</style>', '</style>\n<script>\n' + js.replace('</script', '<\\/script') + '\n</script>', 1)
for ph, f in [('__DATA__', 'data.json'), ('__CORR__', 'corredor.json'), ('__LOGOS__', 'logos.json')]:
    t = t.replace(ph, open(P('data', 'processed', f), encoding='utf-8').read())
open(P('index.html'), 'w', encoding='utf-8').write(t)
print(f'index.html generado ({len(t.encode())/1e6:.2f} MB)')
