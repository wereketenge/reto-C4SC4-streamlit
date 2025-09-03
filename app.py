# ======================================
# APP: Desempeño de colaboradores — Socialize your knowledge
# Autor: Josué Villalobos Márquez
# ======================================

# === SECCIÓN: Imports y configuración de página ===
import streamlit as st
import pandas as pd
import numpy as np
import altair as alt
from PIL import Image

st.set_page_config(
    page_title="Desempeño de colaboradores — SYK",
    page_icon="📊",
    layout="wide"
)

# === SECCIÓN: Título y descripción ===
st.title("Desempeño de colaboradores — Socialize your knowledge")
st.write(
    "Esta aplicación muestra análisis y KPI’s del desempeño de los colaboradores. "
    "Utiliza los filtros para explorar por género, estado civil y rangos de puntaje de desempeño."
)

# === SECCIÓN: Logotipo de la empresa (sidebar) ===
with st.sidebar:
    st.header("Panel de filtros")
    try:
        logo = Image.open("logo.png")  # Coloca un archivo logo.png en el mismo directorio del app
        st.image(logo, use_container_width=True)
    except Exception:
        st.markdown("**Socialize your knowledge**")

# === SECCIÓN: Carga de datos (uploader + archivo por defecto) ===
@st.cache_data
def load_data(uploaded_file=None):
    if uploaded_file is not None:
        data = pd.read_csv(uploaded_file)
    else:
        data = pd.read_csv("Employee_data.csv")
    # Parseo de fechas si existen
    for c in ["birth_date", "hiring_date", "last_performance_date"]:
        if c in data.columns:
            data[c] = pd.to_datetime(data[c], errors="coerce")
    return data

uploaded = st.sidebar.file_uploader("Sube employee_data.csv", type=["csv"])
df = load_data(uploaded)

# Validación de columnas requeridas
required_cols = [
    "name_employee","birth_date","age","gender","marital_status","hiring_date",
    "position","salary","performance_score","last_performance_date",
    "average_work_hours","satisfaction_level","absences"
]
missing = [c for c in required_cols if c not in df.columns]
if missing:
    st.error(f"Faltan columnas requeridas en el CSV: {', '.join(missing)}")
    st.stop()

# === SECCIÓN: Controles de filtrado (género, rango desempeño, estado civil) ===
gender_options = ["Todos"] + sorted([g for g in df["gender"].dropna().unique().tolist()])
gender_sel = st.sidebar.selectbox("Género del empleado", gender_options, index=0)

perf_min = int(np.nanmin(df["performance_score"]))
perf_max = int(np.nanmax(df["performance_score"]))
perf_range = st.sidebar.slider(
    "Rango del puntaje de desempeño",
    min_value=perf_min,
    max_value=perf_max,
    value=(perf_min, perf_max),
    step=1
)

marital_options = ["Todos"] + sorted([m for m in df["marital_status"].dropna().unique().tolist()])
marital_sel = st.sidebar.selectbox("Estado civil del empleado", marital_options, index=0)

# Aplicación de filtros
mask = df["performance_score"].between(perf_range[0], perf_range[1])
if gender_sel != "Todos":
    mask &= (df["gender"] == gender_sel)
if marital_sel != "Todos":
    mask &= (df["marital_status"] == marital_sel)

df_f = df.loc[mask].copy()
st.caption(f"Registros filtrados: {len(df_f):,} de {len(df):,}")

# === SECCIÓN: KPI’s principales ===
k1, k2, k3, k4 = st.columns(4)
with k1:
    st.metric("Colaboradores", f"{len(df_f):,}")
with k2:
    st.metric("Salario promedio", f"${df_f['salary'].mean():,.2f}")
with k3:
    st.metric("Puntaje promedio", f"{df_f['performance_score'].mean():.2f}")
with k4:
    st.metric("Satisfacción promedio", f"{df_f['satisfaction_level'].mean():.2f}")

st.markdown("---")

# === SECCIÓN: Distribución de puntajes de desempeño ===
st.subheader("Distribución de los puntajes de desempeño")
hist = (
    alt.Chart(df_f)
    .mark_bar()
    .encode(
        alt.X("performance_score:Q", bin=alt.Bin(step=1), title="Puntaje de desempeño"),
        alt.Y("count()", title="Número de empleados"),
        tooltip=[alt.Tooltip("count()", title="Empleados")]
    )
    .properties(height=300)
)
st.altair_chart(hist, use_container_width=True)

# === SECCIÓN: Promedio de horas trabajadas por género ===
st.subheader("Promedio de horas trabajadas por género")
hours_gender = (
    df_f.groupby("gender", dropna=False)["average_work_hours"]
    .mean()
    .reset_index()
    .rename(columns={"average_work_hours": "avg_hours"})
)
bar = (
    alt.Chart(hours_gender)
    .mark_bar()
    .encode(
        x=alt.X("gender:N", title="Género"),
        y=alt.Y("avg_hours:Q", title="Horas promedio/mes"),
        tooltip=["gender:N", alt.Tooltip("avg_hours:Q", format=".2f", title="Horas promedio")]
    )
    .properties(height=300)
)
st.altair_chart(bar, use_container_width=True)

# === SECCIÓN: Edad de los empleados vs salario ===
st.subheader("Edad de los empleados vs. salario")
scatter_age_salary = (
    alt.Chart(df_f)
    .mark_circle(opacity=0.6)
    .encode(
        x=alt.X("age:Q", title="Edad"),
        y=alt.Y("salary:Q", title="Salario"),
        tooltip=["name_employee:N", "position:N", "age:Q", "salary:Q"]
    )
    .properties(height=350)
)
st.altair_chart(scatter_age_salary, use_container_width=True)

# === SECCIÓN: Relación horas trabajadas vs puntaje de desempeño ===
st.subheader("Relación: horas trabajadas vs puntaje de desempeño")
scatter_hours_perf = (
    alt.Chart(df_f)
    .mark_circle(opacity=0.6)
    .encode(
        x=alt.X("average_work_hours:Q", title="Horas promedio/mes"),
        y=alt.Y("performance_score:Q", title="Puntaje de desempeño"),
        tooltip=["name_employee:N", "average_work_hours:Q", "performance_score:Q"]
    )
    .properties(height=350)
)
st.altair_chart(scatter_hours_perf, use_container_width=True)

# === SECCIÓN: Conclusiones del análisis ===
st.header("Conclusiones")
corr = float(df_f["average_work_hours"].corr(df_f["performance_score"])) if len(df_f) > 1 else np.nan
st.write(f"- La correlación **horas promedio vs desempeño** es aproximadamente: **{corr:.2f}** (donde valores cercanos a 1 indican asociación positiva).")
st.write("- Revisa la distribución de desempeño para identificar concentración en ciertas calificaciones (p.ej., sesgo hacia 3 o 4).")
st.write("- Compara la media de horas por género para detectar diferencias operativas que puedan requerir acciones de balanceo de carga.")
st.write("- Explora la relación entre **edad** y **salario** para asegurar equidad y competitividad en compensaciones.")

