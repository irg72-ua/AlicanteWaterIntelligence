"""
Genera predicciones 2025-2030 con XGBoost + recalibración anual.

Método: Predicción recursiva con XGBoost pero recalibrando cada año
para evitar drift acumulativo. Incluye:
- Calendario real de cada año (días laborables, festivos, puentes)
- Tendencia climática (+0.15°C/año, tendencia mediterránea)
- Variación meteorológica natural (basada en varianza histórica)
- Proyección turística realista (INE Alicante, +3%/año)
- Ajuste por encuesta AWI (awi_respuestas) con peso progresivo según n encuestados

CORRECCIÓN v2: feature_names alineadas exactamente con FEATURES del notebook
(añadidas: Es_puente, Viajeros_total, Pernoctaciones_total, Turismo_var_interanual,
           Consumo_lag2, Consumo_lag3)
"""
import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.preprocessing import LabelEncoder
import warnings
warnings.filterwarnings('ignore')

# ── Módulo de encuesta AWI (peso progresivo según nº de respuestas) ─────────
try:
    import sys as _sys
    import os as _os
    _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
    from awi_survey_features import (
        cargar_features_encuesta,
        aplicar_ajuste_survey,
        calcular_peso,
    )
    _AWI_SURVEY_DISPONIBLE = True
except ImportError:
    _AWI_SURVEY_DISPONIBLE = False
    print("  [AWI-Survey] Módulo no encontrado. Predicciones sin ajuste de encuesta.")

np.random.seed(42)

print("=" * 60)
print("PREDICCIONES 2025-2030 (XGBoost + recalibracion anual) v2")
print("=" * 60)

# ── 1. Cargar datos y modelo ────────────────────────────────────
import os

if os.path.exists('datos_enriquecidos.csv'):
    datos_path = 'datos_enriquecidos.csv'
elif os.path.exists('../data/interim/datos_enriquecidos.csv'):
    datos_path = '../data/interim/datos_enriquecidos.csv'
else:
    datos_path = '../Fase2_Datos_Externos/datos_enriquecidos.csv'

if os.path.exists('modelo_xgboost_demanda.json'):
    modelo_path = 'modelo_xgboost_demanda.json'
elif os.path.exists('../output_final/modelo/modelo_xgboost_demanda.json'):
    modelo_path = '../output_final/modelo/modelo_xgboost_demanda.json'
else:
    modelo_path = '../Fase3_Modelo_Predictivo/modelo_xgboost_demanda.json'

df = pd.read_csv(datos_path, sep=';')
df['Fecha'] = pd.to_datetime(df['Fecha'])

model = xgb.XGBRegressor()
model.load_model(modelo_path)

le_barrio = LabelEncoder()
le_barrio.fit(df['Barrio'].unique())
le_uso = LabelEncoder()
le_uso.fit(df['Uso'].unique())

df['Barrio_enc'] = le_barrio.transform(df['Barrio'])
df['Uso_enc']    = le_uso.transform(df['Uso'])

print(f"Datos historicos: {df.shape}")
print(f"Modelo cargado:   {model.n_features_in_} features")

# ── Cargar features de encuesta AWI (tabla awi_respuestas) ───────────────────
# Rutas posibles del CSV de respuestas
_survey_paths = [
    os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'juego', 'respuestas_awi.csv'),
    os.path.join(os.getcwd(), '..', 'juego', 'respuestas_awi.csv'),
    'respuestas_awi.csv',
]
_survey_csv = next((p for p in _survey_paths if os.path.exists(os.path.normpath(p))), None)

if _AWI_SURVEY_DISPONIBLE and _survey_csv:
    _survey_csv = os.path.normpath(_survey_csv)
    FEATURES_ENCUESTA, PESO_ENCUESTA, N_ENCUESTADOS, _diag_enc = cargar_features_encuesta(
        _survey_csv, barrio_objetivo=None, verbose=True
    )
