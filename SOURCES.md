# Fuentes

## Datos
- **Open-Meteo Historical Weather API** (reanálisis ERA5 de Copernicus/ECMWF). Temperatura media diaria
  2021-01-01 a 2024-12-31, lat −33,45, lon −70,66, zona America/Santiago. Licencia CC BY 4.0.
  https://open-meteo.com/en/docs/historical-weather-api — descargado el 2026-11-25.
  Archivo derivado: `data/clima_santiago_mensual.csv` (grados día mensuales).
- **Datos sintéticos**: `data/planta_sintetica.csv`, generado por `scripts/generar_datos_sinteticos.py`
  (semilla 50001). No corresponden a ninguna planta real.

## Precio y regulación
- Comisión Nacional de Energía, "Precio Medio de Mercado Sistema Eléctrico Nacional", publicación del
  06-11-2026 (ventana mayo–agosto 2026): PMM SEN 99,524 $/kWh.
  https://www.cne.cl/wp-content/uploads/2026/11/Precio_Medio_de_Mercado-1.pdf — consultado el 2026-12-02.
- Ley 21.305 sobre Eficiencia Energética, art. 2°. https://www.bcn.cl/leychile/navegar?idNorma=1155887

## Normas y método (no se reproduce texto de normas)
- ISO 50001:2018, Sistemas de gestión de la energía. Requisitos con orientación para su uso.
- ISO 50006:2023, Medición del desempeño energético usando líneas base energéticas (LBE) e indicadores de desempeño energético (IDEn).
- ASHRAE Guideline 14-2014, Measurement of Energy, Demand, and Water Savings.
- EVO, International Performance Measurement and Verification Protocol (IPMVP), opción C.
- ISO 50015:2014 (medición y verificación del desempeño energético) e ISO 50047:2016 (determinación de
  ahorros de energía en organizaciones).
- "Thermal and climatic zoning for construction", Advances in Science and Research 15, 63 (2018).
  https://asr.copernicus.org/articles/15/63/2018/ (base 15 °C de la zonificación térmica MINVU).
- MINVU, Manual de Aplicación Reglamentación Térmica, OGUC art. 4.1.10.
- ASHRAE Handbook—Fundamentals (grados día base 65 °F ≈ 18,3 °C).
- Montgomery, D. C., *Introduction to Statistical Quality Control*, Wiley (capítulo de CUSUM).

## Verificación cruzada
- Oak Ridge National Laboratory, VERIFI v0.16.4-beta (sucesor del EnPI Tool del DOE de EE. UU.). https://verifi.ornl.gov. Consultado el 2-dic-2026.
