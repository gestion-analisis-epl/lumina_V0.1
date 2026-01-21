import streamlit as st
import pandas as pd
import os
from dotenv import load_dotenv
from supabase import create_client, Client
load_dotenv()

def connection():
    url: str = os.environ.get("SUPABASE_URL")
    key: str = os.environ.get("SUPABASE_KEY")
    supabase: Client = create_client(url, key)

    citas_response = supabase.table("citas").select("*").execute()
    citas_data = citas_response.data
    prospeccion_response = supabase.table("prospeccion").select("*").execute()
    prospeccion_data = prospeccion_response.data
    proyectos_response = supabase.table("proyectos").select("*").execute()
    proyectos_data = proyectos_response.data
    leads_response = supabase.table("leads").select("*").execute()
    leads_data = leads_response.data
    
    return citas_data, prospeccion_data, proyectos_data, leads_data