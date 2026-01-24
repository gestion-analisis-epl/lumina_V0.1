import streamlit as st
import pandas as pd
import plotly.express as px
import os
from dotenv import load_dotenv
from utils.filtros import mostrar_metricas, filtrar_conn
from supabase import create_client, Client
from numerize.numerize import numerize
from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo
from utils.connection import connection
from utils.opciones import ASESORES
from utils.funciones_dashboard import (calcular_total_proyectos,
                                       distribucion_proyectos_estatus, 
                                       citas_a_lo_largo_tiempo,
                                       distribucion_citas_mes)

url: str = os.environ.get("SUPABASE_URL")
key: str = os.environ.get("SUPABASE_KEY")
supabase: Client = create_client(url, key)

citas_data, prospeccion_data, proyectos_data, leads_data = connection()
df_citas = pd.DataFrame(citas_data)
df_proyectos = pd.DataFrame(proyectos_data)

hoy = datetime.now(tz=ZoneInfo("America/Mexico_City")).date()
fecha_min = date(2020, 1, 1)
fecha_max = date(hoy.year + 5, 12, 31)
valor_inicial = (hoy - timedelta(days=1), hoy)

filtro_rango_fechas = st.selectbox("Selecciona un filtro", ("Ninguno", "Rango de fechas"), key="filtro_rango_fechas_dashboard")
ejecutivo_filtro = st.selectbox("Selecciona un ejecutivo de ventas", ("Todos", *ASESORES), key="ejecutivo_filtro_dashboard")

col1, col2, col3 = st.columns(3)
if filtro_rango_fechas == "Ninguno" and ejecutivo_filtro == "Todos":
    mostrar_metricas()

elif filtro_rango_fechas == "Rango de fechas":
    elegir_fecha = st.date_input(label="Selecciona un rango de fechas", value=valor_inicial, min_value=fecha_min, max_value=fecha_max,
                                    format="DD/MM/YYYY", key="rango_fechas_dashboard")
    if len(elegir_fecha) == 2:
        fecha_inicial = elegir_fecha[0]
        fecha_final = elegir_fecha[1]
        
        citas_response = filtrar_conn("citas", "fecha_cita", fecha_inicial, fecha_final)
        if citas_response is not None and citas_response.data and len(citas_response.data) > 0:
            n_citas = st.metric(label="Citas Totales Agendadas", value=len(citas_response))
        else:
            n_citas = st.metric(label="Citas Totales Agendadas", value=0)
    else: 
        st.info("Selecciona un rango de fechas válido")
    
"""elif ejecutivo_filtro != "Todos":
    total_citas_ejecutivo = supabase.table("citas").select("*").eq("asesor_cita", ejecutivo_filtro).execute()
    n_total_citas_ejecutivo = len(total_citas_ejecutivo.data)
    st.metric(label=f"Citas Totales Agendadas", value=n_total_citas_ejecutivo)"""