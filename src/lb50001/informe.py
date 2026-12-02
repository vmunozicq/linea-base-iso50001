"""Informe de desempeño energético de una página, en HTML autocontenido (se imprime a PDF desde el navegador)."""
from __future__ import annotations

import html
from datetime import date

import pandas as pd

from .modelo import ResultadoLB


def _clp(x: float) -> str:
    return "$ " + f"{x:,.0f}".replace(",", ".")


def _num(x: float, dec: int = 0) -> str:
    s = f"{x:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def _tabla(df: pd.DataFrame) -> str:
    return df.to_html(index=False, border=0, classes="t", escape=True)


def _svg_lineas(meses: list[str], series: list[tuple[str, list[float], str, bool]],
                marcas: list[tuple[str, float]] | None = None, ancho: int = 860, alto: int = 260) -> str:
    """Gráfico de líneas en SVG inline (sin dependencias externas, se imprime bien).

    ``series``: (nombre, valores, color, punteada). ``marcas``: (mes, valor) a destacar con una X roja.
    """
    ml, mr, mt, mb = 56, 12, 12, 46
    w, h = ancho - ml - mr, alto - mt - mb
    valores = [v for _, vs, _, _ in series for v in vs] + [0.0]
    vmin, vmax = min(valores), max(valores)
    if vmax == vmin:
        vmax = vmin + 1
    n = max(len(meses) - 1, 1)

    def px(i: int) -> float:
        return ml + w * i / n

    def py(v: float) -> float:
        return mt + h * (1 - (v - vmin) / (vmax - vmin))

    partes = [f'<svg viewBox="0 0 {ancho} {alto}" width="100%" role="img" '
              f'style="font:11px sans-serif">']
    for k in range(5):
        v = vmin + (vmax - vmin) * k / 4
        partes.append(f'<line x1="{ml}" x2="{ml + w}" y1="{py(v):.1f}" y2="{py(v):.1f}" stroke="#eef1f5"/>'
                      f'<text x="{ml - 6}" y="{py(v) + 4:.1f}" text-anchor="end" fill="#5b6475">'
                      f'{_num(v, 0)}</text>')
    paso = max(1, len(meses) // 8)
    for i in range(0, len(meses), paso):
        partes.append(f'<text x="{px(i):.1f}" y="{mt + h + 16}" text-anchor="middle" fill="#5b6475">'
                      f'{meses[i]}</text>')
    for nombre, vs, color, punteada in series:
        pts = " ".join(f"{px(i):.1f},{py(v):.1f}" for i, v in enumerate(vs))
        dash = ' stroke-dasharray="6 4"' if punteada else ""
        partes.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2"{dash}/>')
    for mes, v in marcas or []:
        if mes in meses:
            x, y = px(meses.index(mes)), py(v)
            partes.append(f'<path d="M{x - 6},{y - 6}L{x + 6},{y + 6}M{x - 6},{y + 6}L{x + 6},{y - 6}" '
                          f'stroke="#c0392b" stroke-width="3"/>')
    x = ml
    for nombre, _, color, punteada in series:
        dash = ' stroke-dasharray="6 4"' if punteada else ""
        partes.append(f'<line x1="{x}" x2="{x + 22}" y1="{alto - 8}" y2="{alto - 8}" stroke="{color}" '
                      f'stroke-width="2"{dash}/><text x="{x + 28}" y="{alto - 4}" fill="#1d2433">'
                      f'{html.escape(nombre)}</text>')
        x += 40 + 7 * len(nombre)
    if marcas:
        partes.append(f'<text x="{x}" y="{alto - 4}" fill="#c0392b">✕ pérdida detectada</text>')
    partes.append("</svg>")
    return "".join(partes)


def _grafico(rep: pd.DataFrame, meta: pd.DataFrame | None) -> str:
    if meta is not None and len(meta):
        meses = list(meta["mes"])
        acum = dict(zip(meta["mes"], meta["ahorro_acum"] / 1000))
        series = [("Ahorro acumulado real (MWh)", list(meta["ahorro_acum"] / 1000), "#1f6fd1", False),
                  ("Meta acumulada (MWh)", list(meta["meta_acum"] / 1000), "#2e9e5b", True)]
    else:
        meses = list(rep["mes"])
        acum = dict(zip(rep["mes"], -rep["cusum"] / 1000))
        series = [("Ahorro acumulado real (MWh)", list(-rep["cusum"] / 1000), "#1f6fd1", False)]
    marcas = [(m, acum[m]) for m in rep.loc[rep["alarma_aumento"], "mes"] if m in acum]
    return _svg_lineas(meses, series, marcas)


def generar_informe(res: ResultadoLB, out: pd.DataFrame, validacion: pd.DataFrame, incert: dict,
                    meta: pd.DataFrame | None, meta_frac: float | None, perdidas: pd.DataFrame,
                    precio: float, titulo: str = "Planta de demostración (datos sintéticos)",
                    sinteticos: bool = True) -> str:
    aviso = "Generado con una herramienta de portafolio personal; revise los supuestos antes de usarlo."
    if sinteticos:
        aviso += " Los datos de producción y consumo de la demostración son sintéticos."
    rep = out[out["periodo"] == "reporte"]
    base = out[out["periodo"] == "base"]
    ahorro = incert["ahorro"]
    conf = int(round(incert["confianza"] * 100))

    if meta is not None and len(meta):
        avance = meta["avance"].iloc[-1]
        estado = "Cumple" if avance >= 1 else "No cumple"
        meta_txt = (f"Meta {meta_frac:.0%} de ahorro desde {meta['mes'].iloc[0]}: "
                    f"<b>{estado}</b> ({avance:.0%} de lo comprometido al {meta['mes'].iloc[-1]}).")
    else:
        meta_txt = "Sin meta definida."

    val = validacion.copy()
    val["valor"] = [f"{v:.3g}" for v in val["valor"]]
    val["cumple"] = val["cumple"].map({True: "✔", False: "✘"})

    perd = perdidas.copy()
    if len(perd):
        perd = pd.DataFrame({"Detectada": perd["detectada"], "Hasta": perd["hasta"],
                             "Exceso (MWh)": [_num(x / 1000, 1) for x in perd["exceso_kwh"]],
                             "Costo mínimo": [_clp(x) for x in perd["costo_clp"]]})
        perd_html = _tabla(perd)
    else:
        perd_html = "<p>No se detectaron aumentos sostenidos de consumo.</p>"

    fig_html = _grafico(rep, meta)
    kpis = [
        ("Ahorro acumulado", f"{_num(ahorro / 1000, 1)} MWh",
         f"± {_num(incert['u_ashrae'] / 1000, 1)} MWh ({conf} %, ASHRAE G14)"),
        ("Ahorro valorizado", _clp(ahorro * precio), f"a {_num(precio, 2)} CLP/kWh (mínimo, solo energía)"),
        ("Ahorro relativo", _num(incert['fraccion'] * 100, 1) + " %", "del consumo esperado"),
        ("Pérdidas detectadas", _clp(perdidas["costo_clp"].sum()) if len(perdidas) else "$ 0",
         f"{len(perdidas)} evento(s)"),
    ]
    kpi_html = "".join(f"<div class='k'><div class='kl'>{html.escape(a)}</div><div class='kv'>{b}</div>"
                       f"<div class='ks'>{html.escape(c)}</div></div>" for a, b, c in kpis)

    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Informe de desempeño energético</title>
<style>
 body{{font-family:-apple-system,Segoe UI,Roboto,Arial,sans-serif;color:#1d2433;max-width:900px;margin:24px auto;
      padding:0 16px;font-size:13px;line-height:1.45;background:#fff}}
 h1{{font-size:20px;margin:0}} h2{{font-size:14px;margin:18px 0 6px;border-bottom:1px solid #dde2ea;padding-bottom:3px}}
 .sub{{color:#5b6475;margin:2px 0 12px}} .aviso{{background:#fff6e0;border:1px solid #f0d58c;padding:6px 10px;
      border-radius:6px;font-size:12px}}
 .kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:12px 0}}
 .k{{border:1px solid #dde2ea;border-radius:8px;padding:8px}} .kl{{color:#5b6475;font-size:11px}}
 .kv{{font-size:18px;font-weight:600}} .ks{{color:#5b6475;font-size:11px}}
 table.t{{border-collapse:collapse;width:100%;font-size:12px}} table.t th,table.t td{{border-bottom:1px solid #eef1f5;
      padding:3px 6px;text-align:left}} code{{background:#f4f6f9;padding:1px 4px;border-radius:4px}}
 .cols{{display:grid;grid-template-columns:1fr 1fr;gap:16px}} footer{{color:#8a92a3;font-size:11px;margin-top:16px}}
 @media (max-width:640px){{.kpis,.cols{{grid-template-columns:1fr 1fr}}}}
 @media print{{body{{margin:0}} .noprint{{display:none}}}}
</style></head><body>
<h1>Informe de desempeño energético · ISO 50001 / ISO 50006</h1>
<div class="sub">{html.escape(titulo)} · Periodo base {base['mes'].iloc[0]}–{base['mes'].iloc[-1]} ·
 Reporte {rep['mes'].iloc[0]}–{rep['mes'].iloc[-1]} · Generado el {date.today():%d-%m-%Y}</div>
<div class="aviso">{aviso}</div>
<div class="kpis">{kpi_html}</div>
<p>{meta_txt}</p>
<h2>Ahorro acumulado vs meta</h2>
{fig_html}
<div class="cols">
<div><h2>Línea base energética</h2><p><code>{html.escape(res.ecuacion())}</code></p>
<p>R² {res.r2:.3f} · CV(RMSE) {res.cv_rmse:.1%} · n = {res.n} meses</p>{_tabla(val)}</div>
<div><h2>Pérdidas detectadas (CUSUM tabular)</h2>{perd_html}
<h2>Incertidumbre del ahorro</h2>
<p>ASHRAE G14: ± {_num(incert['u_ashrae'] / 1000, 1)} MWh ·
 Regresión (IPMVP): ± {_num(incert['u_regresion'] / 1000, 1)} MWh
 ({conf} % de confianza). Incertidumbre relativa {incert['relativa_ashrae']:.0%} del ahorro
 (ASHRAE G14 pide &lt; 50 % a 68 %).</p></div>
</div>
<footer>Ahorro determinado según ISO 50047 / IPMVP opción C (línea base por regresión lineal múltiple),
con criterios estadísticos e incertidumbre de ASHRAE Guideline 14. EnPI normalizado real/esperado (ISO 50006),
CUSUM tabular de Page con recentrado.
Supuestos y limitaciones en MODELO.md del repositorio. Para PDF: imprimir desde el navegador.</footer>
</body></html>"""
