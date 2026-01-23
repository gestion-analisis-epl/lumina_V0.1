import streamlit as st
import pandas as pd
import plotly.express as px
from numerize.numerize import numerize
from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo
from utils.connection import connection
from utils.opciones import ASESORES
from utils.funciones_dashboard import (calcular_total_proyectos,
                                       distribucion_proyectos_estatus, 
                                       citas_a_lo_largo_tiempo,
                                       distribucion_citas_mes)

citas_data, prospeccion_data, proyectos_data, leads_data = connection()
df_citas = pd.DataFrame(citas_data)
df_proyectos = pd.DataFrame(proyectos_data)

hoy = datetime.now(tz=ZoneInfo("America/Mexico_City")).date()
fecha_min = date(2020, 1, 1)
fecha_max = date(hoy.year + 5, 12, 31)
valor_inicial = (hoy - timedelta(days=1), hoy)

ejecutivo_filtro = st.selectbox("Selecciona un ejecutivo de ventas", ASESORES, index=0, key="ejecutivo_filtro_dashboard")
elegir_fecha = st.date_input(label="Selecciona un rango de fechas", value=valor_inicial, min_value=fecha_min, max_value=fecha_max,
                             format="DD/MM/YYYY", key="rango_fechas_dashboard")

col1, col2, col3 = st.columns(3)
with col1:
    n_total_citas = len(citas_data)
    st.metric(label="Citas Totales Agendadas", value=n_total_citas)

with col2:
    n_total_prospectos = len(prospeccion_data)
    st.metric(label="Prospectos Totales", value=n_total_prospectos)
with col3:
    n_total_proyectos = len(proyectos_data)
    st.metric(label="Proyectos Totales", value=n_total_proyectos)

col4, col5, col6, col7 = st.columns(4)
with col4:
    total_proyectos = df_proyectos["totalproy"].sum()
    total_proyectos_comp = numerize(total_proyectos)
    st.metric(label="Total de Proyectos", value=f"${total_proyectos_comp}")
with col5:
    calcular_total_proyectos(df_proyectos, "statusproy", "Proceso", "totalproy")
with col6:
    calcular_total_proyectos(df_proyectos, "statusproy", "Vendido", "totalproy")
with col7:
    calcular_total_proyectos(df_proyectos, "statusproy", "Perdido", "totalproy")

st.write("### Distribución de Proyectos por Estatus")   
col8, col9 = st.columns([2, 3])
with col8:
    distribucion_proyectos_estatus(df_proyectos, "statusproy")
with col9:
    table = df_proyectos.groupby("statusproy")["totalproy"].agg(["count", "sum"]).reset_index().sort_values("count", ascending=False)
    table = table.style.format({"sum": "${:,.2f}"})
    st.dataframe(table, hide_index=True, column_config={"statusproy": "Estatus", "count": "Cantidad", "sum": "Total"})
    
with st.container():
    st.write("### Citas Totales a lo largo del tiempo")
    citas_a_lo_largo_tiempo(df_citas, "fecha_cita")
    distribucion_citas_mes(df_citas, "fecha_cita")