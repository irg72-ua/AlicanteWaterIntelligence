# MareNostrum — Alicante Water Intelligence (AWI)

**Hackathon de Datos AMAEM 2026** | Equipo MareNostrum

Sistema integral de prediccion de consumo de agua por barrios en Alicante: modelo predictivo con 134 features de 24 fuentes + juego gamificado que genera datos nuevos.

---

## Como ejecutar

### Opcion 1: Docker (recomendado)

**Windows:**
```
Doble clic en setup_y_ejecutar.bat
```

**Linux / macOS:**
```bash
chmod +x setup_y_ejecutar.sh
./setup_y_ejecutar.sh
```

**Manual (cualquier SO):**
```bash
docker compose -f docker/docker-compose.yml build --no-cache
docker compose -f docker/docker-compose.yml up
```

Requisito: tener **Docker Desktop** instalado y corriendo.  
Tiempo de ejecucion: **~4-8 minutos**.

## Resultados del modelo

| Metrica | Valor |
|---------|-------|
| **wMAPE barrio** | **5.57%** |
| **wMAPE ciudad** | **1.79%** |
| **R2** | **0.9943** |
| **Features** | **134** (119 externas + 15 encuesta AWI) |
| **Externas** | **51.9%** (incluye 11.8% encuesta) |
| **Fuentes** | **24 de 10 organismos** |

Triple Ensemble XGBoost: 58% modelo r6 (lag1+rolling6+lag12) + 15% modelo full + 27% modelo externo. Las variables de la encuesta AWI se integran como features reales del modelo, agrupadas por barrio.

---

## Juego AWI

