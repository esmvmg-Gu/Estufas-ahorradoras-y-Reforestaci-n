"""Limpia los Excel exportados de KoboToolbox y genera data/processed/data.json.

Uso: python scripts/prep.py ESTUFAS.xlsx REFORESTACION.xlsx SALIDA.json [CORREDOR.json]
- Normaliza municipios, comunidades, proyectos y técnicos.
- Detecta vínculos vivienda <-> parcela (misma persona / posible familiar).
  Los teléfonos SOLO se usan para comparar; no se escriben en la salida. Tampoco el DPI.
- Si se pasa CORREDOR.json, marca qué puntos caen dentro del corredor (campo "cor").
"""
import pandas as pd, json, unicodedata, re, sys
e=pd.read_excel(sys.argv[1]); r=pd.read_excel(sys.argv[2])
def key(s): return unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().lower().strip()
CANON={'solola':'Sololá','sol0la':'Sololá','patzun':'Patzún','patzun, chimaltenango':'Patzún','totonicapan':'Totonicapán',
 'san andres semetabaj':'San Andrés Semetabaj','san andres semetabaja':'San Andrés Semetabaj','san andres andres':'San Andrés Semetabaj',
 'santa catarina':'Santa Catarina Palopó','santa catarina palopo':'Santa Catarina Palopó','santa catarina polopo':'Santa Catarina Palopó',
 'san lucas toliman':'San Lucas Tolimán','san antonio palopo':'San Antonio Palopó','santa lucia utatlan':'Santa Lucía Utatlán',
 'san jose chacaya':'San José Chacayá','nahuala':'Nahualá','santa clara la laguna':'Santa Clara la Laguna','san juan la laguna':'San Juan la Laguna',
 'santa maria visitacion':'Santa María Visitación','caliaj':'Sololá'}
def canon(s):
    if pd.isna(s) or str(s).strip()=='' : return None
    s=re.sub(r'^\d+\.\s*','',str(s).strip()); k=key(s)
    if k.startswith('otro'): return None
    return CANON.get(k, s.strip())
def num(v):
    try: 
        f=float(v); return None if pd.isna(f) else f
    except: return None
def s(v): return None if pd.isna(v) else str(v).strip()

E=[]
comcols=[c for c in e.columns if c.startswith('2.1.') and 'Comunidad' in c]+['2.1.12.1 Especificar que comunidad/sector']
for _,x in e.iterrows():
    lat,lon=num(x['_5.3  Capture la coordenada de la vivienda_latitude']),num(x['_5.3  Capture la coordenada de la vivienda_longitude'])
    m=canon(x['2.1 Municipio']) or canon(x['2.1.12 Especificar que municipio']) or 'Sin dato'
    com=None
    for c in comcols:
        v=s(x[c])
        if v and not key(v).startswith('otro'): com=v;break
    if not com:
        v=s(x.get('2.1.3.1 Especificar que comunidad/sector SMV')); com=v
    cocina=s(x['3.1 ¿De que forma cocina los alimentos en su hogar?'])
    if cocina=='Otros -Especificar-': cocina='Otros'
    piso=s(x['3.5 ¿De que material es el piso de la cocina?'])
    if piso and ' Piso/' in piso: piso='Mixto'
    est=s(x['3.3 ¿Cuál es el estado del lugar en donde cocina?']); est={'Regula':'Regular'}.get(est,est)
    arb=[a for a in ['Aliso','Encino/Chicharra','Pino','Ciprés','Hule'] if num(x[f'3.9 ¿Qué tipo árbol prefiere para uso de leña?/{a}'])==1]
    ob=[a for a in ['Compra','Recolecta'] if num(x[f'3.7  Como obtiene su leña /{a}'])==1]
    E.append(dict(lat=lat,lon=lon,mun=m,com=com,nom=s(x['1.3 Nombre del entrevistado']),enc=s(x['1.2 Nombre del encuestador/a']) or 'Sin dato',
      fecha=str(x['1.1 Fecha de la entrevista'])[:10] if not pd.isna(x['1.1 Fecha de la entrevista']) else None,
      pers=num(x['2.3 Total de personas que viven en el hogar']),cocina=cocina or 'Sin dato',estado=est or 'Sin dato',piso=piso or 'Sin dato',
      salud=s(x['3.1.2 Ha sentido alguna molestia en su salud por uso de un lugar inadecuado para cocinar']) or 'Sin dato',
      molest=s(x['3.1.2.1 Que tipo de molestias ha sentido? ']),tareas=num(x['3.8  ¿Cuántas tareas de leña consume al mes?']),
      horas=num(x['3.7.3 Cuantas horas a la semana dedican para recolectar y trasladar leña al hogar']),
      precio=s(x['3.7.2 A que precio compra compra la leña? ']),obt=ob,arb=arb,
      refo=s(x['4.2 ¿Ha participado en actividades de reforestacion?']),alt=num(x['_5.3  Capture la coordenada de la vivienda_altitude']),
      foto=s(x['3.6  Tomar una fotografía del lugar donde  esta ubicada la cocina/estufa_URL'])))
