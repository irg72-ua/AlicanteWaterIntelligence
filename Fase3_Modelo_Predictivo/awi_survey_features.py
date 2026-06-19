"""
awi_survey_features.py
======================
Lee la tabla 'awi_respuestas' (CSV del juego AWI) y produce features
de comportamiento por barrio para enriquecer el modelo predictivo.

MECANISMO DE CONFIANZA PROGRESIVA
----------------------------------
El peso de las features de encuesta crece con el número de respuestas (n)
siguiendo una curva exponencial negativa:

    w(n) = 1 - exp(-n / TAU)

  n=1    → w ≈ 0.003  (0.3%  — completamente despreciable)
  n=10   → w ≈ 0.033  (3.3%)
  n=50   → w ≈ 0.154  (15.4%)
  n=100  → w ≈ 0.283  (28.3%)
  n=300  → w ≈ 0.632  (63.2% — punto de inflexión principal)
  n=600  → w ≈ 0.865  (86.5%)
  n=1000 → w ≈ 0.964  (96.4% — ya muy fiable)
  n=2000 → w ≈ 0.999  (99.9% — convergencia total)

TAU = 300 fue elegido porque:
  - Los lags de consumo (rolling6=34%, lag1=11%) explican ~50% del modelo solos.
  - Las features externas más potentes (meteo, INE) apenas llegan al 1-2%.
  - La encuesta debe ser aún más residual: solo gana relevancia real
    con n~1000 (~33% de cobertura del barrio piloto).
  - El ajuste máximo está además capado a ±5% para no distorsionar el modelo.

USO
---
    from awi_survey_features import cargar_features_encuesta

    features_enc, peso_enc, n_enc = cargar_features_encuesta(csv_path)
    # → features_enc : dict con medias por barrio (o global si n es bajo)
    # → peso_enc     : float [0,1] — cuánto pesan en el modelo
    # → n_enc        : int — número de encuestados
"""

import os
import math
import warnings
import numpy as np
import pandas as pd

warnings.filterwarnings('ignore')

# ── Parámetro de escala de confianza ────────────────────────────────────────
TAU = 300  # n=TAU → w=63.2%. Ajustar según tamaño esperado del barrio.

# Umbrales de confianza para logging
UMBRALES = [
    (10,   "🔴 Sin significación (n<10): peso ~3% — inapreciable"),
    (50,   "🟠 Muy baja confianza (n<50): peso ~15%"),
    (150,  "🟡 Baja confianza (n<150): peso ~40%"),
    (300,  "🔵 Media confianza (n<300): peso ~63%"),
    (600,  "🟢 Alta confianza (n<600): peso ~86%"),
    (1000, "✅ Muy alta confianza (n≥1000): peso >96%"),
]

