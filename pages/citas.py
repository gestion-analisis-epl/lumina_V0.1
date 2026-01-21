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
with st.container():
    st.write("### Formulario de Citas")

    asesorCita = st.selectbox("Asesor", ASESORES, index=1,)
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
                        "asesorcita": asesorCita.strip(),
                        "fechacita": fechaCita.isoformat(),
                        "ultimocontactocita": ultimoContacto.isoformat(),
                        "clientecita": nombreCliente.strip().title(),
                        "giroclientecita": giroCliente.strip().title(),
                        "accioncita": accionCita.strip().title(),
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

event = st.dataframe(
    df,
    hide_index=True,
    selection_mode="single-row",
    on_select="rerun",
    column_config={
        "idcita": "ID",
        "asesorcita": "Asesor",
        "fechacita": "Fecha",
        "ultimocontactocita": "Último Contacto",
        "clientecita": "Prospecto",
        "giroclientecita": "Giro",
        "accioncita": "Acción"
    }
)

# =========================
# Edición de Registro
# =========================
if event.selection.rows:
    fila_idx = event.selection.rows[0]
    registro_seleccionado = df.iloc[fila_idx]

    st.success(f'Cita seleccionada: {registro_seleccionado["clientecita"]} con {registro_seleccionado["asesorcita"]}')

    @st.dialog("Editar Cita")
    def actualizar_cita(registro):
        st.write(f'**Editando:** {registro["asesorcita"]} - {registro["clientecita"]}')

        asesorCita = st.selectbox("Asesor", ASESORES, index=1,)
        fechaCita = st.date_input("Fecha de Cita", value=pd.to_datetime(registro["fechacita"]))
        ultimoContacto = st.date_input("Último Contacto", value=pd.to_datetime(registro["ultimocontactocita"]))
        nombreCliente = st.text_input("Prospecto", value=registro["clientecita"])
        giroCliente = st.text_input("Giro", value=registro["giroclientecita"])
        accionCita = st.text_area("Acción a seguir", value=registro["accioncita"])
        guardar = st.button("Guardar cambios", icon=":material/save:")
        cancelar = st.button("Cancelar", icon=":material/cancel:")

        if guardar:
            if not all([nombreCliente, giroCliente]):
                st.warning("Nombre y giro son obligatorios.")
            else:
                try:
                    supabase.table("citas").update(
                        {
                            "asesorcita": asesorCita.strip(),
                            "fechacita": fechaCita.isoformat(),
                            "ultimocontactocita": ultimoContacto.isoformat(),
                            "clientecita": nombreCliente.strip().title(),
                            "giroclientecita": giroCliente.strip().title(),
                            "accioncita": accionCita.strip().title(),
                        }
                    ).eq("idcita", registro["idcita"]).execute()

                    st.success("Cita actualizada correctamente")
                    st.rerun()

                except Exception as e:
                    st.error(e)

        if cancelar:
            st.rerun()

    if st.button("Editar registro seleccionado", type="primary"):
        actualizar_cita(registro_seleccionado)

else:
    st.info("Selecciona una cita para editarla.")