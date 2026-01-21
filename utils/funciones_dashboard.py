import streamlit as st
import pandas as pd
import plotly.express as px
from numerize.numerize import numerize
from utils.connection import connection

citas_data, prospeccion_data, proyectos_data, leads_data = connection()

def calcular_total_proyectos(df, nombre_columna, valor_filtro, columna_suma):    
    total_proyectos = df[df[nombre_columna] == valor_filtro][columna_suma].sum()
    total_proyectos_comp = numerize(total_proyectos)
    st.metric(label=f"Total de Proyectos en {valor_filtro}", value=f"${total_proyectos_comp}")

def distribucion_proyectos_estatus(df, nombre_columna):
    conteo = df[nombre_columna].value_counts().reset_index()
    conteo.columns = ["Estatus", "Cantidad"]
    fig = px.pie(conteo, values="Cantidad", names="Estatus", hole=0.4)
    st.plotly_chart(fig)
    
def citas_a_lo_largo_tiempo(df, nombre_columna):
    df[nombre_columna] = pd.to_datetime(df[nombre_columna])
    df["Mes"] = df[nombre_columna].dt.to_period("M").dt.to_timestamp()
    conteo = (df.groupby("Mes").size().reset_index(name="Cantidad").sort_values("Mes"))
    fig = px.area(conteo, x="Mes", y="Cantidad", markers=True)
    st.plotly_chart(fig)

def distribucion_citas_mes(df, nombre_columna):
    df[nombre_columna] = pd.to_datetime(df[nombre_columna], errors="coerce")

    df = (
        df.assign(Mes=df[nombre_columna].dt.to_period("M").dt.to_timestamp())
          .groupby("Mes")
          .size()
          .reset_index(name="Cantidad")
          .sort_values("Mes")
    )

    df["Mes_label"] = df["Mes"].dt.strftime("%b %Y")

    df["Mes_label"] = df["Mes_label"].replace({
        # "Jul 2025": "Jul 2025",
        "Aug 2025": "Ago 2025",
        # "Sep 2025": "Sep 2025",
        # "Oct 2025": "Oct 2025",
        # "Nov 2025": "Nov 2025",
        "Dec 2025": "Dic 2025",
        "Jan 2026": "Ene 2026"
    })

    st.dataframe(
        df[["Mes_label", "Cantidad"]],
        hide_index=True,
        column_config={
            "Mes_label": "Mes",
            "Cantidad": "Cantidad"
        }
    )