R=[]
USOS=['Suelo desnudo','Agricultura','Pastizal','Arbusto/Matorral','Agroforestal','Arboles dispersos','Enriquecimiento del bosque']
for _,x in r.iterrows():
    proj=s(x['A.1.3 Proyecto al que responde']); proj=re.sub(r'^\d+\.\s*','',proj) if proj else 'Sin dato'
    if proj.startswith('Otros'): proj='Otros'
    m=canon(x['A.1.3.2 Municipio VMS']) or canon(x['A. Especificar Municipio VMS']) or canon(x['A.1.3.3 Municipio BMZ']) or canon(x['A.Especificar que municipio BMZ']) or canon(x['A.1.3.1 Especifique a que proyecto corresponde'])
    if m in ('San José Xepatan','Franklinia'): m=None
    poly=None; pv=s(x['A.1.14 Tomar coordenadas de la parcela'])
    if pv:
        poly=[[float(p.split()[0]),float(p.split()[1])] for p in pv.split(';') if p.strip()]
    enc=s(x['A.1.2 Nombre del entrevistador']); enc=re.sub(r'^\d+\.\s*','',enc.split(' ')[0]+' '+enc.split(' ')[1]) if enc else 'Sin dato'
    f=x['A.1.1 Entre la fecha y hora de monitoreo de parcela']
    R.append(dict(lat=num(x['_A.1.13 Capture la localización GPS de la parcela_latitude']),lon=num(x['_A.1.13 Capture la localización GPS de la parcela_longitude']),
      mun=m or 'Sin dato',proy=proj,com=s(x['A.1.4 Nombre de la comunidad']),lugar=s(x['A.1.5 Nombre del lugar o sector reforestacion']),
      nom=s(x['A.1.6 Nombre del Participante']),sexo=s(x['A.1.6 Sexo del participante']) or 'Sin dato',fam=s(x['A.1.7 Numero de personas que componen la familia']) or 'Sin dato',
      ten=s(x['A.1.9 Tenencia de la tierra']) or 'Sin dato',sol=num(x['A.1.10 Numero de cuerdas solicitadas']),asig=num(x['A.1.15 Cuerdas asignadas a reforestar']),
      uso=[u for u in USOS if num(x[f'A.1.11 Uso del suelo/{u}'])==1],
      pend=[p for p in ['0 a 12%','12 a 26%','26 a 36%','36 a 55%','55 a 75%'] if num(x[f'A.1.12 Pendiente del terreno/{p}'])==1],
      enc=enc,fecha=str(f)[:10] if not pd.isna(f) else None,alt=num(x['_A.1.13 Capture la localización GPS de la parcela_altitude']),
      poly=poly,obs=s(x['A.1.17 Observaciones finales']),foto=s(x['A.1.16 Tome una foto de la parcela a reforestar_URL'])))
json.dump(dict(E=E,R=R),open(sys.argv[3],'w'),ensure_ascii=False,separators=(',',':'))
from collections import Counter
print(Counter(d['mun'] for d in E)); print(Counter(d['mun'] for d in R)); print(Counter(d['enc'] for d in R)); print(Counter(d['proy'] for d in R))