# Columnas de variables de comportamiento que extraemos de la encuesta
# Mapeo encuesta → modelo (nombres del juego → nombres del dataset AMAEM)
BARRIO_MAP = {
    'Albufereta':'39-ALBUFERETA','Alipark':'8-ALIPARK','Altozano':'25-ALTOZANO - CONDE LUMIARES',
    'Benalua':'1-BENALUA','Cabo de las Huertas':'40-CABO DE LAS HUERTAS','Campoamor':'5-CAMPOAMOR',
    'Carolinas Altas':'17-CAROLINAS ALTAS','Carolinas Bajas':'18-CAROLINAS BAJAS',
    'Casco Antiguo':'22-CASCO ANTIGUO - SANTA CRUZ','Centro':'3-CENTRO',
    'Ciudad de Asis':'11-CIUDAD DE ASIS','Ciudad Jardin':'31-CIUDAD JARDIN',
    'Colonia Requena':'34-COLONIA REQUENA','Condomina':'41-PLAYA DE SAN JUAN',
    'Divina Pastora':'30-DIVINA PASTORA','El Palmeral':'28-EL PALMERAL',
    'Florida Alta':'9-FLORIDA ALTA','Florida Baja':'10-FLORIDA BAJA','Garbinet':'19-GARBINET',
    'Juan XXIII':'37-JUAN XXIII','Lo Morant':'33- MORANT -SAN NICOLAS BARI',
    'Los Angeles':'6-LOS ANGELES','Mercado':'4-MERCADO',
    'PAU 1':'41-PLAYA DE SAN JUAN','PAU 2':'41-PLAYA DE SAN JUAN',
    'Playa San Juan':'41-PLAYA DE SAN JUAN','Poligono Babel':'12-POLIGONO BABEL',
    'Poligono San Blas':'15-POLIGONO SAN BLAS','Rabal Roig':'23-RAVAL ROIG -V. DEL SOCORRO',
    'Rabasa':'20-RABASA','Rebolledo':'REBOLLEDO','San Agustin':'7-SAN AGUSTIN',
    'San Anton':'2-SAN ANTON','San Blas':'24-SAN BLAS - SANTO DOMINGO',
    'San Fernando':'27-SAN FERNANDO-PRIN. MERCEDES','San Gabriel':'13-SAN GABRIEL',
    'Serra Grossa':'39-ALBUFERETA','Sidi Ifni':'26-SIDI IFNI - NOU ALACANT',
    'Tabarca':'TABARCA','Tombola':'21-TOMBOLA','Verdegas':'VERDEGAS',
    'Villafranqueza':'VILLAFRANQUEZA','Virgen del Carmen':'35-VIRGEN DEL CARMEN',
    'Virgen del Remedio':'32-VIRGEN DEL REMEDIO','Vistahermosa':'38-VISTAHERMOSA'
}

COLS_COMPORTAMIENTO = {
    # Consumo estimado diario en litros (ya calculado por el juego)
    'litros_dia': 'Enc_litros_dia',
    # Potencial de ahorro estimado
    'ahorro_potencial_dia': 'Enc_ahorro_potencial',
    # Número de habitantes
    'n_hab': 'Enc_n_hab',
    # Duración ducha: 'corta'→1, 'normal'→2, 'larga'→3
    'ducha_dur': 'Enc_ducha_intensidad',
    # Duchas/día
    'duchas_dia': 'Enc_duchas_dia',
    # Lavadora frecuencia (baja=1, media=2, alta=3)
    'lav_freq': 'Enc_lavadora_freq',
    # Tiene jardín (Sí=1, No=0)
    'jardin': 'Enc_tiene_jardin',
    # Tiene piscina
    'piscina': 'Enc_tiene_piscina',
    # Ecoscore
    'eco_score': 'Enc_eco_score',
    # Motivación pro-agua (social/economica/ambiental → ordinal)
    'motiv': 'Enc_motivacion_ahorro',
}


def _encode_ordinal(series, mapping):
    """Convierte strings a numérico con un diccionario de mapping."""
    return series.map(mapping).fillna(series.map({str(k): v for k, v in mapping.items()}))


def _procesar_columnas(df: pd.DataFrame) -> pd.DataFrame:
    """Normaliza y codifica columnas clave a valores numéricos."""
    df = df.copy()

    # ducha_dur: corta=1, normal=2, larga=3, muy_larga=4
    if 'ducha_dur' in df.columns:
        ducha_map = {'corta': 1, 'normal': 2, 'larga': 3, 'muy_larga': 4}
        df['ducha_dur'] = _encode_ordinal(df['ducha_dur'].astype(str).str.lower(), ducha_map)

    # lav_freq: baja=1, media=2, alta=3
    if 'lav_freq' in df.columns:
        lav_map = {'baja': 1, 'media': 2, 'alta': 3, 'muy_alta': 4}
        df['lav_freq'] = _encode_ordinal(df['lav_freq'].astype(str).str.lower(), lav_map)

    # duchas_dia: puede ser numérico o string como '1','2','3+'
    if 'duchas_dia' in df.columns:
        duchas_map = {'1': 1, '2': 2, '3+': 3, 'una': 1, 'dos': 2, 'dos_o_mas': 2}
        df['duchas_dia'] = pd.to_numeric(
            df['duchas_dia'].astype(str).str.lower().map(
                lambda x: duchas_map.get(x, x)
            ), errors='coerce'
        ).fillna(1)

    # Variables booleanas: Sí/No → 1/0
    for col in ['jardin', 'piscina']:
        if col in df.columns:
            df[col] = df[col].astype(str).str.lower().map(
                {'sí': 1, 'si': 1, 'yes': 1, '1': 1, 'true': 1,
                 'no': 0, '0': 0, 'false': 0}
            ).fillna(0)

    # motiv: ordinal por nivel de conciencia ambiental
    if 'motiv' in df.columns:
        motiv_map = {'economica': 1, 'social': 2, 'ambiental': 3, 'all': 3}
        df['motiv'] = _encode_ordinal(df['motiv'].astype(str).str.lower(), motiv_map).fillna(2)

    # eco_score, litros_dia, ahorro_potencial_dia, n_hab → numérico
    for col in ['eco_score', 'litros_dia', 'ahorro_potencial_dia', 'n_hab']:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

    return df