else:
    FEATURES_ENCUESTA, PESO_ENCUESTA, N_ENCUESTADOS = {}, 0.0, 0
    if not _AWI_SURVEY_DISPONIBLE:
        print("  [AWI-Survey] Módulo no disponible. Sin ajuste de encuesta.")
    else:
        print("  [AWI-Survey] CSV de respuestas no encontrado. Sin ajuste de encuesta.")

# ── 2. Meteorología: promedios + tendencia climática ─────────────
meteo_cols = ['Temp_media', 'Temp_max_media', 'Temp_max_absoluta', 'Temp_min_media',
              'Precipitacion_total', 'Dias_lluvia', 'Dias_calor_extremo', 'Dias_ola_calor']

meteo_media = df.groupby('Mes')[meteo_cols].mean().reset_index()
meteo_std   = df.groupby('Mes')[meteo_cols].std().reset_index()

def generar_meteo(mes, year):
    """Media historica + tendencia climatica + variacion natural."""
    row     = meteo_media[meteo_media['Mes'] == mes].iloc[0].copy()
    std_row = meteo_std[meteo_std['Mes'] == mes].iloc[0]

    delta = year - 2024
    trend = 0.15 * delta                        # +0.15°C/año

    row['Temp_media']         += trend
    row['Temp_max_media']     += trend
    row['Temp_max_absoluta']  += trend * 1.2
    row['Temp_min_media']     += trend * 0.8

    if row['Temp_max_media'] > 28:
        row['Dias_calor_extremo'] += max(0, delta * 0.3)
    if row['Temp_max_media'] > 32:
        row['Dias_ola_calor']     += max(0, delta * 0.1)

    for col in meteo_cols:
        noise = np.random.normal(0, std_row[col] * 0.3) if std_row[col] > 0 else 0
        row[col] = max(0, row[col] + noise)

    return row

# ── 3. Turismo futuro: proyección por mes ────────────────────────
TURISMO_TASA_ANUAL = 0.03      # 3% conservador (INE Alicante histórico)

turismo_media    = df.groupby('Mes')[['Viajeros_total', 'Pernoctaciones_total']].mean().reset_index()
turismo_base_yr  = int(df['Fecha'].dt.year.max())

def generar_turismo(mes, year):
    """Proyecta viajeros/pernoctaciones desde la media más reciente."""
    row    = turismo_media[turismo_media['Mes'] == mes].iloc[0]
    factor = (1 + TURISMO_TASA_ANUAL) ** (year - turismo_base_yr)

    viajeros      = max(0, float(row['Viajeros_total'])      * factor)
    pernoctaciones = max(0, float(row['Pernoctaciones_total']) * factor)
    turismo_var   = TURISMO_TASA_ANUAL + np.random.normal(0, 0.01)

    return viajeros, pernoctaciones, float(turismo_var)

# ── 4. Calendario REAL de cada año futuro ────────────────────────
def generar_calendario(year, mes):
    """Genera calendario real para un mes/año futuro incluyendo Es_puente."""
    start = pd.Timestamp(year, mes, 1)
    end   = start + pd.offsets.MonthEnd(0)
    days  = pd.date_range(start, end)

    n_dias       = len(days)
    n_fines      = sum(1 for d in days if d.weekday() >= 5)
    n_laborables = n_dias - n_fines

    festivos_fijos = [
        (1, 1), (1, 6), (3, 19), (5, 1), (8, 15),
        (10, 9), (10, 12), (11, 1), (12, 6), (12, 8), (12, 25),
    ]

    n_festivos = 0
    es_puente  = 0
    for fm, fd in festivos_fijos:
        if fm == mes:
            try:
                fdate = pd.Timestamp(year, fm, fd)
                dow   = fdate.weekday()
                if dow < 5:
                    n_festivos += 1
                if dow in [1, 3]:  # martes o jueves → puente
                    es_puente = 1
            except ValueError:
                pass

    dias_hogueras  = 5 if mes == 6 else 0
    ss_mes = {2025: 4, 2026: 4, 2027: 3, 2028: 4, 2029: 3, 2030: 4}
    es_semana_santa = 1 if ss_mes.get(year, 0) == mes else 0
    if es_semana_santa:
        n_festivos += 2

    es_verano  = 1 if mes in [7, 8] else 0
    es_navidad = 1 if mes == 12 else 0

    return {
        'N_dias_mes':      n_dias,
        'N_fines_semana':  n_fines,
        'N_laborables':    n_laborables - n_festivos,
        'N_festivos':      n_festivos,
        'Dias_hogueras':   dias_hogueras,
        'Es_semana_santa': es_semana_santa,
        'Es_verano':       es_verano,
        'Es_navidad':      es_navidad,
        'Es_puente':       es_puente,
    }

