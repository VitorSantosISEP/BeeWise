import streamlit as st
import sqlite3
import hashlib
from pathlib import Path

# Configuração da página
st.set_page_config(
    page_title="BeeWise - Login",
    page_icon="🐝",
    layout="centered",
    initial_sidebar_state='collapsed'
)

# Caminho do banco de dados
DB_PATH = Path(__file__).parent.parent / "database" / "beewise.db"

def hash_password(password: str) -> str:
    """Hash da password"""
    return hashlib.sha256(password.encode()).hexdigest()

def get_user(email: str):
    """Obtém utilizador pelo email"""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
    user = cursor.fetchone()
    conn.close()
    return user

def verificar_credenciais(email: str, password: str):
    """Verifica se as credenciais estão corretas"""
    user = get_user(email)
    if user and user['password_hash'] == hash_password(password):
        return user
    return None


# Design
st.markdown("""
    <style>
    .logo-container {
        text-align: center;
        font-size: 3em;
        margin-bottom: 2rem;
    }
    .title-container {
        text-align: center;
        margin-bottom: 2rem;
    }
    </style>
""", unsafe_allow_html=True)

# Esconde completamente o botão de abrir sidebar
hide_sidebar_style = """
    <style>
        [data-testid="stSidebar"] {display: none;}
        [data-testid="collapsedControl"] {display: none;}
    </style>
"""
st.markdown(hide_sidebar_style, unsafe_allow_html=True)

# UI de Login
col1, col2, col3 = st.columns([1, 2, 1])

with col2:
    st.markdown('<div class="logo-container"><img src="app/logo.png" alt="Logo da Nome da Empresa" width="150" height="50"></div>', unsafe_allow_html=True)
    st.markdown('<div class="title-container"><h1>BeeWise</h1><p>Plataforma Colaborativa Estudantil</p></div>', unsafe_allow_html=True)
    
    st.divider()
    
    # Abas de Login/Registo
    tab1, tab2 = st.tabs(["Login", "Registo"])
    
    with tab1:
        st.subheader("Entrar na Plataforma")
        
        email = st.text_input("📧 Email", placeholder="seu.email@universidade.pt")
        password = st.text_input("🔐 Palavra-passe", type="password", placeholder="Digite sua senha")
        
        col_login, col_forgot = st.columns([2, 1])
        with col_login:
            if st.button("Login", use_container_width=True):
                if not email or not password:
                    st.error("Por favor, preencha todos os campos")
                else:
                    user = verificar_credenciais(email, password)
                    if user:
                        st.session_state.user_id = user['id']
                        st.session_state.user_nome = user['nome']
                        st.session_state.user_tipo = user['tipo_user']
                        st.session_state.logged_in = True
                        st.success(f"Bem-vindo, {user['nome']}!")
                        #st.rerun()
                        # redirecionar para o dashboard
                        st.switch_page("pages/dashboard.py")
                    else:
                        st.error("Email ou password incorretos")
        
        with col_forgot:
            if st.button("❓ Ajuda"):
                st.info("Entre em contacto com administrador")
    
    with tab2:
        st.subheader("Criar Conta")
        
        nome = st.text_input("👤 Nome Completo", placeholder="João Silva")
        email_reg = st.text_input("📧 Email", placeholder="seu.email@universidade.pt", key="email_reg")
        password_reg = st.text_input("🔐 Palavra-passe", type="password", placeholder="Mínimo 6 caracteres", key="pwd_reg")
        password_confirm = st.text_input("🔐 Confirmar Palavra-passe", type="password", key="pwd_confirm")
        tipo_user = st.selectbox("👨‍🎓 Tipo de Utilizador", ["aluno", "tutor"])
        
        if st.button("Registar", use_container_width=True):
            if not all([nome, email_reg, password_reg, password_confirm]):
                st.error("Por favor, preencha todos os campos")
            elif password_reg != password_confirm:
                st.error("As passwords não coincidem")
            elif len(password_reg) < 6:
                st.error("A password deve ter no mínimo 6 caracteres")
            else:
                try:
                    conn = sqlite3.connect(str(DB_PATH))
                    cursor = conn.cursor()
                    cursor.execute('''
                    INSERT INTO users (email, password_hash, nome, tipo_user)
                    VALUES (?, ?, ?, ?)
                    ''', (email_reg, hash_password(password_reg), nome, tipo_user))
                    conn.commit()
                    conn.close()
                    st.success("✅ Conta criada com sucesso! Faça login para entrar.")
                except sqlite3.IntegrityError:
                    st.error("❌ Este email já está registado")

# Rodapé
st.divider()
col1, col2, col3 = st.columns(3)
with col1:
    st.caption("📱 Versão 1.0")
with col2:
    st.caption("🐝 BeeWise 2025")
with col3:
    st.caption("🔐 Seguro")