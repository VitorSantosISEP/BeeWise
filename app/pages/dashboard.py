import streamlit as st
import sqlite3
from pathlib import Path
from datetime import datetime


st.set_page_config(
    page_title="BeeWise - Dashboard",
    page_icon="🐝",
    layout="wide"
)


DB_PATH = Path(__file__).parent.parent / "database" / "beewise.db"


if "logged_in" not in st.session_state:
    st.error("❌ Por favor, faça login primeiro!")
    st.stop()



with st.sidebar:
    st.markdown(f"### 🐝 BeeWise")
    st.divider()
    

    st.markdown(f"**👤 Utilizador:** {st.session_state.user_nome}")
    st.markdown(f"**🎯 Tipo:** {st.session_state.user_tipo.upper()}")
    st.divider()
    

    st.markdown("### 📋 Menu")
    
    menu_items = {
        "🏠 Dashboard": "dashboard",
        "💬 Fórum": "forum",
        "📚 Biblioteca": "biblioteca",
        "📖 Salas de Estudo": "salas_estudo",
    }
    

    if st.session_state.user_tipo == "tutor":
        menu_items["👨‍🏫 Tutoria"] = "tutoria"
    

    if st.session_state.user_tipo == "admin":
        menu_items["⚙️ Administração"] = "admin"
    
    menu_items["⚙️ Configurações"] = "config"
    
    for label, page in menu_items.items():
        if st.button(label, use_container_width=True):
            st.session_state.current_page = page
            st.rerun()
    
    st.divider()
    
    if st.button("🚪 Logout", use_container_width=True):
        st.session_state.clear()
        st.success("Logout realizado com sucesso!")
        st.rerun()



st.title(f"👋")