# ── 5. Tendencia histórica real por barrio ───────────────────────
anual = df.groupby(['Barrio', 'Uso', df['Fecha'].dt.year])['Consumo_m3'].sum().reset_index()
anual.columns = ['Barrio', 'Uso', 'Anio', 'Total']

tendencias = {}
for (barrio, uso), grp in anual.groupby(['Barrio', 'Uso']):
    grp    = grp.sort_values('Anio')
    totals = grp.set_index('Anio')['Total']
    base   = totals.get(2024, totals.iloc[-1])

    if len(totals) >= 2:
        y = totals.index.values.astype(float)
        v = totals.values.astype(float)
        slope    = np.polyfit(y, v, 1)[0]
        tasa     = (slope / v.mean()) if v.mean() > 0 else 0
        tasa     = np.clip(tasa, -0.08, 0.08)
    else:
        tasa = 0

    tendencias[(barrio, uso)] = {'base_2024': base, 'tasa_anual': tasa}

print("\nTendencias por barrio (ejemplos):")
for b in ['MONNEGRE', '3-CENTRO', '41-PLAYA DE SAN JUAN', '1-BENALUA']:
    usos = [k for k in tendencias if k[0] == b]
    if not usos:
        continue
    tb  = sum(tendencias[k]['base_2024'] for k in usos)
    tt  = sum(tendencias[k]['tasa_anual'] * tendencias[k]['base_2024'] for k in usos)
    tp  = tt / tb if tb > 0 else 0
    print(f"  {b:40s}: base 2024={tb:>10,.0f} m3  tendencia={tp*100:+.1f}%/año")

# ── 5b. Datos infraestructura (medias históricas para proyección) ──────
# Agua suministrada
agua_sum_path = '../datos descargados/agua-suministrada-mensual.csv'
if os.path.exists(agua_sum_path):
    df_agua = pd.read_csv(agua_sum_path, sep=';')
    df_agua.columns = df_agua.columns.str.strip()
    col_agua = [c for c in df_agua.columns if 'suministrad' in c.lower() or 'agua' in c.lower()]
    if col_agua:
        agua_col = col_agua[0]
    else:
        agua_col = df_agua.columns[-1]
    col_mes = [c for c in df_agua.columns if c.upper() == 'MES'][0]
    agua_sum_media = df_agua.groupby(col_mes)[agua_col].mean().to_dict()
else:
    agua_sum_media = {m: 2000000 for m in range(1, 13)}

# EDAR (porcentaje reutilizada)
edar_path = '../datos descargados/edar-rincon-de-leon-mensual.csv'
if os.path.exists(edar_path):
    df_edar = pd.read_csv(edar_path, sep=';')
    df_edar.columns = df_edar.columns.str.strip()
    col_mes_e = [c for c in df_edar.columns if c.upper() == 'MES'][0]
    col_tratado = [c for c in df_edar.columns if 'TRATADO' in c.upper()][0]
    col_reut = [c for c in df_edar.columns if 'REUTILIZADA' in c.upper()][0]
    df_edar['pct'] = df_edar[col_reut] / df_edar[col_tratado].replace(0, np.nan)
    pct_reut_media = df_edar.groupby(col_mes_e)['pct'].mean().fillna(0.3).to_dict()
