import streamlit as st
import pandas as pd
import os
from dotenv import load_dotenv
from supabase import create_client, Client
from utils.opciones import (
    ASESORES,
    PRODUCTOS,
    ESTADOS_MEXICO,
    TIPOS_ORIGEN_LEADS,
    STATUS_ACTUAL_LEADS,
    TIPO_PROYECTO_LEADS
)
from st_material_table import st_material_table

# =========================
# CONFIG
# =========================
load_dotenv()
url = os.environ.get("SUPABASE_URL")
key = os.environ.get("SUPABASE_KEY")
supabase: Client = create_client(url, key)

st.set_page_config(page_title="Leads", layout="wide")

# =========================
# CARGA LEADS
# =========================
leads_resp = supabase.table("leads").select("*").execute()
df_leads = pd.DataFrame(leads_resp.data)

# =========================
# ALTA LEAD
# =========================
st.write("### Alta de Lead")

with st.container():
    col1, col2, col3 = st.columns(3)

    with col1:
        nombreClienteLead = st.text_input("Nombre del cliente")
        empresaLead = st.text_input("Empresa")
        numTelLead = st.text_input("Teléfono")
        correoLead = st.text_input("Correo")
        cdOrigenLead = st.selectbox("Estado de Origen", ESTADOS_MEXICO)
        tipoOrigenLead = st.selectbox("Tipo de Origen", TIPOS_ORIGEN_LEADS)
        tipoExpoLead = st.text_input("Tipo Expo")

    with col2:
        statusLead = st.selectbox("Status", STATUS_ACTUAL_LEADS)
        productosInteresLead = st.multiselect("Productos de interés", PRODUCTOS)
        tipoProyectoLead = st.selectbox("Tipo de Proyecto", TIPO_PROYECTO_LEADS)
        cdInteresLead = st.selectbox("Estado de Interés", ESTADOS_MEXICO)
        ejecutivoLead = st.selectbox("Ejecutivo", ASESORES)
        fechaContactoLead = st.date_input("Fecha contacto")

    with col3:
        folioCotLead = st.text_input("Folio Cotización")
        folioFactLead = st.text_input("Folio Facturación")
        productoVendidoLead = st.multiselect("Productos Vendidos", PRODUCTOS)
        montoVentaLead = st.number_input("Monto de Venta", min_value=0.0)
        fechaVentaLead = st.date_input("Fecha de Venta")
        seguimientoInicial = st.text_area("Primer seguimiento")

    if st.button("Guardar Lead", type="primary"):
        if not nombreClienteLead or not productosInteresLead:
            st.warning("Nombre y productos de interés son obligatorios")
        else:
            lead_resp = supabase.table("leads").insert({
                "nombreclientelead": nombreClienteLead,
                "empresalead": empresaLead,
                "numtellead": numTelLead,
                "correolead": correoLead.lower(),
                "cdorigenlead": cdOrigenLead,
                "tipoorigenlead": tipoOrigenLead,
                "tipoexpolead": tipoExpoLead,
                "statuslead": statusLead,
                "productointereslead": productosInteresLead,
                "tipoproyectolead": tipoProyectoLead,
                "cdintereslead": cdInteresLead,
                "ejecutivolead": ejecutivoLead,
                "fechacontactolead": fechaContactoLead.isoformat(),
                "foliocotlead": folioCotLead,
                "foliofactlead": folioFactLead,
                "productovendidolead": productoVendidoLead,
                "montoventalead": montoVentaLead,
                "fechaventalead": fechaVentaLead.isoformat()
            }).execute()

            lead_id = int(lead_resp.data[0]["idlead"])

            if seguimientoInicial.strip():
                supabase.table("seguimiento_leads").insert({
                    "leadid": lead_id,
                    "comentarios": seguimientoInicial.strip(),
                    "usuario": ejecutivoLead
                }).execute()

            st.success("Lead creado correctamente")
            st.rerun()

