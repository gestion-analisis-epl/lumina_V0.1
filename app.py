import streamlit as st
import pandas as pd
import os
from dotenv import load_dotenv
from supabase import create_client, Client
load_dotenv()

st.set_page_config(page_title="Seguimiento de Asesores", page_icon=":material/home:", layout="wide")

url: str = os.environ.get("SUPABASE_URL")
key: str = os.environ.get("SUPABASE_KEY")
supabase: Client = create_client(url, key)

if not url:
    print("Please set your Supabase URL")
elif not key:
    print("Please set your Supabase KEY")
else:
    print("Supabase connection established")

st.title("Seguimiento de Asesores")

with st.sidebar:
    st.image('img/logo lumina blanco.png', width=200)
    st.write("## :material/lightbulb_2: Lúmina CRM")
    
dashboard_page = st.Page(page='pages/dashboard.py', title='Dashboard', icon=':material/bar_chart:')
citas_page = st.Page(page='pages/citas.py', title='Citas', icon=':material/calendar_month:')
prospeccion_page = st.Page(page='pages/prospeccion.py', title='Prospeccion', icon=':material/eyeglasses_2:')
proyectos_page = st.Page(page='pages/proyectos.py', title='Proyectos', icon=':material/attach_money:')
leads_page = st.Page(page='pages/leads.py', title='Leads', icon=':material/face:')

pg = st.navigation(pages=[dashboard_page, citas_page, prospeccion_page, proyectos_page, leads_page])
pg.run()