else:
    pct_reut_media = {m: 0.3 for m in range(1, 13)}

# Contadores telelectura (agregado por barrio)
if 'Total_contadores' in df.columns and 'Pct_telelectura' in df.columns:
    cont_info = {
        'Total_contadores': df['Total_contadores'].median(),
        'Pct_telelectura': df['Pct_telelectura'].median(),
    }
else:
    cont_info = {'Total_contadores': 5000, 'Pct_telelectura': 0.97}

print(f"Infraestructura: agua_sum={len(agua_sum_media)} meses, pct_reut={len(pct_reut_media)} meses, contadores={cont_info['Total_contadores']:.0f}")

# ── 6. Lista de features — extraída directamente del modelo ──
# En vez de hardcodear, leemos los feature_names del modelo XGBoost
feature_names = model.get_booster().feature_names
if feature_names is None:
    # Fallback: leer del JSON
    import json as _jf
    with open(modelo_path, 'r') as _mf:
        _mj = _jf.load(_mf)
    feature_names = _mj.get('learner', {}).get('feature_names', [])

print(f"\nFeatures del modelo: {len(feature_names)}")

# Calcular medias historicas de TODAS las features para usar como defaults
feature_defaults = {}
for fn in feature_names:
    if fn in df.columns:
        feature_defaults[fn] = float(df[fn].mean()) if df[fn].dtype in ['float64','int64','float32','int32'] else 0
    else:
        feature_defaults[fn] = 0
print(f"Features con default historico: {sum(1 for v in feature_defaults.values() if v != 0)}")

# ── 7. Preparar historial y predecir ─────────────────────────────
combos    = df[['Barrio', 'Uso', 'Barrio_enc', 'Uso_enc']].drop_duplicates()
df_sorted = df.sort_values(['Barrio', 'Uso', 'Fecha'])

historial = {}
for _, row in combos.iterrows():
    barrio, uso = row['Barrio'], row['Uso']
    mask = (df_sorted['Barrio'] == barrio) & (df_sorted['Uso'] == uso)
    hist = df_sorted[mask].sort_values('Fecha')
    consumos = hist['Consumo_m3'].values.tolist()
    contratos = hist['N_Contratos'].values.tolist()
    cpc = (hist['Consumo_m3'] / hist['N_Contratos'].replace(0, np.nan)).fillna(0).values.tolist()
    historial[(barrio, uso)] = {
        'consumos':  consumos.copy(),
        'contratos': contratos[-1] if contratos else 1,
        'cpc':       cpc.copy(),
    }

print("\nPrediccion recursiva con recalibracion anual...")
all_predictions = []

