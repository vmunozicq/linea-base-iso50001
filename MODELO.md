# MODELO.md — Línea base energética (ISO 50001 / ISO 50006)

> **Estado: supuestos S y M validados por Vicente (2026-11-25); redacción de hallazgos H pendiente.** Claude Code escribió el código y este borrador.
> Los supuestos, ecuaciones y criterios son de Vicente: cada ítem marcado **[REVISAR]** debe
> confirmarse, corregirse o justificarse antes de publicar el repositorio.

## 1. Objetivo

Construir la línea base energética (LBE) de una planta, calcular indicadores de desempeño
energético (EnPI), cuantificar ahorros normalizados y detectar cambios de desempeño con CUSUM,
siguiendo el enfoque de ISO 50001:2018 (§6.5 EnPI, §6.6 LBE) e ISO 50006 (LBE normalizada por
variables relevantes).

## 2. Datos

| Dato | Origen | Tipo |
|---|---|---|
| Temperatura media diaria, Santiago (−33,45; −70,66), 2021–2024 | Open-Meteo Historical Weather API (reanálisis ERA5) | **Real**, CC BY 4.0 |
| Grados día mensuales (GDC base 15 °C, GDR base 18 °C) | Calculados desde lo anterior | Derivado |
| Producción mensual (t) | `scripts/generar_datos_sinteticos.py`, semilla 50001 | **Sintético** |
| Consumo eléctrico mensual (kWh) | Ídem | **Sintético** |
| Eventos (mejora y fuga) | Sembrados en el generador | **Sintético** |

Supuestos de datos:

- **S-01** Planta ficticia con `E = 85 000 + 110·P + 420·GDR + 160·GDC + ε`, ε ~ N(0; 4 000 kWh).
  Son órdenes de magnitud plausibles para una planta de alimentos/química liviana con refrigeración,
  no datos de una planta real. ¿Los ajustamos a algo que conozcas (por ejemplo, kWh/t típico de un rubro)?
- **S-02** Eventos sembrados en el periodo de reporte: variadores de frecuencia en chillers
  desde 2023-07 (−5 % del consumo) y fuga de aire comprimido 2024-05 a 2024-07 (+14 000 kWh/mes).
- **S-03** Producción con estacionalidad (±90 t) y +8 % en 2024, para mostrar por qué el EnPI de
  cociente simple (kWh/t) engaña.
- **S-04** Bases de grados día (validado por Vicente 2026-11-25):
  - Calefacción, base 15 °C: es la base de los grados día de calefacción con que la Reglamentación
    Térmica del MINVU (OGUC art. 4.1.10) define las zonas térmicas de Chile, según el artículo
    "Thermal and climatic zoning for construction" (Advances in Science and Research 15, 63–2018, §2.1).
  - Refrigeración, base 18 °C: Chile no fija una base oficial para refrigeración. Se usa la convención
    de ASHRAE (65 °F ≈ 18,3 °C, ASHRAE Handbook—Fundamentals, cap. clima), redondeada a 18 °C.
  - ISO 50006 sugiere estimar el punto de equilibrio propio de cada instalación; aquí se usan
    convenciones porque la planta es ficticia. Trabajo futuro: modelo por tramos (*change-point*).
- **S-05** Open-Meteo es reanálisis en grilla, no una estación DMC. Para un caso real conviene la
  estación de Quinta Normal o Pudahuel (Dirección Meteorológica de Chile).
- **S-06** Los meses no se normalizan por número de días; la carga base se modela como
  kWh/mes constante. Alternativa: agregar `dias` como variable.

## 3. Modelo

### 3.1 Línea base (regresión lineal múltiple por MCO)

E_esperado = b0 + b1·P + b2·GDR + b3·GDC

- **M-01** Periodo base: 2021-01 a 2022-12 (24 meses). Periodo de reporte: 2023-01 a 2024-12.
- **M-02** Selección de variables: se ajustan todas las combinaciones de candidatas; es *admisible*
  si cada variable tiene p < 0,05 y coeficiente positivo (más producción o más grados día no pueden
  bajar el consumo). Se recomienda la admisible con mayor R² ajustado.
