"""Streamlit dashboard for Cookie Cats A/B test."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from abtest.data import load_and_validate
from abtest.stats import (
    bootstrap_diff,
    check_srm,
    mann_whitney_test,
    segment_effect,
    summarize_ab_test,
)

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "raw" / "cookie_cats.csv"
CONTROL = "gate_30"
TREATMENT = "gate_40"
SEGMENTS = ["All", "0", "1", "2-10", "11-50", "51-100", "100+"]


def _apply_segment_filter(df: pd.DataFrame, segment: str) -> pd.DataFrame:
    if segment == "All":
        return df
    bins = {
        "0": (0, 0),
        "1": (1, 1),
        "2-10": (2, 10),
        "11-50": (11, 50),
        "51-100": (51, 100),
        "100+": (101, float("inf")),
    }
    lo, hi = bins[segment]
    return df[df["sum_gamerounds"].between(lo, hi)]


@st.cache_data(show_spinner=False)
def load_data(path: Path) -> pd.DataFrame:
    return load_and_validate(path)


st.set_page_config(page_title="Cookie Cats A/B Test", layout="wide")
st.title("Cookie Cats A/B Test")
st.caption("?Mover el gate del nivel 30 al 40 afecta la retenci?n? (m?trica primaria: D7)")

if not DATA_PATH.exists():
    st.warning(
        f"No se encontr? el dataset en `{DATA_PATH}`. "
        "Descarga `cookie_cats.csv` de Kaggle y col?calo en `data/raw/`."
    )
    st.code(".\\scripts\\download_data.ps1", language="powershell")
    st.stop()

df = load_data(DATA_PATH)

st.sidebar.header("Filtros")
segment = st.sidebar.selectbox("Segmento de intensidad (sum_gamerounds)", SEGMENTS, index=0)
metric = st.sidebar.selectbox("M?trica de retenci?n", ["retention_7", "retention_1"], index=0)
max_rounds = int(df["sum_gamerounds"].max())
rounds_range = st.sidebar.slider(
    "Rango de sum_gamerounds (refina filtro)",
    min_value=0,
    max_value=max_rounds,
    value=(0, max_rounds),
)

filtered = _apply_segment_filter(df, segment)
filtered = filtered[filtered["sum_gamerounds"].between(rounds_range[0], rounds_range[1])].copy()
control = filtered[filtered["version"] == CONTROL]
treatment = filtered[filtered["version"] == TREATMENT]

st.subheader("KPIs")
c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("Usuarios gate_30", f"{len(control):,}")
c2.metric("Usuarios gate_40", f"{len(treatment):,}")
c3.metric("D7 gate_30", f"{control['retention_7'].mean():.2%}" if len(control) else "N/A")
c4.metric("D7 gate_40", f"{treatment['retention_7'].mean():.2%}" if len(treatment) else "N/A")
c5.metric("D1 gate_30", f"{control['retention_1'].mean():.2%}" if len(control) else "N/A")
c6.metric("D1 gate_40", f"{treatment['retention_1'].mean():.2%}" if len(treatment) else "N/A")

st.subheader("Validez: SRM (50/50)")
if len(control) and len(treatment):
    srm = check_srm(len(control), len(treatment), expected_ratio=0.5, alpha=0.01)
    srm_cols = st.columns(4)
    srm_cols[0].metric("chi?", f"{srm['chi2']:.3f}")
    srm_cols[1].metric("p-value", f"{srm['p_value']:.5f}")
    srm_cols[2].metric("Pass (p>=0.01)", "S?" if srm["passes"] else "No")
    srm_cols[3].metric("Split", f"{len(control):,} / {len(treatment):,}")
    if not srm["passes"]:
        st.warning(
            "SRM en alerta: el desbalance es estad?sticamente detectable. Revisar asignaci?n/instrumentaci?n."
        )
else:
    st.info("No hay datos suficientes para SRM.")

st.subheader(f"Resultado del test ? {metric}")
if len(control) and len(treatment):
    result = summarize_ab_test(
        filtered, metric=metric, control=CONTROL, treatment=TREATMENT, alpha=0.05
    )
    res_df = pd.DataFrame([result]).T.rename(columns={0: "value"})
    left, right = st.columns([1, 1])
    with left:
        st.dataframe(res_df, use_container_width=True)
    with right:
        fig, ax = plt.subplots(figsize=(5, 3.5))
        rates = [result["rate_a"], result["rate_b"]]
        labels = [CONTROL, TREATMENT]
        bars = ax.bar(labels, rates, color=["#4C78A8", "#F58518"])
        ax.set_ylabel("Retention rate")
        ax.set_title(metric)
        ax.bar_label(bars, fmt="%.3%")
        ax.set_ylim(0, max(rates) * 1.25 if max(rates) > 0 else 1)
        st.pyplot(fig, clear_figure=True)

    diff_pp = result["diff"] * 100
    ci_low_pp = result["ci_low"] * 100
    ci_high_pp = result["ci_high"] * 100
    st.caption(
        f"Diferencia (gate_30 - gate_40): {diff_pp:+.3f} pp | IC95% [{ci_low_pp:+.3f}, {ci_high_pp:+.3f}] pp | p={result['p_value']:.5f}"
    )
else:
    st.info("No hay datos suficientes para el test.")

st.subheader("Distribuci?n de sum_gamerounds")
if len(filtered):
    col_a, col_b = st.columns(2)
    clip = col_a.checkbox("Recortar eje a 200 rondas (recomendado)", value=True)
    log_scale = col_b.checkbox("Escala log en eje Y", value=False)
    series = filtered["sum_gamerounds"].clip(upper=200) if clip else filtered["sum_gamerounds"]
    fig2, ax2 = plt.subplots(figsize=(8, 3.5))
    for name, color in [(CONTROL, "#4C78A8"), (TREATMENT, "#F58518")]:
        vals = series[filtered["version"] == name]
        ax2.hist(vals, bins=50, alpha=0.55, label=name, color=color)
    ax2.set_xlabel("sum_gamerounds" + (" (clipped a 200)" if clip else ""))
    ax2.set_ylabel("Usuarios")
    if log_scale:
        ax2.set_yscale("log")
    ax2.legend()
    st.pyplot(fig2, clear_figure=True)

    with st.expander("Robustez engagement (Mann-Whitney + bootstrap)"):
        if len(control) and len(treatment):
            mw = mann_whitney_test(control["sum_gamerounds"], treatment["sum_gamerounds"])
            boot = bootstrap_diff(
                control["sum_gamerounds"],
                treatment["sum_gamerounds"],
                stat="mean",
                n_boot=2000,
                seed=42,
            )
            st.write({"mann_whitney": mw, "bootstrap_mean": boot})
        else:
            st.info("No hay datos suficientes para el test robusto.")
else:
    st.info("Sin datos para el gr?fico.")

st.subheader("Efecto por segmento (exploratorio, D7)")
if segment == "All" and rounds_range == (0, max_rounds):
    seg = segment_effect(df, metric="retention_7", control=CONTROL, treatment=TREATMENT)
else:
    seg = segment_effect(filtered, metric="retention_7", control=CONTROL, treatment=TREATMENT)
st.dataframe(seg, use_container_width=True)
plot_seg = seg.dropna(subset=["diff"]).copy()
if not plot_seg.empty:
    fig3, ax3 = plt.subplots(figsize=(8, 3.5))
    x = range(len(plot_seg))
    ax3.bar(x, plot_seg["diff"] * 100, color="#4C78A8")
    ax3.axhline(0, color="black", linewidth=1)
    ax3.set_xticks(list(x))
    ax3.set_xticklabels(plot_seg["segment"])
    ax3.set_ylabel("Diff D7 (gate_30 - gate_40), pp")
    ax3.set_title("Efecto por segmento")
    st.pyplot(fig3, clear_figure=True)
st.caption("Exploratorio: no usar para cambiar la m?trica primaria post-hoc.")

st.subheader("Recomendaci?n")
if len(control) and len(treatment):
    d7_all = summarize_ab_test(df, metric="retention_7", control=CONTROL, treatment=TREATMENT)
    d7_view = summarize_ab_test(
        filtered, metric="retention_7", control=CONTROL, treatment=TREATMENT
    )
    if d7_all["p_value"] < 0.05 and d7_all["diff"] > 0:
        verdict = "NO-SHIP (mantener gate_30)"
        detail = "D7 global cae en gate_40 con diferencia estad?sticamente significativa."
    elif d7_all["p_value"] < 0.05 and d7_all["diff"] < 0:
        verdict = "SHIP (considerar gate_40)"
        detail = "D7 global mejora en gate_40 con diferencia estad?sticamente significativa."
    else:
        verdict = "ITERAR / M?S DATOS"
        detail = "No hay evidencia significativa en D7 global para una decisi?n concluyente."
    st.markdown(f"**Decisi?n sugerida (global): {verdict}**")
    st.write(detail)
    st.write(
        {
            "global_d7_diff_pp": round(d7_all["diff"] * 100, 4),
            "global_d7_p_value": round(d7_all["p_value"], 6),
            "filtered_d7_diff_pp": round(d7_view["diff"] * 100, 4),
            "filtered_d7_p_value": round(d7_view["p_value"], 6),
        }
    )
    st.info(
        "Limitaciones: SRM global con alerta (p~0.0086), sin fechas para novelty effect, "
        "m?trica de corto plazo (D1/D7). Ver `reports/decision_memo.md`."
    )