for year in range(2025, 2031):
    year_preds = {}

    for month in range(1, 13):
        meteo                           = generar_meteo(month, year)
        cal                             = generar_calendario(year, month)
        viajeros, pernoctaciones, t_var = generar_turismo(month, year)

        rows = []
        for _, combo in combos.iterrows():
            barrio, uso = combo['Barrio'], combo['Uso']
            key         = (barrio, uso)
            consumos    = historial[key]['consumos']

            lag1  = consumos[-1]  if len(consumos) >= 1  else 0
            lag2  = consumos[-2]  if len(consumos) >= 2  else lag1
            lag3  = consumos[-3]  if len(consumos) >= 3  else lag2
            lag6  = consumos[-6]  if len(consumos) >= 6  else lag1
            lag12 = consumos[-12] if len(consumos) >= 12 else consumos[-1]

            rolling3      = np.mean(consumos[-3:]) if len(consumos) >= 3 else np.mean(consumos)
            rolling6      = np.mean(consumos[-6:]) if len(consumos) >= 6 else np.mean(consumos)
            std3          = np.std(consumos[-3:]) if len(consumos) >= 3 else 0
            mismo_mes_ant = consumos[-12] if len(consumos) >= 12 else consumos[-1]
            cpc_lag1      = historial[key]['cpc'][-1] if historial[key]['cpc'] else 0

            es_verano_val   = 1 if month in [6, 7, 8] else 0
            temp_media_val  = meteo.get('Temp_media', 20)

            # Start with all defaults, then override what we calculate
            row_data = dict(feature_defaults)
            row_data.update({
                'Barrio': barrio, 'Uso': uso,
                'Barrio_enc': combo['Barrio_enc'], 'Uso_enc': combo['Uso_enc'],
                'Mes': month, 'Anio': year,
                'Mes_sin': np.sin(2 * np.pi * month / 12),
                'Mes_cos': np.cos(2 * np.pi * month / 12),
                # Meteo
                **{c: meteo[c] for c in meteo_cols if c in feature_names},
                # Calendario
                **{c: cal[c] for c in cal if c in feature_names},
                # Turismo proyectado
                'Viajeros_total':          viajeros,
                'Pernoctaciones_total':    pernoctaciones,
                # Infraestructura
                'Agua_suministrada_lag1':  agua_sum_media.get(month - 1 if month > 1 else 12, 2000000),
                'Pct_reutilizada':         pct_reut_media.get(month, 0.3),
                'Total_contadores':        cont_info['Total_contadores'],
                'Pct_telelectura':         cont_info['Pct_telelectura'],
                # Lags
                'Consumo_lag1':             lag1,
                'Consumo_lag2':             lag2,
                'Consumo_lag3':             lag3,
                'Consumo_lag6':             lag6,
                'Consumo_lag12':            lag12,
                'Consumo_rolling3':         rolling3,
                'Consumo_rolling6':         rolling6,
                'Consumo_std3':             std3,
                'Consumo_mismo_mes_anterior': mismo_mes_ant,
                'Consumo_por_contrato_lag1':  cpc_lag1,
                'Temp_x_verano':            temp_media_val * es_verano_val,
                'N_Contratos': historial[key]['contratos'],
            })
            rows.append(row_data)

        df_month = pd.DataFrame(rows)
        X        = df_month[feature_names].values
        preds    = np.maximum(model.predict(X), 0)

        # ── Estimación de litros/día base del modelo (para ajuste encuesta) ──
        # Aproximamos litros/día del modelo: consumo ciudad / contratos / días / N_barrios
        _n_barrios = max(len(combos), 1)
        _dias_mes  = pd.Timestamp(year, month, 1).days_in_month
        _total_contratos_est = df['N_Contratos'].sum() / df['Mes'].nunique()
        _litros_dia_base = (
            float(preds.sum()) * 1000 / max(_total_contratos_est, 1) / _dias_mes
        ) if _total_contratos_est > 0 else 200.0

        for idx, (_, combo) in enumerate(combos.iterrows()):
            barrio, uso = combo['Barrio'], combo['Uso']
            key         = (barrio, uso)
            pred_val    = float(preds[idx])

            # ── Ajuste por encuesta AWI (peso progresivo con n encuestados) ──
            if PESO_ENCUESTA > 0.001 and FEATURES_ENCUESTA:
                pred_val = aplicar_ajuste_survey(
                    pred_base=pred_val,
                    features_enc=FEATURES_ENCUESTA,
                    peso_enc=PESO_ENCUESTA,
                    litros_dia_modelo_base=_litros_dia_base,
                )

            if key not in year_preds:
                year_preds[key] = []
            year_preds[key].append(pred_val)

            historial[key]['consumos'].append(pred_val)
            n_contr = historial[key]['contratos']
            historial[key]['cpc'].append(pred_val / n_contr if n_contr > 0 else 0)

    # ── RECALIBRACIÓN ANUAL ────────────────────────────────────────
    for _, combo in combos.iterrows():
        barrio, uso = combo['Barrio'], combo['Uso']
        key         = (barrio, uso)
        pred_anual  = sum(year_preds[key])
        t           = tendencias.get(key)

        if t and pred_anual > 0:
            delta    = year - 2024
            objetivo = t['base_2024'] * (1 + t['tasa_anual']) ** delta
            ratio    = objetivo / pred_anual

            if ratio < 0.6 or ratio > 1.6:
                factor = ratio
            elif ratio < 0.85 or ratio > 1.15:
                factor = 1 + (ratio - 1) * 0.75
            else:
                factor = 1.0

            calibrated = [v * factor for v in year_preds[key]]
            year_preds[key]                     = calibrated
            historial[key]['consumos'][-12:]    = calibrated
            n_contr = historial[key]['contratos']
            if n_contr > 0:
                historial[key]['cpc'][-12:] = [v / n_contr for v in calibrated]

    for (barrio, uso), preds_12 in year_preds.items():
        for month_idx, pred_val in enumerate(preds_12):
            month = month_idx + 1
            fecha = pd.Timestamp(year, month, 1) + pd.offsets.MonthEnd(0)
            all_predictions.append({
                'Barrio': barrio, 'Uso': uso,
                'Fecha': fecha, 'Anio': year, 'Mes': month,
                'Prediccion': round(max(pred_val, 0), 1),
            })

    total_year = sum(sum(v) for v in year_preds.values())
    survey_tag = f" [enc: n={N_ENCUESTADOS}, w={PESO_ENCUESTA:.1%}]" if N_ENCUESTADOS > 0 else ""
    print(f"  {year}: total ciudad = {total_year:,.0f} m3{survey_tag}")