**URL publica:** [https://fte4-ua.github.io/MareNostrum/juego/]

Juego web gamificado de 5 minutos con 15 escenarios narrativos que recoge datos de habitos de consumo de forma implicita. Los datos alimentan directamente el modelo predictivo.

---

## Estructura del proyecto

```
MareNostrum/
├── Fase1_EDA/                          # Fase 1: Exploracion y limpieza de datos
│   └── 01_EDA_limpieza.ipynb
├── Fase2_Datos_Externos/               # Fase 2: Integracion meteo + calendario
│   └── 02_datos_externos.ipynb
├── Fase3_Modelo_Predictivo/            # Fase 3: Modelo XGBoost + ensemble
│   ├── 03_modelo_predictivo.ipynb
│   ├── awi_survey_features.py          # Modulo de integracion encuesta AWI
│   └── generar_predicciones_futuro.py  # Predicciones 2025-2030
├── Fase4_Motor_Ahorro/                 # Fase 4: Deteccion anomalias + ahorro
│   └── 04_motor_ahorro.ipynb
├── Fase5_Dashboard/                    # Fase 5: Dashboard ejecutivo
│   └── 05_dashboard_resumen.ipynb
├── juego/                              # Juego AWI (web gamificado)
│   ├── juego_awi.html                  # Juego completo (HTML)
│   ├── build_game.py                   # Constructor del juego
│   └── servidor.py                     # Servidor local (opcional)
├── mapa/                               # Mapa interactivo
│   ├── barrios_alicante.geojson        # GeoJSON de 62 barrios
│   └── build_map.py                    # Generador del mapa
├── datos descargados/                  # Datos de 24 fuentes
├── docker/                             # Docker para reproducibilidad
├── scripts/                            # Pipeline de ejecucion
├── documentacion_AWI.html              # Documentacion (imprimir como PDF)
├── info_nuevo_modelo.md                # Documentacion tecnica del modelo
└── setup_y_ejecutar.bat                # Lanzador Windows
```

---

## Que hace cada notebook

### Fase 1: EDA y limpieza (`01_EDA_limpieza.ipynb`)
- Lee el dataset original AMAEM (5.796 filas, 54 barrios, 2022-2024)
- Limpia valores vacios y parsea numeros
- Analisis exploratorio: estacionalidad, top barrios, consumo por tipo de uso
- Clasifica barrios en turisticos vs residenciales
- **Salida:** `datos_limpios.csv`, `clasificacion_barrios.csv`, 10 graficos

### Fase 2: Datos externos (`02_datos_externos.ipynb`)
- Descarga meteorologia de Open-Meteo (temperatura, precipitacion, ETo)
- Genera calendario con festivos nacionales y locales de Alicante
- Analiza correlacion consumo vs meteo (temp media: +0.71, muy fuerte)
- **Salida:** `datos_enriquecidos.csv`, 4 graficos

### Fase 3: Modelo predictivo (`03_modelo_predictivo.ipynb`)
- Integra 24 fuentes de 10 organismos (AMAEM, INE, Open-Meteo, SEPE, REE, AENA, OMIE, CHJ, datos publicos, encuesta AWI)
- 134 features incluyendo variables "magicas" (deficit hidrico suelo, punto de rocio, oleaje, embalses)
- Triple Ensemble XGBoost (blend 58/15/27) con encuesta AWI como features reales
- **Salida:** `predicciones_2024.csv`, `importancia_features.csv`, `modelo_xgboost_demanda.json`, 5 graficos

### Fase 4: Motor de ahorro (`04_motor_ahorro.ipynb`)
- Deteccion de anomalias: 3 metodos con consenso (Z-score + variacion interanual + Isolation Forest)
- 116 anomalias confirmadas → 103.488 m3 recuperables (258.719 EUR)
- Priorizacion por ROI: 24.1x (72.645 EUR ahorro / 3.015 EUR coste)
- Sensor Social: 110 alertas de consumo cero prolongado en 39 barrios
- **Salida:** `anomalias_avanzadas.csv`, `priorizacion_roi.csv`, `alertas_sociales.csv`, 6 graficos

### Fase 5: Dashboard (`05_dashboard_resumen.ipynb`)
- Dashboard ejecutivo con KPIs principales
- Resumen de todas las fases con metricas consolidadas
- **Salida:** 4 graficos de dashboard

### Post-notebooks (automatico en Docker)
- `generar_predicciones_futuro.py` → Predicciones 2025-2030 por barrio
- `build_map.py` → Mapa interactivo HTML con Leaflet

---

## Salidas generadas (`output_final/`)

### Graficos (`output_final/graficos/`)

| # | Archivo | Que muestra |
|---|---------|-------------|
| 01 | consumo_mensual_total | Evolucion del consumo total de Alicante 2022-2024 |
| 02 | estacionalidad | Patron estacional: picos en verano, valles en invierno |
| 03 | consumo_por_uso | Consumo desglosado: domestico vs comercial vs no domestico |
| 04 | proporcion_uso | Proporcion de cada tipo de uso sobre el total |
| 05 | top15_barrios_consumo | Los 15 barrios que mas agua consumen |
| 06 | consumo_por_contrato | Consumo medio por contrato (intensidad de uso) |
| 07 | heatmap_estacionalidad | Mapa de calor: consumo por barrio y mes |
| 08 | variacion_interanual | Cambio de consumo 2022→2023→2024 |
| 09 | ratio_turistico | Ratio verano/invierno por barrio (detecta turisticos) |
| 10 | turistico_vs_residencial | Comparativa patrones turisticos vs residenciales |
| 11 | meteo_alicante | Temperatura, precipitacion y variables meteo 2022-2024 |
| 12 | correlacion_variables | Matriz de correlacion consumo vs todas las variables |
| 13 | scatter_consumo_meteo | Scatter plots consumo vs temperatura, lluvia, etc. |
| 14 | consumo_vs_temperatura | Relacion directa temperatura-consumo |
| 15 | importancia_features | Top features del modelo con % de importancia |
| 16 | real_vs_predicho_mensual | Prediccion vs realidad mes a mes (precision del modelo) |
| 17 | prediccion_por_barrio | Prediccion vs real para los 10 barrios con mas consumo |
| 18 | ranking_riesgo_verano | Barrios con mayor riesgo de pico en verano |
| 19 | drivers_verano | Que variables explican los picos de verano (SHAP) |
| 20 | mapa_anomalias | Distribucion geografica de anomalias de consumo |
| 21 | m3_recuperables_barrios | Top barrios con mayor potencial de ahorro (m3) |
| 22 | cierre_loop | Comparacion prediccion vs real: verifica precision |
| 23 | simulacion_impacto | Impacto estimado de las intervenciones propuestas |
| 24 | sensor_social | Alertas de vulnerabilidad (consumo cero prolongado) |
| 25 | agua_regenerada_ciclo | Ciclo del agua regenerada en Alicante |
| 26 | dashboard_kpis | Dashboard ejecutivo con KPIs principales |
| 27 | dashboard_contexto | Contexto del consumo y estacionalidad |
| 28 | dashboard_forecast | Precision del modelo y predicciones |
| 29 | dashboard_ahorro | Motor de ahorro: potencial y ROI |

### Datos (`output_final/datos/`)

| Archivo | Que contiene |
|---------|-------------|
| `predicciones_2024.csv` | Prediccion vs real para cada barrio-mes de 2024 (test set) |
| `predicciones_2025_2030.csv` | Predicciones futuras por barrio, uso y mes |
| `predicciones_2025_2030_agregado.csv` | Predicciones futuras agregadas por barrio y mes |
| `importancia_features.csv` | Ranking de las 134 features con su % de importancia |
| `ranking_riesgo_barrios.csv` | Clasificacion de barrios por nivel de riesgo de pico |
| `umbrales_historicos.csv` | Umbrales de consumo por barrio para deteccion de anomalias |
| `anomalias_avanzadas.csv` | Las 116 anomalias confirmadas (consenso >= 2 metodos) |
| `priorizacion_roi.csv` | Intervenciones priorizadas por retorno de inversion |
| `alertas_sociales.csv` | 110 alertas de consumo cero (posible vulnerabilidad) |
| `ahorro_por_barrio.csv` | Potencial de ahorro por barrio en m3 |
| `cierre_loop_barrios.csv` | Error de prediccion por barrio (validacion) |
| `comparacion_modelos.csv` | Comparativa de todos los modelos entrenados |

### Modelo (`output_final/modelo/`)

| Archivo | Que es |
|---------|--------|
| `modelo_xgboost_demanda.json` | Modelo XGBoost entrenado (se usa para predicciones futuras) |

### Mapa (`output_final/mapa/`)

| Archivo | Que es |
|---------|--------|
| `mapa_AWI.html` | Mapa interactivo de Alicante con Leaflet. Muestra prediccion vs real (2024) y proyecciones (2025-2030) por barrio. Semaforo verde/amarillo/rojo. Abrir en navegador. |

---

## Paquetes y versiones

| Paquete | Version |
|---------|---------|
| Python | 3.11 |
| pandas | >= 2.0 |
| numpy | >= 1.24 |
| xgboost | >= 1.7 |
| scikit-learn | >= 1.2 |
| matplotlib | >= 3.7 |
| seaborn | >= 0.12 |
| openpyxl | >= 3.1 |
| lightgbm | >= 4.0 |
| shap | >= 0.46 |

Todas las herramientas son **gratuitas y open-source**. No se usan APIs de pago.

---

## Documentacion adicional

- `documentacion_AWI.html` — Documento completo del proyecto
- `info_modelo_prediccion.md` — Documentacion tecnica detallada del modelo: arquitectura, features, fuentes, encuesta AWI
