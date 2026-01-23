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
    fig = fig.update_layout(legend=dict(yanchor="top", y=1.2, xanchor="left", x=0.01))
    st.plotly_chart(fig)
    
def citas_a_lo_largo_tiempo(df, nombre_columna):
    df[nombre_columna] = pd.to_datetime(df[nombre_columna])
    df["Mes"] = df[nombre_columna].dt.to_period("M").dt.to_timestamp()
    df_mod = (df.groupby("Mes").size().reset_index(name="Cantidad").sort_values("Mes"))
    fig = px.area(df_mod, x="Mes", y="Cantidad", markers=True)
    st.plotly_chart(fig)

def distribucion_citas_mes(df, nombre_columna):
    df[nombre_columna] = pd.to_datetime(df[nombre_columna])
    df["Mes_numero"] = df[nombre_columna].dt.month
    df["Año"] = df[nombre_columna].dt.year
    df["Mes_nombre"] = df[nombre_columna].dt.month_name()
    
    df_mod = (df.assign(Mes=df[nombre_columna].dt.month, Año=df[nombre_columna].dt.year)
              .groupby(["Año", "Mes"])
              .size()
              .reset_index(name="Totales")
              .sort_values(["Año", "Mes"]))
    
    # Crear etiquetas en español
    meses_es = {1: "Enero", 2: "Febrero", 3: "Marzo", 4: "Abril", 5: "Mayo", 6: "Junio",
                     7: "Julio", 8: "Agosto", 9: "Septiembre", 10: "Octubre", 11: "Noviembre", 12: "Diciembre"}
    df_mod["Mes_etiqueta"] = (df_mod["Mes"].map(meses_es))
    
    st.dataframe(df_mod[["Mes_etiqueta", "Año", "Totales"]], 
                 hide_index=True, column_config={"Mes_etiqueta": "Mes", "Año": "Año", "Totales": "Total de Citas"})
    
    #df_pivot = df_mod.pivot(index="Mes_etiqueta", columns="Año")["Totales"].fillna(0)
    #fig = px.imshow(df_pivot, x=df_pivot.columns, y=df_pivot.index, text_auto=True)
    #st.plotly_chart(fig)