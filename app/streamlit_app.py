"""Streamlit dashboard for Cookie Cats A/B test."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from abtest.data import load_and_validate
from abtest.stats import check_srm, proportions_ztest

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "raw" / "cookie_cats.csv"

st.set_page_config(page_title="Cookie Cats A/B Test", layout="wide")
st.title("Cookie Cats A/B Test")
st.caption("¿Mover el gate del nivel 30 al 40 afecta la retención?")


@st.cache_data(show_spinner=False)
def load_data(path: Path) -> pd.DataFrame:
    return load_and_validate(path)


if not DATA_PATH.exists():
    st.warning(
        f"No se encontró el dataset en `{DATA_PATH}`. "
        "Descarga `cookie_cats.csv` de Kaggle y colócalo en `data/raw/`."
    )
    st.stop()

df = load_data(DATA_PATH)

st.sidebar.header("Filtros")
max_rounds = int(df["sum_gamerounds"].max())
rounds_range = st.sidebar.slider(
    "Rango de sum_gamerounds",
    min_value=0,
    max_value=max_rounds,
    value=(0, max_rounds),
)
filtered = df[df["sum_gamerounds"].between(rounds_range[0], rounds_range[1])].copy()

control = filtered[filtered["version"] == "gate_30"]
treatment = filtered[filtered["version"] == "gate_40"]

col1, col2, col3, col4 = st.columns(4)
col1.metric("Usuarios (control)", f"{len(control):,}")
col2.metric("Usuarios (treatment)", f"{len(treatment):,}")
col3.metric(
    "D1 retención control", f"{control['retention_1'].mean():.3%}" if len(control) else "N/A"
)
col4.metric(
    "D1 retención treatment", f"{treatment['retention_1'].mean():.3%}" if len(treatment) else "N/A"
)

st.subheader("Sample Ratio Mismatch (SRM)")
if len(control) and len(treatment):
    srm = check_srm(len(control), len(treatment))
    st.write(srm)
else:
    st.info("No hay datos suficientes para el chequeo SRM.")

st.subheader("Retención D7 (métrica primaria)")
if len(control) and len(treatment):
    d7 = proportions_ztest(
        successes_a=int(control["retention_7"].sum()),
        total_a=len(control),
        successes_b=int(treatment["retention_7"].sum()),
        total_b=len(treatment),
    )
    d7_df = pd.DataFrame([d7]).T.rename(columns={0: "value"})
    st.dataframe(d7_df, use_container_width=True)

    if d7["p_value"] < 0.05 and d7["diff"] > 0:
        st.success("Resultado: gate_30 retiene más que gate_40 (significativo).")
    elif d7["p_value"] < 0.05 and d7["diff"] < 0:
        st.success("Resultado: gate_40 retiene más que gate_30 (significativo).")
    else:
        st.info("Resultado: no se detecta diferencia estadísticamente significativa en D7.")
else:
    st.info("No hay datos suficientes para el test de D7.")

st.subheader("Distribución de rondas (sum_gamerounds)")
st.bar_chart(filtered["sum_gamerounds"].clip(upper=200).value_counts().sort_index())

st.caption("Dashboard preliminar (F0/F4). La lógica estadística vive en `src/abtest/`.")
