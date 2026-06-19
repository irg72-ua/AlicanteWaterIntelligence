# Fuentes de Datos Externos del Modelo Predictivo AWI

## Arquitectura del modelo

El modelo final es un **Triple Ensemble** que combina tres modelos XGBoost independientes, cada uno con una perspectiva diferente de los datos.

### Los tres modelos base

| Modelo | Qué features usa | Nº features | max_depth | wMAPE individual |
|--------|-------------------|:-----------:|:---------:|:----------------:|
| **Modelo A** (r6) | Externas + encuesta + `lag1`, `rolling6`, `lag12` | 127 | 8 | 5.65% |
| **Modelo B** (full) | Externas + encuesta + todos los lags | 134 | 8 | 5.61% |
| **Modelo C** (ext) | Solo externas + encuesta, sin lags | 124 | 8 | 8.63% |

- **Modelo A (r6)** usa 3 lags seleccionados (lag1, rolling6, lag12) + todas las variables externas + 15 features de la encuesta AWI. Es el más equilibrado entre precisión y diversidad.
- **Modelo B (full)** usa todos los lags disponibles + externas + encuesta. Captura la máxima información temporal pero es ligeramente más ruidoso.
- **Modelo C (ext)** no tiene acceso a ningún dato de consumo histórico. Predice usando solo variables externas y la encuesta. Es el menos preciso pero imprescindible para mantener ≥50% de importancia externa.

### Cómo se combinan (blend)

La predicción final es una **media ponderada** de los tres modelos:

```
Predicción = 58% × Modelo A (r6) + 15% × Modelo B (full) + 27% × Modelo C (ext)
```

Estos pesos se optimizaron probando más de 1.700 combinaciones, buscando:
1. **Maximizar precisión** — Modelo A (58%) domina por ser el más preciso con lags selectivos.
2. **Mantener ≥50% de importancia externa** — Modelo C (27%) aporta la perspectiva puramente externa.
3. **Diversidad** — Modelo B (15%) con todos los lags captura patrones complementarios.

### Métricas del modelo final

| Métrica | Valor |
|---------|-------|
| **wMAPE barrio** | **5.57%** |
| **wMAPE ciudad** | **1.79%** |
| **R²** | **0.9943** |
| **Features totales** | **134** (119 originales + 15 encuesta) |
| **Importancia lags** | **48.1%** |
| **Importancia encuesta AWI** | **11.8%** |
| **Importancia externas totales** | **51.9%** (incluye encuesta) |
| **Fuentes** | **24 de 10 organismos** (23 externas + encuesta AWI) |

### Integración de la encuesta AWI como features del modelo

Las respuestas del juego AWI se integran **directamente como features del modelo XGBoost**, agrupadas por barrio. No es un ajuste post-predicción: el modelo aprende de ellas igual que de cualquier otra variable externa.

**15 features de encuesta integradas:**

| # | Feature | Imp. | Descripción |
|---|---------|:----:|-------------|
| 7 | `Enc_n_respuestas` | 3.53% | Nº respuestas del barrio en la encuesta |
| 9 | `Enc_piscina_num` | 2.45% | Media de piscina (0=no, 1=comunitaria, 2=privada) |
| 10 | `Enc_fuga_num` | 1.77% | Reacción a fugas del barrio (1=rápida, 3=ignorar) |
| 14 | `Enc_ducha_num` | 0.87% | Duración media ducha (1=corta, 3=larga) |
| 19 | `Enc_duchas_dia_num` | 0.57% | Media duchas/día del barrio |
| 25 | `Enc_ac_num` | 0.43% | Uso medio AC (0=ninguno, 3=máximo) |
| 26 | `Enc_riego_num` | 0.42% | Intensidad riego (0=nulo, 3=alto) |
| 30 | `Enc_jardin_num` | 0.35% | Proporción hogares con jardín |
| 31 | `Enc_n_hab_num` | 0.30% | Nº medio habitantes por hogar |
| 34 | `Enc_litros_dia_num` | 0.26% | Litros/día medio declarado |
| 37 | `Enc_duchas_dia_num` | 0.24% | Duchas/día medias del barrio |
| 40 | `Enc_exterior` | 0.22% | Índice consumo exterior (jardín+piscina) |
| 61 | `Enc_presion_hidrica` | 0.09% | Presión hídrica (ducha×duchas×personas) |
| 77 | `Enc_lav_num` | 0.06% | Frecuencia lavadora (1=baja, 3=alta) |
| 83 | `Enc_ahorro_proxy` | 0.05% | Eco Score / 100 |
| | **Total encuesta** | **11.8%** | |