# ---- vínculos vivienda <-> parcela (teléfono solo para comparar, no se exporta) ----
import math
def nn(s): return '' if pd.isna(s) else re.sub(r'\s+',' ',key(s)).strip()
STOP={'de','la','del','y','los','las'}
def toks(s): return [t for t in nn(s).split() if t not in STOP and len(t)>2]
def ph(s): return '' if pd.isna(s) else re.sub(r'\D','',str(s).split('.')[0])[-8:]
def lev(a,b):
    p=list(range(len(b)+1))
    for i,ca in enumerate(a,1):
        c=[i]
        for j,cb in enumerate(b,1): c.append(min(p[j]+1,c[j-1]+1,p[j-1]+(ca!=cb)))
        p=c
    return p[-1]
def km(a,b):
    if None in (a['lat'],a['lon'],b['lat'],b['lon']): return None
    la1,lo1,la2,lo2=map(math.radians,(a['lat'],a['lon'],b['lat'],b['lon']))
    return 6371*2*math.asin(math.sqrt(math.sin((la2-la1)/2)**2+math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2))
for d in E: d['lk']=[]
for d in R: d['lk']=[]
pairs=[]
for i,x in e.iterrows():
    te=toks(x['1.3 Nombre del entrevistado']); pe=ph(x['2.5  Numero de telefono o celular para futuro contacto'])
    if not te: continue
    for j,y in r.iterrows():
        tr=toks(y['A.1.6 Nombre del Participante']); pr=ph(y['A.1.8 Numero de telefono'])
        if not tr: continue
        dk=km(E[i],R[j]); near=dk is None or dk<=2
        sur=set(te[1:])&set(tr[1:])
        a,b=te[0],tr[0]; pre=len(__import__('os').path.commonprefix([a,b]))
        firstok=a==b or (lev(a,b)==1 and min(len(a),len(b))>=5 and a[-1]==b[-1]) or pre>=5
        needsur=min(2,len(te)-1,len(tr)-1)
        tipo=crit=None
        if pe and len(pe)==8 and pe==pr: tipo,crit='p','Teléfono y nombre' if firstok else 'Teléfono'
        elif firstok and needsur>=1 and len(sur)>=needsur and near: tipo,crit='p','Nombre'
        elif len(sur)>=2 and dk is not None and dk<=1: tipo,crit='f','Mismos apellidos a ≤1 km'
        if tipo:
            pairs.append((i,j,tipo,crit,None if dk is None else round(dk,2)))
# si una vivienda ya tiene "misma persona", no listar familiares de esa misma vivienda con la misma parcela
for i,j,t,c,dk in pairs:
    E[i]['lk'].append([j,t,c,dk]); R[j]['lk'].append([i,t,c,dk])
for k,d in enumerate(E): d['id']=k
for k,d in enumerate(R): d['id']=k
json.dump(dict(E=E,R=R),open(sys.argv[3],'w'),ensure_ascii=False,separators=(',',':'))
print('pairs',len(pairs),'persona',sum(p[2]=='p' for p in pairs),'familia',sum(p[2]=='f' for p in pairs))

# ---- puntos dentro del corredor ----
if len(sys.argv)>4:
    from shapely.geometry import Point, Polygon, MultiPolygon
    c=json.load(open(sys.argv[4]))
    mp=MultiPolygon([Polygon([(q[1],q[0]) for q in poly[0]],[[(q[1],q[0]) for q in h] for h in poly[1:]]) for poly in c['polys']]).buffer(0)
    for lst in (E,R):
        for d in lst: d['cor']=None if d['lat'] is None else mp.contains(Point(d['lon'],d['lat']))
    print('dentro del corredor -> viviendas',sum(bool(d['cor']) for d in E),'parcelas',sum(bool(d['cor']) for d in R))
    json.dump(dict(E=E,R=R),open(sys.argv[3],'w'),ensure_ascii=False,separators=(',',':'))