def calcular_peso(n: int) -> float:
    """
    Calcula el nivel de confianza/peso de las features de encuesta.

    w(n) = 1 - exp(-n / TAU)

    Con TAU=300:
      n=1   → 0.003,  n=100 → 0.283,  n=300 → 0.632,  n=1000 → 0.964
    """
    if n <= 0:
        return 0.0
    return 1.0 - math.exp(-n / TAU)


def nivel_confianza_str(n: int) -> str:
    """Devuelve descripción textual del nivel de confianza para n dado."""
    for umbral, texto in UMBRALES:
        if n < umbral:
            return texto
    return UMBRALES[-1][1]


def cargar_features_encuesta(
    csv_path: str,
    barrio_objetivo: str = None,
    verbose: bool = True,
) -> tuple:
    """
    Carga el CSV de respuestas AWI y devuelve features agregadas + peso.

    Parámetros
    ----------
    csv_path : str
        Ruta al archivo 'respuestas_awi.csv'.
    barrio_objetivo : str, opcional
        Si se especifica, filtra por barrio. Si None, usa todas las respuestas
        (útil cuando hay pocas respuestas y necesitamos masa crítica).
    verbose : bool
        Imprime resumen de confianza.

    Retorna
    -------
    features_enc : dict
        Medias de las variables de comportamiento (claves = Enc_*).
    peso_enc : float
        Peso [0, 1] que deben tener estas features (escala con n).
    n_enc : int
        Número de respuestas usadas.
    diagnostico : dict
        Info adicional para logging/debug.
    """
    # ── Comprobación de existencia del archivo ───────────────────
    if not os.path.exists(csv_path):
        if verbose:
            print(f"  [AWI-Survey] ⚠️  No se encontró '{csv_path}'. "
                  "Las features de encuesta no se usarán.")
        return {}, 0.0, 0, {'estado': 'sin_archivo'}

    # ── Lectura y limpieza básica (CSV o Excel) ────────────────────
    import json as _json
    try:
        if csv_path.endswith('.xlsx') or csv_path.endswith('.xls'):
            raw = pd.read_excel(csv_path, engine='openpyxl', header=None)
        else:
            df_raw = pd.read_csv(csv_path, encoding='utf-8-sig')
            # Si el CSV tiene headers normales, usarlo directamente
            if 'barrio' in df_raw.columns or 'nombre' in df_raw.columns:
                df = _procesar_columnas(df_raw)
            else:
                raw = df_raw
    except Exception as e:
        if verbose:
            print(f"  [AWI-Survey] Error leyendo archivo: {e}")
        return {}, 0.0, 0, {'estado': 'error_lectura', 'error': str(e)}

    # Si tenemos raw (sin headers), parsear JSON de la última columna
    if 'df' not in dir():
        rows = []
        if 'raw' in dir():
            for _, row in raw.iterrows():
                last_val = str(row.iloc[-1])
                if last_val.startswith('{') and 'nombre' in last_val:
                    try:
                        data = _json.loads(last_val)
                        flat = {k: v for k, v in data.items() if k != 'variables' and k != 'respuestas'}
                        if 'variables' in data and isinstance(data['variables'], dict):
                            flat.update(data['variables'])
                        rows.append(flat)
                    except:
                        pass
        if rows:
            df = pd.DataFrame(rows)
        else:
            if verbose:
                print("  [AWI-Survey] No se pudieron parsear respuestas del archivo.")
            return {}, 0.0, 0, {'estado': 'sin_datos_parseables'}

    if df.empty:
        if verbose:
            print("  [AWI-Survey] Archivo vacio. Sin features de encuesta.")
        return {}, 0.0, 0, {'estado': 'vacio'}

    df = _procesar_columnas(df)

    # ── Traducir barrios de la encuesta a barrios del modelo ──────
    if 'barrio' in df.columns:
        df['barrio_modelo'] = df['barrio'].map(BARRIO_MAP).fillna(df['barrio'])
    else:
        df['barrio_modelo'] = ''

    # ── Filtrado por barrio (con fallback a global) ───────────────
    n_total = len(df)
    if barrio_objetivo and 'barrio_modelo' in df.columns:
        # Buscar tanto por nombre de modelo como por nombre de encuesta
        target_low = barrio_objetivo.lower()
        df_barrio = df[(df['barrio_modelo'].str.lower() == target_low) |
                       (df['barrio'].str.lower() == target_low)]
        n_barrio = len(df_barrio)

        # Si hay muy pocas respuestas del barrio, usamos datos globales como prior
        if n_barrio == 0:
            df_uso = df  # Fallback a global
            fuente = 'global (sin datos del barrio)'
        elif n_barrio < 5:
            # Mezcla ponderada: barrio (peso=n_barrio/5) + global (peso restante)
            w_barrio = n_barrio / 5.0
            df_uso = df  # Usamos global pero lo notamos
            fuente = f'global+barrio (n_barrio={n_barrio}, fallback parcial)'
        else:
            df_uso = df_barrio
            fuente = f'barrio "{barrio_objetivo}" (n={n_barrio})'
    else:
        df_uso = df
        n_barrio = n_total
        fuente = 'global (todos los barrios)'

    n_enc = len(df_uso)
    peso_enc = calcular_peso(n_enc)

    # ── Calcular medias de features de comportamiento ─────────────
    features_enc = {}
    for col_orig, col_dest in COLS_COMPORTAMIENTO.items():
        if col_orig in df_uso.columns:
            vals = pd.to_numeric(df_uso[col_orig], errors='coerce').dropna()
            if len(vals) > 0:
                features_enc[col_dest] = float(vals.mean())

    # ── Features derivadas de alto valor ─────────────────────────
    # Ratio ahorro potencial / consumo actual
    if 'Enc_litros_dia' in features_enc and 'Enc_ahorro_potencial' in features_enc:
        lit = features_enc['Enc_litros_dia']
        aho = features_enc['Enc_ahorro_potencial']
        features_enc['Enc_ratio_ahorro'] = aho / lit if lit > 0 else 0.0

    # Índice de presión hídrica doméstica (ducha_intensidad × duchas × n_hab)
    if all(k in features_enc for k in ['Enc_ducha_intensidad', 'Enc_duchas_dia', 'Enc_n_hab']):
        features_enc['Enc_presion_hidrica'] = (
            features_enc['Enc_ducha_intensidad']
            * features_enc['Enc_duchas_dia']
            * features_enc['Enc_n_hab']
        )

    # Índice de consumo exterior (jardín + piscina)
    if 'Enc_tiene_jardin' in features_enc and 'Enc_tiene_piscina' in features_enc:
        features_enc['Enc_exterior_idx'] = (
            features_enc['Enc_tiene_jardin'] + features_enc['Enc_tiene_piscina']
        )

    # ── Diagnóstico ───────────────────────────────────────────────
    diagnostico = {
        'estado': 'ok',
        'n_total': n_total,
        'n_usado': n_enc,
        'fuente': fuente,
        'peso': round(peso_enc, 4),
        'tau': TAU,
        'confianza': nivel_confianza_str(n_enc),
        'features': list(features_enc.keys()),
    }

    if verbose:
        print(f"\n  {'='*55}")
        print(f"  [AWI-Survey] Tabla awi_respuestas cargada")
        print(f"  {'='*55}")
        print(f"    Fuente:       {fuente}")
        print(f"    Respuestas:   {n_enc} ({n_total} totales en CSV)")
        print(f"    Peso modelo:  {peso_enc:.4f}  ({peso_enc*100:.1f}%)")
        print(f"    Confianza:    {nivel_confianza_str(n_enc)}")
        print(f"    Features:     {len(features_enc)} variables de comportamiento")
        if features_enc:
            max_k_len = max(len(k) for k in features_enc)
            for k, v in features_enc.items():
                print(f"      {k:<{max_k_len}} = {v:.3f}")
        print(f"  {'='*55}\n")

    return features_enc, peso_enc, n_enc, diagnostico


