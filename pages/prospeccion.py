import streamlit as st
import pandas as pd
import os
from dotenv import load_dotenv
from supabase import create_client, Client
from utils.opciones import ASESORES, TIPO_PROS

# Configuración Supabase
# =========================
load_dotenv()

url: str = os.environ.get("SUPABASE_URL")
key: str = os.environ.get("SUPABASE_KEY")
supabase: Client = create_client(url, key)

# Carga de datos
# =========================
response = supabase.table("prospeccion").select("*").execute()
df = pd.DataFrame(response.data)

# Formulario Alta de Prospectos
# =============================

with st.container():
    st.write("### Formulario de Prospecciones")

    asesorPros = st.selectbox("Asesor", ASESORES, index=1)
    fechaPros = st.date_input("Fecha de Prospeccion")
    nombrePros = st.text_input(label="Nombre del Prospecto", placeholder="Introduce el nombre de tu prospecto.")
    tipoPros = st.selectbox(label="Tipo de Prospeccion", options=TIPO_PROS)
    accionPros = st.text_area(label="Acción", placeholder="Introduce la acción.")
    
    guardarPros = st.button("Guardar Prospecto", icon=":material/save:", key="guardarPros")
    
    if guardarPros:
        nombrePros.strip()
        if not nombrePros:
            st.warning("Por favor, introduce el nombre del prospecto.")
        else:
            try:
                supabase.table("prospeccion").insert(
                    {
                        "asesorpros": asesorPros.strip(),
                        "fechapros": fechaPros.isoformat(),
                        "nombrepros": nombrePros.strip().title(),
                        "tipopros": tipoPros.strip(),
                        "accionpros": accionPros.strip().title(),
                    }
                ).execute()

                st.success("Prospecto guardado correctamente")
                st.rerun()

            except Exception as e:
                st.error(e)
                
# Tabla de Prospectos
# =========================
st.write("### Información de Prospectos")

event = st.dataframe(
    df,
    hide_index=True,
    selection_mode="single-row",
    on_select="rerun",
    column_config={
        "idpros": "ID",
        "asesorpros": "Asesor",
        "fechapros": "Fecha",
        "nombrepros": "Nombre",
        "tipopros": "Tipo",
        "accionpros": "Acción"
    }
)

# Edición de Registros
# =========================
if event.selection.rows:
    fila_idx = event.selection.rows[0]
    registro_seleccionado = df.iloc[fila_idx]
    
    st.success(f'Prospecto seleccionado: {registro_seleccionado["nombrepros"]} con {registro_seleccionado["asesorpros"]}')
    
    @st.dialog("Editar Prospecto")
    def actualizar_proyecto(registro):
        st.write(f'**Editando:** {registro["asesorpros"]} - {registro["nombrepros"]}')

        asesorPros = st.selectbox("Asesor", ASESORES, index=ASESORES.index(registro["asesorpros"]),)
        fechaPros = st.date_input("Fecha de Prospeccion", value=pd.to_datetime(registro["fechapros"]))
        nombrePros = st.text_input("Nombre del Prospecto", value=registro["nombrepros"])
        tipoPros = st.selectbox("Tipo de Prospeccion", TIPO_PROS, index=TIPO_PROS.index(registro["tipopros"]))
        accionPros = st.text_area("Acción", value=registro["accionpros"])
        
        guardar = st.button("Guardar cambios", icon=":material/save:")
        cancelar = st.button("Cancelar", icon=":material/cancel:")

        if guardar:
            try:
                supabase.table("prospeccion").update({
                    "asesorpros": asesorPros,
                    "fechapros": fechaPros.isoformat(),
                    "nombrepros": nombrePros,
                    "tipopros": tipoPros,
                    "accionpros": accionPros
                }).eq("idpros", registro["idpros"]).execute()

                st.success("Prospecto actualizado")
                st.rerun()

            except Exception as e:
                st.error(e)

        if cancelar:
            st.rerun()
            
    editar_btn = st.button(":material/edit: Editar registro seleccionado", type="primary", key="editar_prospecto")
    if editar_btn:
        actualizar_proyecto(registro_seleccionado)
        
    @st.dialog("Eliminar Prospecto")
    def eliminar_prospecto(registro):
        st.write(f'¿Estás seguro de eliminar el prospecto {registro["nombrepros"]} con {registro["asesorpros"]}?')
        confirmar = st.button("Sí, eliminar", type="primary")
        cancelar = st.button("Cancelar")

        if confirmar:
            try:
                supabase.table("prospeccion").delete().eq("idpros", registro["idpros"]).execute()
                st.success("Prospecto eliminado correctamente")
                st.rerun()
            except Exception as e:
                st.error(e)

        if cancelar:
            st.rerun()
    
    eliminar_btn = st.button(":material/delete: Eliminar registro seleccionado", type="primary", key="eliminar_prospecto")
    if eliminar_btn:
        eliminar_prospecto(registro_seleccionado)

else:
    st.info("Selecciona un prospecto de la tabla para editarlo.")