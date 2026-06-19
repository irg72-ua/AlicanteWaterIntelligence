"""
Genera el mapa interactivo AWI con:
- 2024: prediccion vs real (semaforo verde/amarillo/rojo para detectar averias)
- 2025-2030: solo prediccion (proyeccion futura)
"""
import json
import os
import unicodedata
import pandas as pd
import numpy as np

print("Construyendo mapa interactivo AWI...")

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
FASE3_DATA = os.path.join(BASE, 'output_final', 'datos')
MAPA_DIR = os.path.dirname(__file__)
OUTPUT_MAPA = os.path.join(BASE, 'output_final', 'mapa')
os.makedirs(OUTPUT_MAPA, exist_ok=True)

# ── 1. Load GeoJSON ──────────────────────────────────────────────
with open(os.path.join(MAPA_DIR, 'barrios_alicante.geojson'), 'r', encoding='utf-8') as f:
    geo = json.load(f)

# ── 2. Load prediction data ─────────────────────────────────────
df_2024 = pd.read_csv(os.path.join(FASE3_DATA, 'predicciones_2024.csv'), sep=';')
df_2024['Fecha'] = pd.to_datetime(df_2024['Fecha'])
df_2024_agg = df_2024.groupby(['Barrio', 'Fecha']).agg(
    real=('Consumo_m3', 'sum'),
    pred=('Prediccion', 'sum'),
).reset_index()
df_2024_agg['Anio'] = df_2024_agg['Fecha'].dt.year
df_2024_agg['Mes'] = df_2024_agg['Fecha'].dt.month

df_futuro = pd.read_csv(os.path.join(FASE3_DATA, 'predicciones_2025_2030_agregado.csv'), sep=';')
df_futuro['Fecha'] = pd.to_datetime(df_futuro['Fecha'])
df_futuro.rename(columns={'Prediccion': 'pred'}, inplace=True)
df_futuro['real'] = None

df_all = pd.concat([
    df_2024_agg[['Barrio', 'Fecha', 'Anio', 'Mes', 'real', 'pred']],
    df_futuro[['Barrio', 'Fecha', 'Anio', 'Mes', 'real', 'pred']]
], ignore_index=True)

print(f"Total registros: {len(df_all)}")

# ── 3. Name mapping ─────────────────────────────────────────────
def normalizar(s):
    if s and s[0].isdigit() and '-' in s:
        s = s.split('-', 1)[1]
    nfkd = unicodedata.normalize('NFKD', s)
    return nfkd.encode('ASCII', 'ignore').decode('ASCII').upper().strip()

nombres_geo = [feat['properties']['barrio'] for feat in geo['features']]
geo_norm_dict = {}
for name in nombres_geo:
    norm = normalizar(name)
    geo_norm_dict[norm] = name
    for part in norm.split(' - '):
        part = part.strip()
        if len(part) > 3:
            geo_norm_dict[part] = name

mapeo_manual = {
    '25-ALTOZANO - CONDE LUMIARES': 'ALTOZANO-CONDE LUMIARES',
    '14-ENSANCHE DIPUTACION': 'ENSANCHE - DIPUTACI\u00d3N',
    '33-MORANT -SAN NICOLAS BARI': 'LO MORANT - SAN NICOL\u00c1S DE BARI',
    '15-POLIGONO SAN BLAS': 'POL\u00cdGONO DE SAN BLAS',
    '23-RAVAL ROIG -V. DEL SOCORRO': 'RABAL ROIG - VIRGEN DEL SOCORRO',
    '24-SAN BLAS - SANTO DOMINGO': 'SAN BLAS - SANTO DOMINGO',
    '27-SAN FERNANDO-PRIN. MERCEDES': 'SAN FERNANDO - PRINCESA MERCEDES',
    '26-SIDI IFNI - NOU ALACANT': 'SIDI IFNI - NOU ALACANT',
    '53-POLIGONO ATALAYAS': 'POL\u00cdGONO INDUSTRIAL LAS ATALAYAS',
    '54-POLIGONO VALLONGA': 'POL\u00cdGONO INDUSTRIAL PLA DE LA VALLONGA',
    '28-EL PALMERAL': 'EL PALMERAL -URBANOVA - TABARCA',
    '29-URBANOVA': 'EL PALMERAL -URBANOVA - TABARCA',
    'LA CA\u00d1ADA': 'CA\u00d1ADA DEL FENOLLAR',
    'TABARCA': 'EL PALMERAL -URBANOVA - TABARCA',
    '41-PLAYA DE SAN JUAN': 'PLAYA DE SAN JUAN',
}