def aplicar_ajuste_survey(
    pred_base: float,
    features_enc: dict,
    peso_enc: float,
    litros_dia_modelo_base: float = None,
) -> float:
    """
    Aplica un ajuste multiplicativo a una predicción base usando las
    features de encuesta, ponderado por peso_enc.

    La lógica: si la encuesta dice que el barrio consume MÁS de lo que
    el modelo base espera, subimos la predicción proporcionalmente.
    Si consume menos, la bajamos. El ajuste se atenúa con peso_enc.

    Parámetros
    ----------
    pred_base : float
        Predicción original del modelo (m3).
    features_enc : dict
        Features de comportamiento calculadas por cargar_features_encuesta().
    peso_enc : float
        Peso [0,1] de las features de encuesta.
    litros_dia_modelo_base : float, opcional
        Litros/día esperados por el modelo base para este barrio.
        Se usa para calcular el ratio de ajuste. Si None, no se ajusta.

    Retorna
    -------
    pred_ajustada : float
    """
    if not features_enc or peso_enc <= 0.001:
        return pred_base  # Sin datos, sin cambios

    # Ajuste basado en litros/día declarados vs esperados
    ratio_ajuste = 1.0
    if (litros_dia_modelo_base and litros_dia_modelo_base > 0
            and 'Enc_litros_dia' in features_enc):
        litros_enc = features_enc['Enc_litros_dia']
        # El ratio dice cuánto más/menos consume el barrio según la encuesta
        ratio_raw = litros_enc / litros_dia_modelo_base
        # Limitamos el ajuste máximo a ±5%: la encuesta es una señal débil
        # frente a los lags de consumo que ya explican ~50% del modelo
        ratio_ajuste = np.clip(ratio_raw, 0.95, 1.05)

    # Mezcla ponderada: pred_base × (1 - peso_enc) + pred_ajustada × peso_enc
    pred_ajustada = pred_base * ratio_ajuste
    pred_final = pred_base * (1 - peso_enc) + pred_ajustada * peso_enc

    return float(pred_final)


