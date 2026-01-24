import streamlit as st
import pandas as pd
import os
from dotenv import load_dotenv
from supabase import create_client, Client
from utils.opciones import ASESORES, PRODUCTOS

# Configuración Supabase
#============================
load_dotenv()

url: str = os.environ.get("SUPABASE_URL")
key: str = os.environ.get("SUPABASE_KEY")
supabase: Client = create_client(url, key)

# Carga de datos
#=========================
response = supabase.table("citas").select("*").execute()
df = pd.DataFrame(response.data)

# Formulario Alta de Citas
# =========================
with st.container(key="formulario_citas"):
    st.write("### Formulario de Citas")

    asesorCita = st.selectbox("Asesor", ASESORES)
    fechaCita = st.date_input("Fecha de Cita")
    ultimoContacto = st.date_input("Último Contacto")
    nombreCliente = st.text_input("Prospecto", placeholder="Introduce el nombre del prospecto")
    giroCliente = st.text_input("Giro", placeholder="Introduce el giro del prospecto")
    accionCita = st.text_area("Acción a seguir", placeholder="Escribe la acción a realizar")

    guardarCita = st.button("Guardar Cita", icon=":material/save:", key="guardarCita")

    if guardarCita:
        if not all([nombreCliente, giroCliente]):
            st.warning("Por favor, introduce el nombre y el giro del prospecto")
        else:
            try:
                supabase.table("citas").insert(
                    {
                        "asesor_cita": asesorCita.strip(),
                        "fecha_cita": fechaCita.isoformat(),
                        "ultimo_contacto_cita": ultimoContacto.isoformat(),
                        "cliente_cita": nombreCliente.strip().title(),
                        "giro_cliente_cita": giroCliente.strip().title(),
                        "accion_cita": accionCita.strip().title(),
                    }
                ).execute()

                st.success("Cita guardada correctamente")
                st.rerun()

            except Exception as e:
                st.error(e)

# =========================
# Tabla de Citas
# =========================
st.write("### Información de Citas Programadas")

def color_contacto(valor):
    if pd.isna(valor):
        return ''
    
    fecha = pd.to_datetime(valor)
    dias = (pd.Timestamp.now() - fecha).days
    
    if dias <= 7:
        color = 'background-color: lightgreen; color: black; font-weight: bold'
    if dias > 7 and dias <= 30:
        color = "background-color: orange; color: black; font-weight: bold"
    else:
        color = "background-color: red; color: white; font-weight: bold;"
        
    return color

df_color = df.style.map(color_contacto, subset=["ultimo_contacto_cita"])

event = st.dataframe(
    df_color,
    hide_index=True,
    selection_mode="single-row",
    on_select="rerun",
    column_config={
        "id_cita": "ID",
        "asesor_cita": "Asesor",
        "fecha_cita": "Fecha",
        "ultimo_contacto_cita": "Último Contacto",
        "cliente_cita": "Prospecto",
        "giro_cliente_cita": "Giro",
        "accion_cita": "Acción"
    }
)

# =========================
# Edición de Registro
# =========================
if event.selection.rows:
    fila_idx = event.selection.rows[0]
    registro_seleccionado = df.iloc[fila_idx]

    st.success(f'Cita seleccionada: {registro_seleccionado["cliente_cita"]} con {registro_seleccionado["asesor_cita"]} en {registro_seleccionado["fecha_cita"]}')

    @st.dialog("Editar Cita")
    def actualizar_cita(registro):
        st.write(f'**Editando:** {registro["asesor_cita"]} - {registro["cliente_cita"]}')
        asesorCita = st.selectbox("Asesor", ASESORES, index=1,)
        fechaCita = st.date_input("Fecha de Cita", value=pd.to_datetime(registro["fecha_cita"]))
        ultimoContacto = st.date_input("Último Contacto", value=pd.to_datetime(registro["ultimo_contacto_cita"]))
        nombreCliente = st.text_input("Prospecto", value=registro["cliente_cita"])
        giroCliente = st.text_input("Giro", value=registro["giro_cliente_cita"])
        accionCita = st.text_area("Acción a seguir", value=registro["accion_cita"])
        guardar = st.button("Guardar cambios", icon=":material/save:")
        cancelar = st.button("Cancelar", icon=":material/cancel:")

        if guardar:
            if not all([nombreCliente, giroCliente]):
                st.warning("Nombre y giro son obligatorios.")
            else:
                try:
                    supabase.table("citas").update(
                        {
                            "asesor_cita": asesorCita.strip(),
                            "fecha_cita": fechaCita.isoformat(),
                            "ultimo_contacto_cita": ultimoContacto.isoformat(),
                            "cliente_cita": nombreCliente.strip().title(),
                            "giro_cliente_cita": giroCliente.strip().title(),
                            "accion_cita": accionCita.strip().title(),
                        }
                    ).eq("id_cita", registro["id_cita"]).execute()

                    st.success("Cita actualizada correctamente")
                    st.rerun()

                except Exception as e:
                    st.error(e)

        if cancelar:
            st.rerun()
            
    editar_btn = st.button(":material/edit: Editar", type="primary", key="editar_cita")
    if editar_btn:
        actualizar_cita(registro_seleccionado)
            
    @st.dialog("Eliminar Cita")
    def eliminar_cita(registro):
        st.write(f'¿Estás seguro de eliminar la cita de {registro["cliente_cita"]} con {registro["asesor_cita"]}?')
        confirmar = st.button("Sí, eliminar", type="primary")
        cancelar = st.button("Cancelar")

        if confirmar:
            try:
                supabase.table("citas").delete().eq("id_cita", registro["id_cita"]).execute()
                st.success("Cita eliminada correctamente")
                st.rerun()
            except Exception as e:
                st.error(e)

        if cancelar:
            st.rerun()
            
    eliminar_btn = st.button(":material/delete: Eliminar", type="primary", key="eliminar_cita")
    if eliminar_btn:
        eliminar_cita(registro_seleccionado)

else:
    st.info("Selecciona una cita para editarla.")