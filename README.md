# Línea base energética ISO 50001 con CUSUM

[![Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://linea-base-iso50001.streamlit.app) [![CI](https://github.com/vmunozicq/linea-base-iso50001/actions/workflows/ci.yml/badge.svg)](https://github.com/vmunozicq/linea-base-iso50001/actions/workflows/ci.yml)

**App en línea: https://linea-base-iso50001.streamlit.app** (si está dormida, pulsa el botón para despertarla; tarda unos 30 s).

App en Streamlit que construye la **línea base energética** de una planta por regresión (consumo vs
producción y grados día), calcula los **EnPI** según ISO 50001 / ISO 50006, cuantifica el **ahorro
normalizado** y detecta **cambios de desempeño** con CUSUM.

> **Proyecto personal de portafolio.** El clima es real (Santiago, Open-Meteo); la producción, el
> consumo y los eventos son **sintéticos** y no corresponden a ninguna planta real.
> Desarrollado con **[Claude Code](https://claude.com/claude-code)**: yo definí y validé el modelo
> (ver [MODELO.md](MODELO.md)); Claude Code escribió el código, los tests y la interfaz.

![Modelo de línea base](docs/app_modelo.png)

## Qué hace

1. **Selecciona variables relevantes**: prueba todas las combinaciones y acepta solo modelos con
   p < 0,05 y coeficientes físicamente coherentes (positivos).
2. **Valida la línea base**: R², CV(RMSE), NMBE (ASHRAE G14), p-valores y Durbin-Watson.
3. **EnPI**: normalizado (real/esperado) y de cociente simple (kWh/t), para mostrar por qué el segundo engaña.
4. **CUSUM** de diferencias y **CUSUM tabular de Page** con recentrado tras cada alarma.
5. **Desviaciones**: meses fuera del intervalo de predicción 95 % y alarmas del CUSUM.
6. **Incertidumbre del ahorro** (ASHRAE Guideline 14) y **metas de ahorro** con avance mensual, como las
   que exige un sistema de gestión de energía.
7. **Informe de una página** descargable (HTML que se imprime a PDF), listo para presentar a gerencia.
8. **Valoriza en pesos** el ahorro y las pérdidas detectadas (precio editable; por defecto, el Precio
   Medio de Mercado de la CNE, que es un mínimo conservador).
9. **Exporta a Excel** resultados, selección de modelo, validación y coeficientes.
10. Acepta un **CSV propio**: descarga la plantilla desde la barra lateral, reemplaza las filas con los
   datos de tu planta (mínimo 12 meses de periodo base) y súbela.

## Por qué importa en Chile

La [Ley 21.305](https://www.bcn.cl/leychile/navegar?idNorma=1155887) obliga a las empresas que consumen
más de 50 Tcal/año (≈ 58 GWh) a implementar un sistema de gestión de energía con indicadores de
desempeño y medición y verificación. Esta app hace ese núcleo: línea base, EnPI y seguimiento.
La planta de demostración es mucho más chica que ese umbral.

![CUSUM](docs/app_cusum.png)

## Validación

Como los datos son sintéticos, se sabe qué debía encontrar el modelo:

| Prueba | Resultado |
|---|---|
| Variables recomendadas | Producción + GDR + GDC (las tres verdaderas); R² 0,951; CV(RMSE) 1,9 % |
| Cobertura IC95 de coeficientes (300 réplicas Monte Carlo) | 90–99 % |
| Ahorro 2023–2024 | Estimado 173 MWh vs verdadero 161 MWh |
| Mejora sembrada (VDF en chillers, desde 2023-07) | Detectada en 2023-09 |
| Fuga de aire comprimido (2024-05 a 07) | Detectada en 2024-05, sin falsas alarmas previas, aunque ese mes quedó dentro del intervalo de predicción |
| Ahorro con incertidumbre (68 %, ASHRAE G14) | 173 ± 29 MWh; el verdadero (161 MWh) cae dentro |
| Meta de 5 % desde 2023-07 | 89 % de avance: la fuga impidió cumplirla |
| Costo estimado de la fuga | 30 MWh ≈ 3,0 millones CLP (verdadero: 42 MWh) |
| Verificación cruzada con [VERIFI](https://verifi.ornl.gov) (ORNL/DOE) | Mismos coeficientes y R² con modelos de 12 meses (detalle en MODELO.md §4) |

![Desviaciones y costo de la fuga](docs/app_desviaciones.png)

![Informe de una página](docs/informe_ejemplo.png)

**Método:** ahorro determinado según ISO 50047 / IPMVP opción C (instalación completa), con criterios
estadísticos e incertidumbre de ASHRAE Guideline 14; EnPI y línea base según ISO 50006.

Detalle, supuestos y limitaciones en [MODELO.md](MODELO.md).

## Uso

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
pytest -q          # 19 tests
python scripts/generar_datos_sinteticos.py   # regenera los datos de demostración
```

## Estructura

```
app.py                         Interfaz Streamlit
src/lb50001/modelo.py          Regresión, validación, EnPI, CUSUM
scripts/generar_datos_sinteticos.py
data/clima_santiago_mensual.csv   Grados día reales (Open-Meteo)
data/planta_sintetica.csv         Datos sintéticos de demostración
tests/                         pytest
MODELO.md  SOURCES.md
```

## Licencia

Código MIT. Datos climáticos: Open-Meteo, CC BY 4.0 (ver [SOURCES.md](SOURCES.md)).