# =========================
# TABLA LEADS
# =========================
st.write("### Leads registrados")

def color_status_lead(valor):
    if pd.isna(valor):
        return ''
    if valor == "Seguimiento":
        color = 'background-color: blue; color: white; font-weight: bold'
    elif valor == "Volver a Contactar":
        color = "background-color: #56CCF2; color: black; font-weight: bold"
    elif valor == "Fin de Prospección":
        color = "background-color: #828282; color: white; font-weight: bold"
    elif valor == "Proyecto Vendido":
        color = "background-color: lightgreen; color: black; font-weight: bold"
    elif valor == "Proyecto en Stand By":
        color = "background-color: #F2C94C; color: black; font-weight: bold"
    elif valor == "Proyecto Cancelado":
        color = "background-color: #EB5757; color: black; font-weight: bold"
    elif valor == "Proveedor":
        color = "background-color: #9B51E0; color: black; font-weight: bold"
    elif valor == "Datos Falsos":
        color = "background-color: #4F4F4F; color: white; font-weight: bold"
    elif valor == "Buscan Empleo":
        color = "background-color: #BDBDBD; color: black; font-weight: bold"
    return color

df_color = df_leads.style.map(color_status_lead, subset=["statuslead"])

event = st.dataframe(
    df_color,
    hide_index=True,
    selection_mode="single-row",
    on_select="rerun",
    column_config={
        "idlead": "ID",
        "statuslead": "Estatus",
        "tipoorigenlead": "Origen",
        "tipoexpolead": "Tipo Expo",
        "nombreclientelead": "Nombre Cliente",
        "empresalead": "Empresa",
        "fechacontactolead": "Fecha Contacto",
        "numtellead": "Teléfono",
        "correolead": "Correo",
        "cdorigenlead": "Estado Origen",
        "cdintereslead": "Estado Interes",
        "productointereslead": "Productos Interes",
        "tipoproyectolead": "Tipo Proyecto",
        "ejecutivolead": "Ejecutivo Asignado",
        "foliocotlead": "Folio de Cotización",
        "foliofactlead": "Folio de Facturación",
        "productovendidolead": "Productos Vendidos",
        "fechaventalead": "Fecha de Venta",
        "montoventalead": "Monto de Venta"
    },
)

