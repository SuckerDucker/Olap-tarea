import io
import pandas as pd
import numpy as np
import streamlit as st
from datetime import datetime, timedelta
import random

st.set_page_config(page_title="OLAP Demo - Análisis de Ventas", layout="wide")

st.title("OLAP Interactivo - Análisis de Ventas")
st.markdown("""
Esta aplicación te permite analizar un conjunto de datos de ventas utilizando técnicas **Slice**, **Dice**, **Roll-up**, **Drill-down** y **Pivot**. Tienes la opción de **subir tu propio archivo CSV** o **generar datos sintéticos** para explorar diferentes aspectos del análisis de ventas.
Puedes también exportar los resultados a un archivo Excel para su posterior visualización en **Power BI**.
""")

# -----------------------------
# Sidebar: Selección de datos
# -----------------------------
st.sidebar.header("Configuración de Datos")
source = st.sidebar.radio("Selecciona fuente de datos", ["Subir archivo CSV", "Generar datos de ejemplo"])

def generate_sample_data(n=5000, seed=42):
    random.seed(seed)
    np.random.seed(seed)
    products = ["A", "B", "C", "D", "E"]
    regions = ["Centro", "Norte", "Sur", "Este", "Oeste"]
    start_date = datetime(2024, 1, 1)

    data = []
    for _ in range(n):
        date = start_date + timedelta(days=random.randint(0, 364))
        product = random.choice(products)
        region = random.choice(regions)
        sales = random.randint(50, 1000)
        data.append([date, product, region, sales])

    df = pd.DataFrame(data, columns=["Fecha", "Producto", "Región", "Ventas"])
    df["Fecha"] = pd.to_datetime(df["Fecha"])
    df["Año"] = df["Fecha"].dt.year
    df["Mes"] = df["Fecha"].dt.month
    df["Trimestre"] = df["Fecha"].dt.to_period("Q").astype(str)
    return df

data_frame = None
if source == "Subir archivo CSV":
    uploaded_file = st.sidebar.file_uploader("Selecciona un archivo CSV", type=["csv"])
    if uploaded_file:
        data_frame = pd.read_csv(uploaded_file, parse_dates=["Fecha"])
else:
    num_records = st.sidebar.number_input("Número de registros a generar", 1000, 500000, 5000, step=1000)
    random_seed = st.sidebar.number_input("Semilla aleatoria", 0, 10000, 42, step=1)
    if st.sidebar.button("Generar datos"):
        data_frame = generate_sample_data(n=num_records, seed=random_seed)

# Asegurarse de tener las columnas necesarias
if data_frame is not None and "Año" not in data_frame.columns:
    data_frame["Fecha"] = pd.to_datetime(data_frame["Fecha"])
    data_frame["Año"] = data_frame["Fecha"].dt.year
    data_frame["Mes"] = data_frame["Fecha"].dt.month
    data_frame["Trimestre"] = data_frame["Fecha"].dt.to_period("Q").astype(str)

# -----------------------------
# Mostrar los primeros datos
# -----------------------------
st.subheader("Muestra de Datos")
if data_frame is None:
    st.info("Por favor, carga un archivo CSV o genera datos sintéticos desde la barra lateral.")
    st.stop()

st.dataframe(data_frame.head(20), use_container_width=True)
st.caption(f"Total de registros: {len(data_frame):,}")

# -----------------------------
# Filtros: Slice / Dice
# -----------------------------
st.subheader("Configura tu Análisis (Filtros de Datos)")
st.markdown("""
Puedes aplicar filtros para personalizar el análisis. Selecciona los productos, regiones y años que te interesan para analizar los datos con mayor detalle.
""")
col1, col2, col3 = st.columns(3)

with col1:
    selected_products = st.multiselect("Selecciona productos", sorted(data_frame["Producto"].unique().tolist()))
with col2:
    selected_regions = st.multiselect("Selecciona regiones", sorted(data_frame["Región"].unique().tolist()))
with col3:
    selected_years = st.multiselect("Selecciona años", sorted(data_frame["Año"].unique().tolist()))

filtered_df = data_frame.copy()
if selected_products:
    filtered_df = filtered_df[filtered_df["Producto"].isin(selected_products)]
if selected_regions:
    filtered_df = filtered_df[filtered_df["Región"].isin(selected_regions)]
if selected_years:
    filtered_df = filtered_df[filtered_df["Año"].isin(selected_years)]

st.write(f"**Registros filtrados (Slice/Dice):** {len(filtered_df):,}")

# -----------------------------
# Roll-up / Drill-down
# -----------------------------
st.subheader("Explora los Datos a Diferentes Niveles (Roll-up / Drill-down)")
st.markdown("""
Usa las opciones de **Roll-up** y **Drill-down** para cambiar el nivel de agregación y obtener detalles más generales o específicos del análisis.
""")
aggregation_level = st.radio("Nivel de agregación", ["Año", "Trimestre", "Mes"], horizontal=True)

if aggregation_level == "Año":
    aggregated_data = filtered_df.groupby(["Año"], as_index=False)["Ventas"].sum().sort_values("Año")
elif aggregation_level == "Trimestre":
    aggregated_data = filtered_df.groupby(["Año", "Trimestre"], as_index=False)["Ventas"].sum().sort_values(["Año", "Trimestre"])
else:  # Mes
    aggregated_data = filtered_df.groupby(["Año", "Mes"], as_index=False)["Ventas"].sum().sort_values(["Año", "Mes"])

st.dataframe(aggregated_data, use_container_width=True)

# Gráfico de barras
st.bar_chart(aggregated_data.set_index(aggregated_data.columns[0])["Ventas"])

# -----------------------------
# Pivot (Tabla dinámica)
# -----------------------------
st.subheader("Distribución de Ventas: Producto vs Región")
pivot_table = pd.pivot_table(
    filtered_df,
    values="Ventas",
    index="Región",
    columns="Producto",
    aggfunc="sum",
    fill_value=0
)
st.dataframe(pivot_table, use_container_width=True)

# -----------------------------
# Resúmenes útiles
# -----------------------------
st.subheader("Métricas y Resúmenes")
c1, c2, c3 = st.columns(3)
with c1:
    st.metric("Total de Ventas (Filtro aplicado)", f"${filtered_df['Ventas'].sum():,}")
with c2:
    st.metric("Promedio de Ventas por Producto", f"${filtered_df['Ventas'].mean():.2f}")
with c3:
    st.metric("Total de Registros Filtrados", f"{len(filtered_df):,}")

# -----------------------------
# Exportar resultados para Power BI
# -----------------------------
st.subheader("Exporta tus Datos para Visualización en Power BI")
st.markdown("""
Al finalizar el análisis, puedes exportar todos los resultados a un archivo Excel para cargarlo en Power BI y realizar visualizaciones interactivas.
""")
buffer = io.BytesIO()
with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
    data_frame.to_excel(writer, sheet_name="Datos", index=False)
    filtered_df.to_excel(writer, sheet_name="SliceDice", index=False)
    pivot_table.to_excel(writer, sheet_name="Pivot")
    aggregated_data.to_excel(writer, sheet_name=f"Roll_{aggregation_level}", index=False)
st.download_button(
    label="Descargar Excel con Análisis OLAP",
    data=buffer.getvalue(),
    file_name="analisis_ventas_OLAP.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)

st.success("¡Listo! Los datos han sido exportados correctamente. Cargalos en Power BI para crear visualizaciones interactivas.")