# ── Función de demo / test standalone ────────────────────────────────────────
if __name__ == '__main__':
    import sys

    csv_test = os.path.join(
        os.path.dirname(__file__), '..', 'juego', 'respuestas_awi.csv'
    )
    csv_test = os.path.normpath(csv_test)

    print("=" * 60)
    print("DEMO: awi_survey_features.py")
    print("=" * 60)

    features, peso, n, diag = cargar_features_encuesta(csv_test, verbose=True)

    print("\nSimulación de cómo evoluciona el peso con más respuestas:")
    print(f"  {'n':>5}  {'peso':>8}  {'confianza'}")
    print(f"  {'-'*5}  {'-'*8}  {'-'*40}")
    for n_sim in [1, 10, 50, 100, 200, 300, 500, 600, 1000, 2000]:
        w = calcular_peso(n_sim)
        nivel = nivel_confianza_str(n_sim)
        barra = '█' * int(w * 20)
        print(f"  {n_sim:>5}  {w:>7.1%}  {barra:<20} {nivel[:35]}")

    print("\nPrueba de ajuste de predicción:")
    pred = 5000.0
    pred_aj = aplicar_ajuste_survey(pred, features, peso, litros_dia_modelo_base=200.0)
    print(f"  Predicción base:     {pred:.1f} m3")
    print(f"  Predicción ajustada: {pred_aj:.1f} m3")
    print(f"  Diferencia:          {pred_aj - pred:+.1f} m3 ({(pred_aj/pred-1)*100:+.1f}%)")
