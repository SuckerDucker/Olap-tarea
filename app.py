import io
import pandas as pd
import numpy as np
import streamlit as st
from datetime import datetime, timedelta
import random

st.set_page_config(page_title="OLAP Demo - Streamlit", layout="wide")

st.title("OLAP Multidimensional con Streamlit")
st.markdown("""
Esta app demuestra **Slice, Dice, Roll-up, Drill-down y Pivot** sobre un dataset de ventas.
Puedes **cargar un CSV** o **generar datos sintéticos** y exportar resultados para **Power BI**.
""")

# -----------------------------
# Sidebar: carga o generación
# -----------------------------
st.sidebar.header("Datos")
modo = st.sidebar.radio("Fuente de datos", ["Cargar CSV"])

def generar_datos(n=5000, seed=42):
    random.seed(seed)
    np.random.seed(seed)
    productos = ["A", "B", "C", "D", "E"]
    regiones = ["Centro", "Norte", "Sur", "Este", "Oeste"]
    fecha_inicio = datetime(2024, 1, 1)

    rows = []
    for _ in range(n):
        fecha = fecha_inicio + timedelta(days=random.randint(0, 364))
        producto = random.choice(productos)
        region = random.choice(regiones)
        ventas = random.randint(50, 1000)
        rows.append([fecha, producto, region, ventas])

    df = pd.DataFrame(rows, columns=["Fecha", "Producto", "Región", "Ventas"])
    df["Fecha"] = pd.to_datetime(df["Fecha"])
    df["Año"] = df["Fecha"].dt.year
    df["Mes"] = df["Fecha"].dt.month
    df["Trimestre"] = df["Fecha"].dt.to_period("Q").astype(str)
    return df

df = None
if modo == "Cargar CSV":
    file = st.sidebar.file_uploader("Sube ventas.csv", type=["csv"])
    if file:
        df = pd.read_csv(file, parse_dates=["Fecha"])
else:
    n = st.sidebar.number_input("Registros a generar", 1000, 500000, 5000, step=1000)
    seed = st.sidebar.number_input("Seed aleatoria", 0, 10_000, 42, step=1)
    if st.sidebar.button("Generar datos"):
        df = generar_datos(n=n, seed=seed)

# Normalización mínima
if df is not None and "Año" not in df.columns:
    df["Fecha"] = pd.to_datetime(df["Fecha"])
    df["Año"] = df["Fecha"].dt.year
    df["Mes"] = df["Fecha"].dt.month
    df["Trimestre"] = df["Fecha"].dt.to_period("Q").astype(str)

# -----------------------------
# Mostrar datos base
# -----------------------------
st.subheader("Datos")
if df is None:
    st.info("Carga un CSV o genera datos sintéticos desde la barra lateral.")
    st.stop()

st.dataframe(df.head(20), use_container_width=True)
st.caption(f"Registros: {len(df):,}")

# -----------------------------
# Controles de Slicers (para Slice/Dice)
# -----------------------------
st.subheader("Filtros (Slice / Dice)")
col1, col2, col3 = st.columns(3)

with col1:
    productos_sel = st.multiselect("Producto", sorted(df["Producto"].unique().tolist()))
with col2:
    regiones_sel = st.multiselect("Región", sorted(df["Región"].unique().tolist()))
with col3:
    anios_sel = st.multiselect("Año", sorted(df["Año"].unique().tolist()))

df_f = df.copy()
if productos_sel:
    df_f = df_f[df_f["Producto"].isin(productos_sel)]
if regiones_sel:
    df_f = df_f[df_f["Región"].isin(regiones_sel)]
if anios_sel:
    df_f = df_f[df_f["Año"].isin(anios_sel)]

st.write(f"**Registros filtrados (Dice/Slice):** {len(df_f):,}")

# -----------------------------
# Roll-up / Drill-down (Año → Trimestre → Mes)
# -----------------------------
st.subheader("Roll-up / Drill-down")
nivel = st.radio("Nivel de agregación", ["Año", "Trimestre", "Mes"], horizontal=True)

if nivel == "Año":
    roll = df_f.groupby(["Año"], as_index=False)["Ventas"].sum().sort_values("Año")
elif nivel == "Trimestre":
    roll = df_f.groupby(["Año", "Trimestre"], as_index=False)["Ventas"].sum().sort_values(["Año", "Trimestre"])
else:  # Mes
    roll = df_f.groupby(["Año", "Mes"], as_index=False)["Ventas"].sum().sort_values(["Año", "Mes"])

st.dataframe(roll, use_container_width=True)

# Gráfico simple
st.bar_chart(roll.set_index(roll.columns[0])["Ventas"])

# -----------------------------
# Pivot (Tabla dinámica Región x Producto)
# -----------------------------
st.subheader("Pivot: Región × Producto (Suma de Ventas)")
pivot = pd.pivot_table(
    df_f,
    values="Ventas",
    index="Región",
    columns="Producto",
    aggfunc="sum",
    fill_value=0
)
st.dataframe(pivot, use_container_width=True)

# -----------------------------
# Resúmenes adicionales
# -----------------------------
st.subheader("Resumenes útiles")
c1, c2, c3 = st.columns(3)
with c1:
    st.metric("Ventas totales (filtro aplicado)", f"{df_f['Ventas'].sum():,}")
with c2:
    st.metric("Promedio de venta", f"{df_f['Ventas'].mean():.2f}")
with c3:
    st.metric("Registros filtrados", f"{len(df_f):,}")

# -----------------------------
# Exportar para Power BI
# -----------------------------
st.subheader("Exportar resultados para Power BI")
buffer = io.BytesIO()
with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
    df.to_excel(writer, sheet_name="Datos", index=False)
    df_f.to_excel(writer, sheet_name="SliceDice", index=False)
    pivot.to_excel(writer, sheet_name="Pivot")
    # Roll según nivel
    roll.to_excel(writer, sheet_name=f"Roll_{nivel}", index=False)
st.download_button(
    label="Descargar Excel con OLAP (Datos, SliceDice, Pivot, Roll)",
    data=buffer.getvalue(),
    file_name="ventas_OLAP.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)

st.success("Listo. Carga este Excel en Power BI (Inicio → Obtener datos → Excel) para crear visualizaciones.")