- **M-03** Intervalo de predicción 95 % para cada mes (incluye incertidumbre del ajuste y del ruido).

### 3.2 Criterios de aceptación

ISO 50006 exige que el modelo sea estadísticamente válido pero no fija umbrales numéricos. Se
tomaron de ASHRAE Guideline 14-2014 (datos mensuales) y práctica habitual:

| Id | Criterio | Umbral | Fuente |
|---|---|---|---|
| M-04 | R² | ≥ 0,75 | Práctica habitual (guías de LBE / IPMVP) |
| M-05 | CV(RMSE) | ≤ 15 % | ASHRAE G14, mensual |
| M-06 | NMBE | ±5 % | ASHRAE G14, mensual (en MCO con constante es ≈0 por construcción) |
| M-07 | p de cada variable | < 0,05 | Estadística clásica |
| M-08 | Durbin-Watson | 1,5–2,5 | Regla práctica de autocorrelación |

CV(RMSE) = √(Σe²/(n−p−1)) / Ē  NMBE = Σe / ((n−p−1)·Ē)

### 3.3 EnPI y ahorro

Marco de cada pieza: la **línea base y el EnPI** siguen ISO 50006; el **ahorro** se determina según
ISO 50047 / IPMVP opción C (instalación completa, ajuste rutinario por variables relevantes); los
**criterios estadísticos y la incertidumbre** vienen de ASHRAE Guideline 14. **[VERIFICAR]**: esta
correspondencia viene de conocimiento general; no se leyeron los textos de ISO 50047 ni de IPMVP.

- EnPI de cociente: kWh/t (solo informativo).
- EnPI normalizado: E_real / E_esperado (1 = igual a la línea base; < 1 = mejor desempeño).
- Ahorro mensual = E_esperado − E_real; ahorro acumulado del periodo de reporte.

### 3.4 Detección de desviaciones

- **CUSUM de diferencias**: Σ(E_real − E_esperado) en el periodo de reporte. Un cambio de
  pendiente indica el mes en que cambió el desempeño.
- **Mes fuera del IP 95 %**: desviación puntual.
- **CUSUM tabular de Page** (Montgomery, *Introduction to Statistical Quality Control*, cap. 9):
  C⁺ᵢ = máx(0; C⁺ᵢ₋₁ + eᵢ − μ − K), C⁻ᵢ = máx(0; C⁻ᵢ₋₁ − (eᵢ − μ) − K), con K = k·σ y H = h·σ.
  - **M-09** k = 0,5 y h = 4 (ARL₀ ≈ 168 meses, detecta un cambio de 1σ en ~8,4 meses).
  - **M-10** σ = desviación residual del ajuste base. Fuera de muestra el error real es algo
    mayor (incertidumbre de los coeficientes), así que la tasa de falsas alarmas puede ser mayor a la nominal.
  - **M-11** Tras cada alarma se *recentra*: la nueva referencia μ es el nivel estimado
    (μ ± K ± C/N) y se reinician los acumuladores. Sin esto, una mejora ya confirmada oculta una
    pérdida posterior (la fuga de 2024 no se detectaba).

### 3.5 Valorización en pesos

- **E-01** Precio por defecto: 99,52 CLP/kWh, el Precio Medio de Mercado del SEN publicado por la CNE
  el 6 de noviembre de 2026 (ventana mayo–agosto 2026). Es un precio de energía mayorista: no incluye
  potencia, transmisión ni distribución, así que los montos en CLP son un **mínimo conservador**.
  El usuario puede cambiarlo en la app.
- **E-02** Costo de una pérdida detectada: exceso de la diferencia (real − esperado) sobre su nivel medio
  de los 6 meses previos a la alarma C⁺, sumado desde la alarma hasta la siguiente alarma de mejora.
  En la demo da 30,2 MWh (≈ 3,0 millones CLP) frente a 42 MWh verdaderos: el ruido de junio de 2024
  (−10 MWh) oculta parte de la fuga. Es una estimación, no una medición.

### 3.6 Incertidumbre del ahorro

