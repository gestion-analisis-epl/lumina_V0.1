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
            