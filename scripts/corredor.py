"""Convierte el corredor (Esri JSON exportado de ArcGIS, proyección GTM) a lat/lon WGS84 y lo simplifica.

Uso: python scripts/corredor.py CORREDOR_ESRI.json SALIDA.json
Tolerancia de simplificación: 0.0004° (~40 m). El área se reporta para verificar (95,801 ha).
"""
import json,sys
from pyproj import Transformer
from shapely.geometry import Polygon, MultiPolygon, mapping
from shapely.ops import unary_union
from shapely.validation import make_valid
g=json.load(open(sys.argv[1])); f=g['features'][0]
tr=Transformer.from_crs(g['spatialReference']['wkt'],'EPSG:4326',always_xy=True)
rings=[[tr.transform(x,y) for x,y in r] for r in f['geometry']['rings']]
# Esri: anillos exteriores en sentido horario, huecos antihorario
from shapely.geometry import LinearRing
outer=[];holes=[]
for r in rings:
    if len(r)<4: continue
    (holes if LinearRing(r).is_ccw else outer).append(r)
polys=[Polygon(o) for o in outer]
geom=make_valid(unary_union(polys))
for h in holes: geom=geom.difference(Polygon(h))
print('area raw (deg2)',geom.area,'outer',len(outer),'holes',len(holes))
s=geom.simplify(0.0004,preserve_topology=True)
s=s.buffer(0)
def rnd(c): 
    if isinstance(c[0],(float,int)): return [round(c[1],5),round(c[0],5)]   # [lat,lon] para Leaflet
    return [rnd(x) for x in c]
m=mapping(s); print(m['type'])
polys=[m['coordinates']] if m['type']=='Polygon' else list(m['coordinates'])
polys=[[[ [round(p[1],5),round(p[0],5)] for p in ring] for ring in poly] for poly in polys]
out={'nombre':'Corredor Biocultural Zunil, Atitlán y Acatenango','ha':round(f['attributes']['Hectares'],1),'polys':polys}
json.dump(out,open(sys.argv[2],'w'),separators=(',',':'))
b=s.bounds; print('bounds lon/lat',b, 'pts',sum(len(r) for p in polys for r in p))