---

## 1. AMAEM — Aguas Municipalizadas de Alicante (7 fuentes)

Portal de datos abiertos: `datosabiertos-back.aguasdealicante.es`

| # | Fuente | Archivo | Features | Importancia en modelo |
|---|--------|---------|----------|----------------------|
| 1 | Agua suministrada mensual | `agua-suministrada-mensual.csv` | `Agua_suministrada_lag1` | 0.16% |
| 2 | EDAR Rincón de León (reutilización) | `edar-rincon-de-leon-mensual.csv` | `Pct_reutilizada` | 0.50% |
| 3 | Contadores de telelectura | `contadores-telelectura.csv` | `Total_contadores` (11.01%), `Pct_telelectura` (0.58%) | **11.59%** |
| 4 | Altas mensuales (nuevos contratos) | `altas-por-poblacion.csv` | `Altas_nuevas` (0.38%), `Altas_total` (0.06%), `Altas_domestico` (0.04%), `Tasa_altas_nuevas` (0.03%) | 0.51% |
| 5 | Agua regenerada por barrio | `consumo-agua-regenerada-2024.csv` | `Agua_regenerada_total` | 0.39% |
| 6 | Agua registrada trimestral | `agua-registrada-trimestral.csv` | `Agua_registrada_m3` (0.74%), `Rendimiento_red` (0.16%) | 0.90% |
| 7 | Cambios de contador | `cambios-de-contador.csv` | `Cambios_contador_mes` (0.06%), `Cambios_por_fraude` (0.07%), `Ratio_cambios_contratos` (0.06%) | 0.19% |

**Total AMAEM: 14.24%** (sin contar `N_Contratos` 3.74% que viene del dataset original)

---

## 2. INE — Instituto Nacional de Estadística (5 fuentes)

Portal: `ine.es`

| # | Fuente | Archivo | Features | Importancia en modelo |
|---|--------|---------|----------|----------------------|
| 8 | Padrón Municipal (1996-2025) | `poblacion-alicante-ine.csv` | `Poblacion_Alicante` (0%), `Habitantes_por_contrato` (0%), `Tasa_crecimiento_pob` (0%), `Poblacion_x_temp` (0.34%) | 0.34% |
| 9 | Censo de Viviendas — intensidad de uso | `viviendas-intensidad-uso.csv` | `Contratos_por_vivienda` (**4.24%**), `Viviendas_totales` (0%), `Pct_viviendas_vacias` (0%), `Pct_viviendas_esporadicas` (0%) | **4.24%** |
| 10 | Encuesta Ocupación Apartamentos Turísticos | `ine-apt-turisticos-alicante-mensual.csv` | `Apt_viajeros` (0.75%), `Apt_pernoctaciones` (0.20%), `Apt_estancia_media` (0.10%) | 1.05% |
| 11 | Compraventa de viviendas (provincial) | `ine-compraventa-alicante-mensual.csv` | `Compraventa_viviendas` (0.08%), `Compraventa_per_capita` (0.06%) | 0.14% |
| 12 | IPC agua (Índice de Precios) | `ine-ipc-agua-2022-2024.csv` | `IPC_agua` (0.12%), `IPC_agua_var` (**1.16%**) | **1.28%** |

**Total INE: 7.05%**

---

## 3. Open-Meteo — API meteorológica abierta (4 fuentes)

API: `open-meteo.com`

| # | Fuente | Archivo | Features | Importancia en modelo |
|---|--------|---------|----------|----------------------|
| 13 | Evapotranspiración, humedad y radiación | `open-meteo-alicante-2022-2024.json` | `ETo_mensual` (0.51%), `ETo_media_diaria` (0.48%), `Radiacion_solar_mes` (0.25%), `Humedad_media_mes` (0.06%), `Dias_secos` (0.04%), `ETo_x_temp` (0.21%), `ETo_x_verano` (0.03%), `Deficit_humedad` (0.03%), `Radiacion_x_verano` (0.29%) | 1.90% |
| 14 | Temperatura y humedad del suelo | `soil-temp-moisture-alicante.csv` | `Soil_temp_media` (0.15%), `Soil_moisture_media` (0.08%), `Dias_suelo_seco` (0.05%), `Deficit_hidrico_suelo` (**0.34%**), `Soil_x_ETo` (0.03%) | 0.65% |
| 15 | Horas de sol y viento | `open-meteo-uv-sunshine.csv` | `Sunshine_h_mes` (0.31%), `Viento_max_mes` (0.05%), `Sunshine_x_verano` (0.03%), `UV_estimado` (0.18%), `UV_x_verano` (0%) | 0.57% |
| 16 | Punto de rocío + Sensación térmica | `open-meteo-dewpoint-uv-alicante.json` | `Dewpoint_media_mes` (**1.49%**), `Sensacion_termica_max` (0.11%), `Sensacion_x_ETo` (0.08%), `Dias_bochorno` (0.04%), `Bochorno_x_verano` (0%) | **1.72%** |
| 17 | Oleaje marino costa Alicante | `sst-alicante.json` | `Oleaje_max_mes` (0.10%), `Oleaje_medio_mes` (0.10%), `Dias_mar_calma` (0.10%), `Dias_playa` (0.08%), `Oleaje_x_turismo` (0.07%) | 0.45% |