- **I-01 [VERIFICAR]** ASHRAE Guideline 14-2014, incertidumbre fraccional del ahorro para datos mensuales
  (Reddy y Claridge): ΔE = t · 1,26 · CV(RMSE) · √[(1 + 2/n) / m] · E_base,m, con n meses base,
  m meses de reporte, E_base,m el consumo esperado total del reporte y t de Student con n − p − 1 g.l.
  No pude leer el texto original de la guía: la forma de la raíz está confirmada por la derivación
  (varianza de la suma de m predicciones) y por fuentes secundarias. Verificarla contra ASHRAE G14
  antes de citarla en una entrevista. El factor 1,26 es la corrección empírica para datos mensuales.
- **I-02** Propagación exacta de la regresión (es el enfoque de incertidumbre de IPMVP): Var(ahorro) = (Σx)ᵀ·Cov(b)·(Σx) + m·σ². Supone errores
  independientes; con autocorrelación la incertidumbre real sería mayor.
- Criterio ASHRAE G14: la incertidumbre debe ser menor al 50 % del ahorro a 68 % de confianza.
  En la demo: 173,2 ± 29,0 MWh a 68 % (17 %), ± 49,0 MWh a 90 %. El ahorro verdadero (160,7 MWh) cae dentro.

### 3.7 Metas de ahorro

- **M-12** Meta = fracción del consumo esperado (por defecto 5 % desde 2023-07). Avance = ahorro acumulado /
  (meta × consumo esperado acumulado) desde el mes de inicio. Un mes "cumple" si EnPI ≤ 1 − meta.
  En la demo la meta llega a 89 %: **la fuga hizo que no se cumpliera** (la curva de ahorro se aplana
  entre mayo y julio de 2024 y no recupera la distancia).

### 3.8 Informe descargable

HTML autocontenido de una página (sin dependencias externas; gráfico en SVG), pensado para imprimir a PDF:
ahorro con incertidumbre, valorización, estado de la meta, pérdidas detectadas, ecuación y validación.

## 4. Validación (contra la "verdad" del generador)

Como los datos son sintéticos, sabemos qué debía encontrar el modelo. Todo esto está en `tests/`.

| Prueba | Resultado |
|---|---|
| Selección de variables | Recomienda P + GDR + GDC (las tres verdaderas). R² = 0,951; CV(RMSE) = 1,9 %; DW = 2,44 |
| Cobertura del IC95 de los coeficientes (300 réplicas Monte Carlo) | Entre 90 % y 99 % para los cuatro coeficientes |
| Error de la LBE vs consumo verdadero sin ruido | Máx. 3,1 % mensual; sesgo medio +0,55 % en reporte |
| Ahorro acumulado 2023–2024 | Estimado 173,2 MWh vs verdadero 160,7 MWh (+7,8 %) |
| Detección de la mejora (desde 2023-07) | Alarma C⁻ en 2023-09 (2 meses de retardo) |
| Detección de la fuga (2024-05 a 07) | Alarma C⁺ en 2024-05 (mismo mes) |
| Falsas alarmas de aumento antes de la fuga | Ninguna |

### Verificación cruzada con VERIFI (ORNL / DOE de EE. UU.)

