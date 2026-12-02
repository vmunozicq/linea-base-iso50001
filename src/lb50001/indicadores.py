"""Indicadores derivados del análisis: incertidumbre del ahorro, metas y costo de pérdidas."""
from __future__ import annotations

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

from .modelo import ResultadoLB


def incertidumbre_ahorro(res: ResultadoLB, df_reporte: pd.DataFrame, confianza: float = 0.90) -> dict:
    """Ahorro acumulado del periodo de reporte con su incertidumbre.

    Se entregan dos estimaciones (supuestos I-01 e I-02 en MODELO.md):

    - ``u_ashrae``: fórmula de ASHRAE Guideline 14-2014 (Reddy y Claridge) para datos mensuales,
      ΔE = t · 1,26 · CV(RMSE) · √[(1 + 2/n) / m] · E_base,m
    - ``u_regresion``: propagación exacta de la regresión, sin autocorrelación:
      Var(ahorro) = (Σx)ᵀ·Cov(b)·(Σx) + m·σ²

    ``E_base,m`` es el consumo esperado total del periodo de reporte, n los meses base y m los de reporte.
    """
    m = len(df_reporte)
    if m == 0:
        raise ValueError("El periodo de reporte está vacío.")
    n, p = res.n, len(res.variables)
    X = sm.add_constant(df_reporte[res.variables], has_constant="add")
    esperado = res.modelo.predict(X)
    e_base = float(esperado.sum())
    ahorro = float((esperado - df_reporte[res.y]).sum())
    t = float(stats.t.ppf(0.5 + confianza / 2, n - p - 1))

    u_ashrae = t * 1.26 * res.cv_rmse * np.sqrt((1 + 2 / n) / m) * e_base

    suma_x = X.sum(axis=0).to_numpy()
    cov_b = res.modelo.cov_params().to_numpy()
    var = float(suma_x @ cov_b @ suma_x) + m * res.sigma ** 2
    u_regresion = t * np.sqrt(var)

    return {
        "ahorro": ahorro, "esperado_total": e_base, "fraccion": ahorro / e_base,
        "u_ashrae": float(u_ashrae), "u_regresion": float(u_regresion),
        "confianza": confianza, "n": n, "m": m, "t": t,
        # ASHRAE G14 exige que la incertidumbre relativa sea < 50 % del ahorro (a 68 % de confianza)
        "relativa_ashrae": float(u_ashrae / ahorro) if ahorro else np.inf,
    }


def avance_meta(out: pd.DataFrame, y: str, meta: float, desde: str) -> pd.DataFrame:
    """Avance mensual contra una meta de ahorro (fracción del consumo esperado) desde un mes dado."""
    tramo = out[(out["periodo"] == "reporte") & (out["mes"] >= desde)].copy()
    tramo["ahorro_acum"] = tramo["ahorro"].cumsum()
    tramo["meta_acum"] = meta * tramo["esperado"].cumsum()
    tramo["avance"] = tramo["ahorro_acum"] / tramo["meta_acum"]
    tramo["enpi_meta"] = 1 - meta
    tramo["cumple_mes"] = tramo["enpi_indice"] <= 1 - meta
    return tramo[["mes", y, "esperado", "ahorro", "ahorro_acum", "meta_acum", "avance",
                  "enpi_indice", "enpi_meta", "cumple_mes"]]


def costo_perdidas(out: pd.DataFrame, precio: float, ventana: int = 6) -> pd.DataFrame:
    """Costo de cada aumento sostenido detectado por el CUSUM tabular (supuesto E-02).

    Exceso = diferencia sobre su nivel medio de los ``ventana`` meses previos a la alarma C+,
    sumado desde la alarma hasta la siguiente alarma de mejora.
    """
    rep = out[out["periodo"] == "reporte"]
    filas = []
    for i in rep.index[rep["alarma_aumento"]]:
        nivel = rep.loc[:i, "diferencia"].iloc[:-1].tail(ventana).mean()
        tramo = rep.loc[i:]
        fin_idx = tramo.index[tramo["alarma_mejora"]]
        tramo = tramo.loc[: fin_idx[0]] if len(fin_idx) else tramo
        exceso = float((tramo["diferencia"] - nivel).clip(lower=0).sum())
        filas.append({"detectada": rep.loc[i, "mes"], "hasta": tramo["mes"].iloc[-1],
                      "nivel_previo_kwh": nivel, "exceso_kwh": exceso, "costo_clp": exceso * precio})
    return pd.DataFrame(filas, columns=["detectada", "hasta", "nivel_previo_kwh", "exceso_kwh", "costo_clp"])