**Total Open-Meteo: 5.29%**

---

## 4. SEPE — Servicio Público de Empleo Estatal (1 fuente)

| # | Fuente | Archivo | Features | Importancia en modelo |
|---|--------|---------|----------|----------------------|
| 18 | Paro registrado mensual | `paro-municipios-2022/2023/2024.csv` | `Paro_registrado` (0.38%), `Paro_var_interanual` (0.12%), `Tasa_paro_proxy` (0.16%) | 0.66% |

---

## 5. REE — Red Eléctrica de España (1 fuente)

| # | Fuente | Archivo | Features | Importancia en modelo |
|---|--------|---------|----------|----------------------|
| 19 | Demanda eléctrica mensual C. Valenciana | `ree-demanda-mensual-cv.csv` | `Demanda_MWh` (0.27%), `Demanda_MWh_per_capita` (0.18%), `Demanda_elec_x_verano` (**0.40%**), `Demanda_elec_x_temp` (0.13%) | 0.98% |

---

## 6. AENA — Aeropuertos Españoles (1 fuente)

| # | Fuente | Archivo | Features | Importancia en modelo |
|---|--------|---------|----------|----------------------|
| 20 | Pasajeros aeropuerto Alicante-Elche | `aena-pasajeros-alicante-mensual.csv` | `Pasajeros_aeropuerto` (0.09%), `Pasajeros_per_capita` (0.04%), `Pasajeros_x_temp` (0.15%) | 0.28% |

---

## 7. OMIE — Operador del Mercado Ibérico de Energía (1 fuente)

| # | Fuente | Archivo | Features | Importancia en modelo |
|---|--------|---------|----------|----------------------|
| 21 | Precio electricidad mercado diario | `omie-precio-electrico-mensual.csv` | `Precio_elec_medio` (0.07%), `Precio_elec_x_temp` (0.06%), `Precio_elec_x_verano` (0%) | 0.13% |

---

## 8. CHJ — Confederación Hidrográfica del Júcar (1 fuente)

| # | Fuente | Archivo | Features | Importancia en modelo |
|---|--------|---------|----------|----------------------|
| 22 | Nivel embalses Amadorio + Guadalest | `embalses-alicante-mensual.csv` | `Embalse_pct_medio` (0.12%), `Embalse_deficit` (0.07%), `Embalse_x_ETo` (**0.76%**) | **0.95%** |

---

## 9. Datos públicos — Ayuntamiento de Alicante (1 fuente)

| # | Fuente | Archivo | Features | Importancia en modelo |
|---|--------|---------|----------|----------------------|
| 23 | Fiestas y eventos locales | `fiestas-locales-alicante.csv` | `Dias_evento_local` (0.05%), `Impacto_evento_max` (0.13%), `N_eventos_mes` (0%), `Evento_x_temp` (0.14%), `Evento_x_verano` (0%), `Dias_hogueras` (0.20%) | 0.52% |

---

## Variables novedosas

| Variable | Fórmula | Fuente | Importancia | Por qué importa |
|----------|---------|--------|:-----------:|-----------------|
| **Dewpoint_media_mes** | Media mensual punto de rocío | Open-Meteo | **1.49%** | Bochorno → más duchas. Mejor predictor de incomodidad que la temperatura |
| **IPC_agua_var** | Variación interanual precio agua | INE | **1.16%** | Subida de precio → elasticidad demanda, cambio de hábitos |
| **Embalse_x_ETo** | (100 - nivel embalse) × ETo diaria | CHJ + Open-Meteo | **0.76%** | Estrés hídrico: embalses bajos + alta evaporación = máxima presión |
| **Demanda_elec_x_verano** | Demanda eléctrica × flag verano | REE | **0.40%** | AC en verano correlaciona con calor extremo y consumo agua |
| **Deficit_hidrico_suelo** | Temp suelo × (1 - humedad suelo) | Open-Meteo | **0.34%** | Suelo caliente y seco → riego intensivo jardines y parques |
| **Sunshine_h_mes** | Horas de sol mensuales | Open-Meteo | **0.31%** | Más sol → más actividad exterior, piscinas, evaporación |
| **Radiacion_x_verano** | Radiación solar × verano | Open-Meteo | **0.29%** | Radiación intensa en verano amplifica necesidad de riego |
| **Contratos_por_vivienda** | Contratos AMAEM / Viviendas censo | AMAEM + INE | **4.24%** | Densidad de uso real vs potencial: detecta zonas turísticas |
| **Dias_playa** | Días mar calma × (temp > 20°C) | Open-Meteo Marine | **0.08%** | Mar en calma + buen tiempo = playa = más duchas |
| **UV_estimado** | Radiación solar normalizada (0-10) | Open-Meteo | **0.18%** | Proxy UV: más radiación = más piscinas y riego |