# ── 8. Guardar ────────────────────────────────────────────────────
df_futuro = pd.DataFrame(all_predictions)
df_agg = df_futuro.groupby(['Barrio', 'Fecha', 'Anio', 'Mes']).agg(
    Prediccion=('Prediccion', 'sum')
).reset_index()

print(f"\nPredicciones: {df_futuro.shape[0]} filas")

print(f"\nVerificacion MONNEGRE (total anual):")
hist_mon = df[df['Barrio'] == 'MONNEGRE'].groupby(df['Fecha'].dt.year)['Consumo_m3'].sum()
for yr, val in hist_mon.items():
    print(f"  {yr} (real):  {val:>10,.0f} m3")
mon_fut = df_agg[df_agg['Barrio'] == 'MONNEGRE']
for yr in range(2025, 2031):
    tot = mon_fut[mon_fut['Anio'] == yr]['Prediccion'].sum()
    print(f"  {yr} (pred):  {tot:>10,.0f} m3")

print(f"\nVerificacion: variacion julio (MONNEGRE)")
for yr in range(2025, 2031):
    jul = mon_fut[(mon_fut['Anio'] == yr) & (mon_fut['Mes'] == 7)]['Prediccion'].sum()
    print(f"  Julio {yr}: {jul:,.0f} m3")

OUTPUT_DATA = os.path.join(os.path.abspath(os.path.join(os.getcwd(), '..')), 'output_final', 'datos')
os.makedirs(OUTPUT_DATA, exist_ok=True)
df_futuro.to_csv(os.path.join(OUTPUT_DATA, 'predicciones_2025_2030.csv'), index=False, sep=';')
df_agg.to_csv(os.path.join(OUTPUT_DATA, 'predicciones_2025_2030_agregado.csv'), index=False, sep=';')
# Copia local para build_map.py
df_agg.to_csv(os.path.join(os.path.abspath(os.path.join(os.getcwd(), '..')), 'mapa', 'predicciones_2025_2030_agregado.csv'), index=False, sep=';')
print("\nCSVs guardados en output_final/datos/")