amaem_to_geo = {}
for barrio in df_all['Barrio'].unique():
    if barrio in mapeo_manual:
        amaem_to_geo[barrio] = mapeo_manual[barrio]
        continue
    norm = normalizar(barrio)
    if norm in geo_norm_dict:
        amaem_to_geo[barrio] = geo_norm_dict[norm]
        continue
    for geo_norm, geo_orig in geo_norm_dict.items():
        if norm in geo_norm or geo_norm in norm:
            amaem_to_geo[barrio] = geo_orig
            break

# ── 4. Build data structure ─────────────────────────────────────
pred_geo = {}
for _, row in df_all.iterrows():
    geo_name = amaem_to_geo.get(row['Barrio'])
    if not geo_name:
        continue
    key = f"{int(row['Anio'])}_{int(row['Mes'])}"
    if geo_name not in pred_geo:
        pred_geo[geo_name] = {}
    if key not in pred_geo[geo_name]:
        pred_geo[geo_name][key] = {'real': 0, 'pred': 0, 'has_real': False}
    pred_geo[geo_name][key]['pred'] += row['pred']
    if row['real'] is not None and not pd.isna(row['real']):
        pred_geo[geo_name][key]['real'] += row['real']
        pred_geo[geo_name][key]['has_real'] = True

for geo_name in pred_geo:
    for key in pred_geo[geo_name]:
        d = pred_geo[geo_name][key]
        d['pred'] = round(d['pred'], 1)
        if d['has_real'] and d['pred'] > 0:
            d['real'] = round(d['real'], 1)
            d['diff'] = round((d['real'] - d['pred']) / d['pred'] * 100, 2)
        else:
            d['real'] = None
            d['diff'] = None
        del d['has_real']

for feature in geo['features']:
    name = feature['properties']['barrio']
    if name in pred_geo:
        feature['properties']['data'] = pred_geo[name]
        feature['properties']['has_data'] = True
    else:
        feature['properties']['data'] = {}
        feature['properties']['has_data'] = False

global_stats = {}
for year in range(2024, 2031):
    for mes in range(1, 13):
        key = f"{year}_{mes}"
        vals = [pred_geo[n][key]['pred'] for n in pred_geo if key in pred_geo[n]]
        if vals:
            global_stats[key] = {'min': round(min(vals), 1), 'max': round(max(vals), 1)}

geo_json_str = json.dumps(geo, ensure_ascii=True)
stats_json_str = json.dumps(global_stats, ensure_ascii=True)
n_data = sum(1 for f in geo['features'] if f['properties']['has_data'])
print(f"Barrios con datos: {n_data}")

# ── 5. HTML ──────────────────────────────────────────────────────
# Using a separate file to avoid escaping issues
with open(os.path.join(MAPA_DIR, 'template.html'), 'r', encoding='utf-8') as f:
    html_template = f.read()

html_out = html_template.replace('"%%GEO_DATA%%"', geo_json_str).replace('"%%STATS_DATA%%"', stats_json_str)

with open(os.path.join(OUTPUT_MAPA, 'mapa_AWI.html'), 'w', encoding='utf-8') as f:
    f.write(html_out)

print(f"Mapa guardado: output_final/mapa/mapa_AWI.html ({len(html_out)//1024} KB)")