---

## Resumen por organismo

| Organismo | Tipo | Nº fuentes | Features | Importancia total |
|-----------|------|:----------:|:--------:|:-----------------:|
| **AMAEM** | Empresa pública agua | 7 | 16 | **14.24%** |
| **INE** | Estadística nacional | 5 | 16 | **7.05%** |
| **Open-Meteo** | Meteorología | 4 | 22 | **5.29%** |
| **SEPE** | Empleo | 1 | 3 | 0.66% |
| **REE** | Energía | 1 | 4 | 0.98% |
| **AENA** | Aeropuertos | 1 | 3 | 0.28% |
| **OMIE** | Mercado eléctrico | 1 | 3 | 0.13% |
| **CHJ** | Confederación hidrográfica | 1 | 3 | **0.95%** |
| **Datos públicos** | Calendario local | 1 | 3 | 0.52% |
| **Encuesta AWI** | Juego gamificado | 1 | 15 | **11.8%** |
| **Total externas** | | **23** | **88** | **~52%** |

---

## Top 30 features del modelo (importancia ponderada)

| # | Feature | Importancia | Fuente |
|---|---------|:-----------:|--------|
| 1 | `Consumo_rolling6` | 33.15% | Lag (media móvil 6 meses) |
| 2 | `Total_contadores` | 11.66% | AMAEM |
| 3 | `Consumo_lag1` | 9.37% | Lag (mes anterior) |
| 4 | `Anio` | 6.03% | Tendencia temporal |
| 5 | `Uso_enc` | 4.58% | Tipo de uso (dataset original) |
| 6 | `Consumo_rolling3` | 4.55% | Lag (media móvil 3 meses) |
| 7 | `Contratos_por_vivienda` | 3.12% | AMAEM + INE Censo |
| 8 | `Enc_n_respuestas` | **2.56%** | **Encuesta AWI** |
| 9 | `Consumo_lag12` | 2.55% | Lag (mismo mes año anterior) |
| 10 | `Enc_piscina_num` | **1.88%** | **Encuesta AWI** |
| 11 | `N_Contratos` | 1.39% | Dataset original |
| 12 | `Dewpoint_media_mes` | 1.34% | Open-Meteo (punto de rocío) |
| 13 | `Enc_fuga_num` | **0.87%** | **Encuesta AWI** |
| 14 | `Enc_eco_score_num` | **0.82%** | **Encuesta AWI** |
| 15 | `Agua_registrada_m3` | 0.76% | AMAEM |
| 16 | `Enc_ducha_num` | **0.72%** | **Encuesta AWI** |
| 17 | `Enc_riego_num` | **0.71%** | **Encuesta AWI** |
| 18 | `Turismo_total` | 0.61% | INE hoteles + apartamentos |
| 19 | `Barrio_enc` | 0.59% | Identificador barrio |
| 20 | `Pernoctaciones_total` | 0.57% | INE hoteles |
| 21 | `Turistas_per_capita` | 0.52% | INE + Padrón |
| 22 | `Temp_media` | 0.48% | Meteorología base |
| 23 | `Pernoctaciones_total_apt` | 0.48% | INE EOAT |
| 24 | `Apt_viajeros` | 0.46% | INE EOAT |
| 25 | `Enc_ac_num` | **0.43%** | **Encuesta AWI** |
| 26 | `ETo_mensual` | 0.40% | Open-Meteo |
| 27 | `Dias_bochorno` | 0.40% | Open-Meteo |
| 28 | `Temp_max_media` | 0.38% | Meteorología base |
| 29 | `Deficit_hidrico_suelo` | 0.37% | Open-Meteo (suelo) |
| 30 | `Agua_regenerada_total` | 0.31% | AMAEM |