# =========================
# EDICIÓN + SEGUIMIENTO
# =========================
if event.selection.rows:
    idx = event.selection.rows[0]
    lead = df_leads.iloc[idx].to_dict()
    lead["idlead"] = int(lead["idlead"])

    st.success(f"Lead seleccionado: {lead['nombreclientelead']}")

    seg_resp = (
        supabase.table("seguimiento_leads")
        .select("comentarios, creacion, usuario")
        .eq("leadid", lead["idlead"])
        .order("creacion", desc=True)
        .execute()
    )

    df_seg = pd.DataFrame(seg_resp.data)

    with st.expander("Historial de seguimiento", expanded=True):
        if not df_seg.empty:
            st.dataframe(df_seg, hide_index=True)
        else:
            st.info("Sin seguimiento")
            
    @st.dialog("Información de Lead")
    def ver_detalles_lead(registro):
        st.write(f'## **Detalles de Lead**')
        nombre_cliente_lead = st.write(f'**Nombre:** {registro["nombreclientelead"]}')
        empresa_lead = st.write(f'**Empresa:** {registro["empresalead"]}')
        num_tel_lead = st.write(f'**Teléfono:** {registro["numtellead"]}')
        correo_lead = st.write(f'**Correo:** {registro["correolead"]}')
        cd_origen_lead = st.write(f'**Estado de Origen:** {registro["cdorigenlead"]}')
        
    @st.dialog("Editar Lead")
    def editar_lead(registro):
        nombreClienteLead = st.text_input("Nombre del cliente", registro["nombreclientelead"])
        empresaLead = st.text_input("Empresa", registro["empresalead"])
        numTelLead = st.text_input("Teléfono", registro["numtellead"])
        correoLead = st.text_input("Correo", registro["correolead"])

        cdOrigenLead = st.selectbox("Estado de Origen", ESTADOS_MEXICO, ESTADOS_MEXICO.index(registro["cdorigenlead"]))
        tipoOrigenLead = st.selectbox("Tipo de Origen", TIPOS_ORIGEN_LEADS, TIPOS_ORIGEN_LEADS.index(registro["tipoorigenlead"]))
        tipoExpoLead = st.text_input("Tipo Expo", registro["tipoexpolead"])

        statusLead = st.selectbox("Status", STATUS_ACTUAL_LEADS, STATUS_ACTUAL_LEADS.index(registro["statuslead"]))
        productosInteresLead = st.multiselect("Productos de interés", PRODUCTOS, registro["productointereslead"] or [])
        tipoProyectoLead = st.selectbox("Tipo de Proyecto", TIPO_PROYECTO_LEADS, TIPO_PROYECTO_LEADS.index(registro["tipoproyectolead"]))
        cdInteresLead = st.selectbox("Estado de Interés", ESTADOS_MEXICO, ESTADOS_MEXICO.index(registro["cdintereslead"]))
        ejecutivoLead = st.selectbox("Ejecutivo", ASESORES, ASESORES.index(registro["ejecutivolead"]))

        fechaContactoLead = st.date_input("Fecha contacto", pd.to_datetime(registro["fechacontactolead"]))
        folioCotLead = st.text_input("Folio Cotización", registro["foliocotlead"])
        folioFactLead = st.text_input("Folio Facturación", registro["foliofactlead"])

        productoVendidoLead = st.multiselect("Productos Vendidos", PRODUCTOS, registro["productovendidolead"] or [])
        montoVentaLead = st.number_input("Monto de Venta", min_value=0.0, value=float(registro["montoventalead"] or 0))
        fechaVentaLead = st.date_input(
            "Fecha de Venta",
            pd.to_datetime(registro["fechaventalead"]) if registro["fechaventalead"] else None
        )

        nuevoSeguimiento = st.text_area("Nuevo seguimiento")

        col1, col2 = st.columns(2)

        if col1.button("Guardar cambios", type="primary"):
            supabase.table("leads").update({
                "nombreclientelead": nombreClienteLead,
                "empresalead": empresaLead,
                "numtellead": numTelLead,
                "correolead": correoLead,
                "cdorigenlead": cdOrigenLead,
                "tipoorigenlead": tipoOrigenLead,
                "tipoexpolead": tipoExpoLead,
                "statuslead": statusLead,
                "productointereslead": productosInteresLead,
                "tipoproyectolead": tipoProyectoLead,
                "cdintereslead": cdInteresLead,
                "ejecutivolead": ejecutivoLead,
                "fechacontactolead": fechaContactoLead.isoformat(),
                "foliocotlead": folioCotLead,
                "foliofactlead": folioFactLead,
                "productovendidolead": productoVendidoLead,
                "montoventalead": montoVentaLead,
                "fechaventalead": fechaVentaLead.isoformat() if fechaVentaLead else None
            }).eq("idlead", registro["idlead"]).execute()

            if nuevoSeguimiento.strip():
                supabase.table("seguimiento_leads").insert({
                    "leadid": registro["idlead"],
                    "comentarios": nuevoSeguimiento.strip(),
                    "usuario": ejecutivoLead
                }).execute()

            st.success("Lead actualizado correctamente")
            st.rerun()

        if col2.button("Cancelar"):
            st.rerun()
            
    editar_btn = st.button(":material/edit: Editar", type="primary", key="editar_lead")
    if editar_btn:
        editar_lead(lead)
    
    ver_lead_btn = st.button(":material/visibility: Ver detalles", type="primary", key="ver_lead")
    if ver_lead_btn:
        ver_detalles_lead(lead)

else:
    st.info("Selecciona un lead para ver o editar.")
