"""
Genera la demo pública de AWI (GitHub Pages) en esta carpeta:
- mapa.html: mapa interactivo con la predicción 2025-2030 por barrios
  (solo predicción: los datos reales de AMAEM no se publican).
- juego.html: el juego de concienciación, sin enviar resultados a ninguna hoja externa.
- presentacion.html: copia de la presentación del proyecto.
Uso: python demo/build_demo.py
"""
import json, os, re, shutil, sys
import pandas as pd

DEMO = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(DEMO)
MAPA = os.path.join(BASE, "mapa")
src = open(os.path.join(MAPA, "build_map.py"), encoding="utf-8").read()


geo = json.load(open(os.path.join(MAPA, "barrios_alicante.geojson"), encoding="utf-8"))
df = pd.read_csv(os.path.join(MAPA, "predicciones_2025_2030_agregado.csv"), sep=";")
df["Fecha"] = pd.to_datetime(df["Fecha"])

# Fragmento de build_map.py con el emparejamiento de nombres (paso 3)
paso3 = src[src.index("# ── 3. Name mapping"):src.index("# ── 4. Build data structure")]
ctx = {"geo": geo, "df_all": df.rename(columns={"Prediccion": "pred"}), "pd": pd}
exec("import unicodedata\n" + paso3, ctx)
amaem_to_geo = ctx["amaem_to_geo"]

pred_geo = {}
for _, r in ctx["df_all"].iterrows():
    g = amaem_to_geo.get(r["Barrio"])
    if not g:
        continue
    k = f"{int(r['Anio'])}_{int(r['Mes'])}"
    pred_geo.setdefault(g, {}).setdefault(k, {"real": None, "pred": 0, "diff": None})
    pred_geo[g][k]["pred"] += r["pred"]
for g in pred_geo:
    for k in pred_geo[g]:
        pred_geo[g][k]["pred"] = round(pred_geo[g][k]["pred"], 1)
for f in geo["features"]:
    n = f["properties"]["barrio"]
    f["properties"]["data"] = pred_geo.get(n, {})
    f["properties"]["has_data"] = n in pred_geo
stats = {}
for y in range(2025, 2031):
    for m in range(1, 13):
        k = f"{y}_{m}"
        v = [pred_geo[n][k]["pred"] for n in pred_geo if k in pred_geo[n]]
        if v:
            stats[k] = {"min": round(min(v), 1), "max": round(max(v), 1)}

t = open(os.path.join(MAPA, "template.html"), encoding="utf-8").read()
reps = [
    ('"%%GEO_DATA%%"', json.dumps(geo, ensure_ascii=True)),
    ('"%%STATS_DATA%%"', json.dumps(stats, ensure_ascii=True)),
    ("Predicci&oacute;n 2024-2030", "Predicci&oacute;n 2025-2030"),
    ('id="yearSubLabel">2024', 'id="yearSubLabel">2025'),
    ("2024 &mdash; Datos reales vs predicci&oacute;n", "2025 &mdash; Predicci&oacute;n del modelo"),
    ("var currentYear=2024", "var currentYear=2025"),
    ("currentView='semaforo'", "currentView='prediccion'"),
    ("hasRealData=true", "hasRealData=false"),
    ("for(var y=2024;", "for(var y=2025;"),
    ("(y===2024?' active has-real':'')", "(y===2025?' active':'')"),
    ("hasRealData=(currentYear===2024);", "hasRealData=false;"),
]
for a, b in reps:
    if a not in t:
        print("AVISO: no encontrado en template:", a[:60])
    t = t.replace(a, b)
# Oculta el botón del semáforo (necesita datos reales)
t = t.replace('<div class="view-btn active" id="btnSemaforo"', '<div class="view-btn" id="btnSemaforo" style="display:none"')
t = t.replace('<div class="view-btn" id="btnPrediccion"', '<div class="view-btn active" id="btnPrediccion"')
open(os.path.join(DEMO, "mapa.html"), "w", encoding="utf-8").write(t)

j = open(os.path.join(BASE, "juego", "juego_awi.html"), encoding="utf-8").read()
j = re.sub(r"var GS_URL='[^']*';\s*var encoded=[^\n]*\n\s*var img=new Image\(\);\s*img\.src=[^\n]*\n\s*console\.log\([^\n]*\n",
           "// Demo pública: los resultados no se envían a ningún sitio\n", j)
j = j.replace("Acepto que mis respuestas se usen de forma agregada para mejorar la gestión del agua en Alicante.", "Entiendo que es una demo: mis respuestas no se guardan ni se envían.")
assert "script.google" not in j, "no se pudo quitar el envío a Google Sheets"
open(os.path.join(DEMO, "juego.html"), "w", encoding="utf-8").write(j)

shutil.copyfile(os.path.join(BASE, "AWI Presentación.html"), os.path.join(DEMO, "presentacion.html"))
# Los mapas base de CARTO piden ahora API key: se usa el mapa oscuro de Esri (gratuito con atribución)
ESRI = "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}"
for fn in ("mapa.html", "juego.html"):
    fp = os.path.join(DEMO, fn)
    h = open(fp, encoding="utf-8").read()
    h = re.sub(r"L\.tileLayer\('https://\{s\}\.basemaps\.cartocdn\.com/dark_all/\{z\}/\{x\}/\{y\}\{r\}\.png',\{[^}]*\}\)",
               "L.tileLayer('" + ESRI + "',{attribution:'Tiles &copy; Esri &mdash; Esri, DeLorme, NAVTEQ',maxZoom:16})", h)
    assert "cartocdn" not in h, fn
    open(fp, "w", encoding="utf-8").write(h)
print("Barrios con datos:", sum(f["properties"]["has_data"] for f in geo["features"]))