El 2-dic-2026 se cargaron los mismos datos (`data/planta_sintetica.csv`) en
[VERIFI](https://verifi.ornl.gov) v0.16.4-beta, la herramienta gratuita de ORNL que reemplazó al EnPI Tool
del DOE. VERIFI solo ajusta modelos con 12 meses (un "año modelo"), así que se comparó año por año con
statsmodels:

| Año modelo | VERIFI | Esta app (statsmodels) |
|---|---|---|
| 2021 | 62 400 + 133·P + 437·GDR + 126·GDC; R² 0,943 | 62 430 + 133,0·P + 437,4·GDR + 125,5·GDC; R² 0,943 |
| 2022 | 68 600 + 131·P + 356·GDR + 135·GDC; R² 0,975 | 68 586 + 130,7·P + 355,7·GDR + 134,9·GDC; R² 0,975 |

Los coeficientes y el R² coinciden hasta el redondeo que muestra VERIFI. El ahorro no se compara uno a uno
porque los métodos son distintos: VERIFI (metodología Better Plants) informa la mejora contra un año base
(2021) usando un modelo de 12 meses, y da 3,49 % en 2024. Esta app sigue ISO 50047 / IPMVP opción C con
24 meses de base, y da 4,5 % en 2024. Con el modelo de 2022 y la misma fórmula de VERIFI
(base ajustada = consumo 2021 + modelo del año − modelo 2021), esta app obtiene 3,58 %. La diferencia de
0,1 pp no está explicada; puede venir de cómo VERIFI ajusta la base mes a mes. **[VERIFICAR]**

### Hallazgos para discutir

- **H-1** Con la semilla publicada, la constante estimada (61 500 kWh) y el kWh/t (135,9) quedan
  justo fuera de sus IC95 respecto de la verdad (85 000 y 110). La producción varía poco (≈±10 %),
  así que constante y pendiente se confunden entre sí. El modelo **predice bien** (error < 3,1 %)
  pero sus coeficientes **no deben leerse** como "carga base" ni "consumo específico" físicos.
  Es una lección útil para el video: buena predicción ≠ coeficientes interpretables.
- **H-2** El EnPI de cociente (kWh/t) baja 5,3 % en 2024 respecto del periodo base, pero parte de eso
  es dilución de la carga base: la producción de 2024 fue 11 % mayor que el promedio anual del periodo
  base (el generador sube 8 %; el resto es ruido aleatorio). El ahorro normalizado de 2024 es 4,5 %
  (3,2 % en todo 2023–2024).
- **H-3** Tras la primera alarma de mejora, la referencia recentrada (−7 500 kWh) subestima el nuevo
  nivel real (≈ −11 000), lo que genera una segunda alarma de mejora en 2024-02. Es un retardo
  conocido del recentrado; se podría usar la media de los meses posteriores a la alarma.
- **H-5** La fuga no aparece como mes anómalo: en mayo de 2024 el consumo real quedó *dentro* del
  intervalo de predicción, porque el ahorro de los variadores la compensaba. Solo el CUSUM recentrado
  la detecta. Valorizada a precio de energía mayorista, costó al menos ≈ 3,0 millones CLP.
- **H-4** Incertidumbre del ahorro: resuelto en §3.6. El ahorro estimado (173 MWh) se aleja 8 % del
  verdadero (161 MWh), dentro de la incertidumbre a 68 % (± 29 MWh).

## 5. Contexto en Chile: Ley 21.305

La Ley 21.305 sobre Eficiencia Energética (D.O. 13-02-2021), art. 2°, define como Consumidores con
Capacidad de Gestión de Energía (CCGE) a las empresas con consumo de energía para uso final sobre
50 Tcal anuales (≈ 58 GWh). Los CCGE deben implementar, dentro de 12 meses desde su publicación en el
listado anual, un Sistema de Gestión de Energía que cubra al menos el 80 % de su consumo e incluya
indicadores de desempeño energético y medición y verificación. También pueden cumplir certificando una
norma de gestión de energía del INN o su equivalente internacional (ISO 50001).

La planta ficticia consume ≈ 2,7 GWh/año de electricidad, **muy por debajo** del umbral: no sería CCGE.
El método es el mismo que usaría un CCGE; la escala no.

## 6. Lista de revisión para Vicente

- [x] S-01, S-02: magnitudes de la planta y de los eventos (se mantienen).
- [x] S-04: bases de grados día y su referencia.
- [x] S-06: no se normaliza por días; queda como limitación declarada.
- [x] M-04 a M-08: criterios ASHRAE G14 (se mantienen).
- [x] M-09 a M-11: k = 0,5, h = 4 y recentrado (se mantienen).
- [ ] H-1 a H-5: redacción de los hallazgos en tus palabras.
- [ ] E-01, E-02: precio de referencia y método de costo de la fuga.
- [ ] I-01: verificar la fórmula de incertidumbre contra el texto de ASHRAE G14.
- [ ] §3.3: confirmar la cita ISO 50047 / IPMVP opción C.
- [ ] M-12: meta por defecto (5 % desde 2023-07).
