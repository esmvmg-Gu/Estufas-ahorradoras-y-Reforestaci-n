"""Recorta márgenes blancos, redimensiona los logos y los guarda como data-URI en un JSON.

Uso: python scripts/logos.py assets/logos data/processed/logos.json
Nombres esperados en la carpeta: vivamos_mejor_guatemala.png, vivamos.jpg, german_cooperation.jpg, global_nature_fund.jpg
"""
import sys, io, json, base64, os
from PIL import Image, ImageChops
folder, out_path = sys.argv[1], sys.argv[2]
FILES = {'vmg': 'vivamos_mejor_guatemala.png', 'vivamos': 'vivamos.jpg', 'giz': 'german_cooperation.jpg', 'gnf': 'global_nature_fund.jpg'}
out = {}
for key, name in FILES.items():
    im = Image.open(os.path.join(folder, name)).convert('RGBA')
    flat = Image.alpha_composite(Image.new('RGBA', im.size, (255, 255, 255, 255)), im).convert('RGB')
    diff = ImageChops.difference(flat, Image.new('RGB', im.size, (255, 255, 255)))
    im = im.crop(diff.point(lambda v: 255 if v > 18 else 0).getbbox())
    h = 160; im = im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
    buf = io.BytesIO()
    if key == 'vmg': im.save(buf, 'PNG', optimize=True); mime = 'png'
    else: im.convert('RGB').save(buf, 'JPEG', quality=88, optimize=True); mime = 'jpeg'
    out[key] = f'data:image/{mime};base64,' + base64.b64encode(buf.getvalue()).decode()
    print(f'{key}: {im.size}, {len(buf.getvalue())//1024} KB')
json.dump(out, open(out_path, 'w'))
