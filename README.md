# Dashboard · Estufas ahorradoras y Reforestación — Vivamos Mejor Guatemala

Tablero interactivo de monitoreo del **diagnóstico de estufas ahorradoras (2025)** y del **monitoreo de parcelas de reforestación (feb 2025 – may 2026)** en Sololá, Chimaltenango y Totonicapán, dentro del área del **Corredor Biocultural Zunil, Atitlán y Acatenango**.

Una iniciativa de **Vivamos Mejor Guatemala** con el apoyo de **Vivamos**, **German Cooperation (Deutsche Zusammenarbeit)** y **Global Nature Fund**.

> El tablero es **un solo archivo** (`index.html`, ~1 MB) con datos, mapas y librerías incluidos.
> Solo necesita internet para la imagen satelital y las fuentes tipográficas.

---

## Qué muestra

| Sección | Contenido |
|---|---|
| **Portada** | Cifras generales: viviendas, personas, parcelas, cuerdas, familias en ambos programas, hectáreas del corredor |
| **Resumen** | Indicadores de estufas y reforestación (clic en cada uno para ir a su gráfica) |
| **Mapa** | Imagen satelital Esri · viviendas · parcelas (tamaño = cuerdas) · polígonos de parcela · corredor biocultural · vínculos vivienda↔parcela · mapa de calor del consumo de leña |
| **Estufas** | Forma de cocinar, estado de la cocina, salud, consumo y precio de leña, árboles preferidos, piso, encuestadores, listado |
| **Reforestación** | Cuerdas por municipio, solicitadas vs asignadas, avance mensual, proyecto, sexo, tenencia, uso del suelo, pendiente, técnicos, listado |
| **Impacto conjunto** | Familias presentes en ambos programas, cobertura, leña consumida vs ahorrada (supuesto ajustable) |

**Filtros:** municipio · proyecto · rango de fechas · solo dentro del corredor · solo el área visible del mapa.
**Extras:** modo oscuro (para proyector), exportar CSV de cada listado, imprimir, uso con teclado y lector de pantalla.

> 💡 **Ficha por municipio para donantes:** elige un municipio en el filtro → botón **Imprimir** → "Guardar como PDF".

---

## Publicar en GitHub Pages

1. Sube este repositorio a GitHub.
2. En el repositorio: **Settings → Pages → Source: Deploy from a branch → Branch: `main` / `(root)` → Save**.
3. En 1–2 minutos estará en `https://<usuario>.github.io/<repositorio>/`.

> ⚠️ **Visibilidad:** `index.html` contiene nombres de participantes, coordenadas GPS de viviendas y parcelas, y datos de salud del hogar.
> Si el repositorio es **público**, cualquier persona con el enlace (y los buscadores) puede verlos.
> Para compartirlo solo con donantes, usa un **repositorio privado** (GitHub Pages privado requiere plan *Team/Enterprise*) o envía el archivo `index.html` directamente.

---

## Actualizar con nuevos datos de Kobo

```bash
# 1. Instalar dependencias (una sola vez)
pip install -r requirements.txt

# 2. Copiar las exportaciones a data/raw/ con estos nombres exactos:
#    data/raw/estufas.xlsx         ← Kobo: Diagnóstico-estufas-VMG-2025
#    data/raw/reforestacion.xlsx   ← Kobo: Monitoreo_Reforestacion_1_VMG
#    data/raw/corredor.json        ← Corredor biocultural (Esri JSON de ArcGIS)

# 3. Regenerar todo
python scripts/build_all.py
```

**Formato de exportación en Kobo:** *Data → Downloads →* Export type **XLS**, Value and header format **Labels**, **Include all versions** ✔, **Include media URLs** ✔.

> Los archivos de `data/raw/` **no se suben** a GitHub (ver `.gitignore`): contienen DPI y teléfonos que el tablero no necesita.

### Qué hace cada script

| Script | Función |
|---|---|
| `scripts/corredor.py` | Convierte el corredor de **GTM** (Transversa de Mercator, meridiano −90.5°) a lat/lon WGS84 y lo simplifica (~40 m). Verifica el área: 95,801 ha. |
| `scripts/prep.py` | Limpia los Excel: normaliza municipios, comunidades, proyectos y técnicos; detecta vínculos vivienda↔parcela; marca qué puntos están dentro del corredor. |
| `scripts/logos.py` | Recorta y optimiza los logos de `assets/logos/`. |
| `scripts/build.py` | Une plantilla + librerías + datos en `index.html`. |
| `scripts/build_all.py` | Ejecuta los cuatro pasos en orden. |

Para cambiar textos, colores o gráficas, edita `src/template.html` y vuelve a correr `python scripts/build_all.py`.

---

## Metodología y notas sobre los datos

**Vínculos vivienda ↔ parcela** (pestaña *Impacto conjunto*)
- **Misma persona:** mismo número de teléfono, **o** mismo nombre de pila (se aceptan variantes: Evelyn/Evelin, Josefa/Josefina, Hermelinda/Hermelida) + mismos apellidos + parcela a ≤ 2 km de la vivienda.
- **Posible familiar:** comparten dos apellidos y la parcela está a ≤ 1 km de la vivienda. *Es una aproximación: conviene confirmarla en campo.*
- Los teléfonos solo se usan para comparar; **no** se incluyen en el tablero.
- Resultado actual: 9 personas en ambos programas + 3 hogares con posible familiar (12 hogares).

**Ahorro de leña:** el porcentaje de ahorro con estufa mejorada es un **supuesto ajustable** (por defecto 50 %), no proviene de la encuesta. Reemplázalo por el dato medido del programa cuando exista.

**Unidades:** 1 cuerda = 25 × 25 varas ≈ 0.0437 ha. 1 tarea de leña según uso local.

**Pendientes de calidad de datos**
- 24 parcelas sin municipio registrado (aparecen como "Sin dato").
- Las 87 viviendas del diagnóstico están **fuera** del polígono del corredor; 22 de 257 parcelas (9 %) están dentro.
- Las fotos enlazan a KoboToolbox y requieren sesión iniciada con permisos sobre el proyecto.

---

## Estructura

```
dashboard-vmg/
├── index.html              ← tablero listo para publicar (generado)
├── src/template.html       ← diseño, estilos y lógica (editar aquí)
├── scripts/                ← procesamiento y armado
├── data/
│   ├── raw/                ← exportaciones originales (NO se suben)
│   └── processed/          ← datos limpios en JSON (generados)
├── assets/logos/           ← logos originales
├── vendor/                 ← librerías JavaScript (copias locales)
├── requirements.txt
└── README.md
```

## Créditos y licencias

- Datos: Vivamos Mejor Guatemala — KoboToolbox. Corredor biocultural: capa institucional (ArcGIS).
- Imagen satelital: © Esri, Maxar, Earthstar Geographics. Mapas base: Esri, © OpenStreetMap.
- Librerías: [Leaflet](https://leafletjs.com) (BSD-2), [Leaflet.markercluster](https://github.com/Leaflet/Leaflet.markercluster) (MIT), [Leaflet.heat](https://github.com/Leaflet/Leaflet.heat) (BSD-2), [Chart.js](https://www.chartjs.org) (MIT). Licencias en `vendor/`.
- Tipografías: Outfit y Work Sans (Google Fonts, OFL). Íconos: Lucide (ISC).
- Logos: propiedad de cada organización, usados en el marco del proyecto.
