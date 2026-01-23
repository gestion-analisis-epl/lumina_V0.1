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
response = supabase.table("proyectos").select("*").execute()
df = pd.DataFrame(response.data)


# Formulario Alta de Proyectos
# =========================
with st.container():
    st.write("### Formulario de Proyectos")

    asesorProy = st.selectbox("Asesor", ASESORES, index=1,)
    cotizacionNum = st.text_input("Número de Cotización", placeholder="Introduce el número de cotización")
    nombreProy = st.text_input("Nombre del Proyecto", placeholder="Introduce el nombre del proyecto")
    clienteProy = st.text_input("Cliente", placeholder="Introduce el nombre del cliente")
    statusProy = st.selectbox("Status", ["Prospecto", "En proceso", "Ganado", "Perdido", "Pausado"])
    totalProy = st.number_input("Total", min_value=0.0, step=0.01, format="%.2f")
    observacionesProy = st.text_area("Observaciones", placeholder="Escribe observaciones del proyecto")

    guardarProy = st.button("Guardar Proyecto", icon=":material/save:", key="guardarProy")

    if guardarProy:
        if not all([nombreProy, clienteProy]):
            st.warning("Por favor, introduce el nombre del proyecto y el cliente")
        else:
            try:
                supabase.table("proy").insert(
                    {
                        "asesorproy": asesorProy.strip(),
                        "cotizacionnum": cotizacionNum.strip(),
                        "nombreproy": nombreProy.strip().title(),
                        "clienteproy": clienteProy.strip().title(),
                        "statusproy": statusProy.strip(),
                        "totalproy": totalProy,
                        "observacionesproy": observacionesProy.strip(),
                    }
                ).execute()

                st.success("Proyecto guardado correctamente")
                st.rerun()

            except Exception as e:
                st.error(e)

# =========================
# Tabla de Proyectos
# =========================
st.write("### Información de Proyectos")

event = st.dataframe(
    df,
    hide_index=True,
    selection_mode="single-row",
    on_select="rerun",
    column_config={
        "idproy": "ID",
        "asesorproy": "Asesor",
        "cotizacionnum": "Cotización",
        "nombreproy": "Proyecto",
        "clienteproy": "Cliente",
        "statusproy": "Status",
        "totalproy": st.column_config.NumberColumn(
            "Total",
            format="$%.2f"
        ),
        "observacionesproy": "Observaciones"
    }
)

# =========================
# Edición de Registro
# =========================
if event.selection.rows:
    fila_idx = event.selection.rows[0]
    registro_seleccionado = df.iloc[fila_idx]

    st.success(f'Proyecto seleccionado: {registro_seleccionado["nombreproy"]} - {registro_seleccionado["clienteproy"]}')

    @st.dialog("Editar Proyecto")
    def actualizar_proy(registro):
        st.write(f'**Editando:** {registro["nombreproy"]} - {registro["clienteproy"]}')

        asesorProy = st.selectbox("Asesor", ASESORES, index=ASESORES.index(registro["asesorproy"]) if registro["asesorproy"] in ASESORES else 0)
        cotizacionNum = st.text_input("Número de Cotización", value=registro["cotizacionnum"] if registro["cotizacionnum"] else "")
        nombreProy = st.text_input("Nombre del Proyecto", value=registro["nombreproy"])
        clienteProy = st.text_input("Cliente", value=registro["clienteproy"])
        statusProy = st.selectbox("Status", ["Prospecto", "En proceso", "Ganado", "Perdido", "Pausado"], 
                                  index=["Prospecto", "En proceso", "Ganado", "Perdido", "Pausado"].index(registro["statusproy"]) if registro["statusproy"] in ["Prospecto", "En proceso", "Ganado", "Perdido", "Pausado"] else 0)
        totalProy = st.number_input("Total", min_value=0.0, step=0.01, format="%.2f", value=float(registro["totalproy"]) if registro["totalproy"] else 0.0)
        observacionesProy = st.text_area("Observaciones", value=registro["observacionesproy"] if registro["observacionesproy"] else "")
        
        guardar = st.button("Guardar cambios", icon=":material/save:")
        cancelar = st.button("Cancelar", icon=":material/cancel:")

        if guardar:
            if not all([nombreProy, clienteProy]):
                st.warning("Nombre del proyecto y cliente son obligatorios.")
            else:
                try:
                    supabase.table("proy").update(
                        {
                            "asesorproy": asesorProy.strip(),
                            "cotizacionnum": cotizacionNum.strip(),
                            "nombreproy": nombreProy.strip().title(),
                            "clienteproy": clienteProy.strip().title(),
                            "statusproy": statusProy.strip(),
                            "totalproy": totalProy,
                            "observacionesproy": observacionesProy.strip(),
                        }
                    ).eq("idproy", registro["idproy"]).execute()

                    st.success("Proyecto actualizado correctamente")
                    st.rerun()

                except Exception as e:
                    st.error(e)

        if cancelar:
            st.rerun()

    editar_btn = st.button(":material/edit: Editar registro seleccionado", type="primary", key="editar_proyecto")
    if editar_btn:
        actualizar_proy(registro_seleccionado)
        
    @st.dialog("Eliminar Proyecto")
    def eliminar_proyecto(registro):
        st.write(f'¿Estás seguro de eliminar el proyecto {registro["nombreproy"]} del cliente {registro["clienteproy"]}?')
        confirmar = st.button("Sí, eliminar", type="primary")
        cancelar = st.button("Cancelar")

        if confirmar:
            try:
                supabase.table("proy").delete().eq("idproy", registro["idproy"]).execute()
                st.success("Proyecto eliminado correctamente")
                st.rerun()

            except Exception as e:
                st.error(e)

        if cancelar:
            st.rerun()
    
    eliminar_btn = st.button(":material/delete: Eliminar registro seleccionado", type="primary", key="eliminar_proyecto")
    if eliminar_btn:
        eliminar_proyecto(registro_seleccionado)

else:
    st.info("Selecciona un proyecto para editarlo.")