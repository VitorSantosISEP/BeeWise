import streamlit as st
import sqlite3
import os
from datetime import datetime

# ==============================================================================
# 1. CONFIGURAÇÃO DA PÁGINA
# ==============================================================================
st.set_page_config(
    page_title="Salas de Estudo | BeeWise",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==============================================================================
# 2. GESTÃO DO TEMA E CORES
# ==============================================================================
if 'tema_escuro' not in st.session_state:
    st.session_state.tema_escuro = False

def get_colors():
    if st.session_state.tema_escuro:
        # --- PALETA MODO ESCURO (Castanho) ---
        return {
            "bg_page": "#654723",
            "bg_sidebar": "#E7B11C",
            "bg_component": "#8A6F4E",
            "text": "#FFFFFF",
            "border": "#3E2723",
            "hover": "#5D4037",
            "accent": "#FFD700",
            "placeholder": "#E0E0E0"
        }
    else:
        # --- PALETA MODO CLARO ---
        return {
            "bg_page": "#FFFFEB",
            "bg_sidebar": "#FFD21D",
            "bg_component": "#FFFFFF",
            "text": "#000000",
            "border": "#000000",
            "hover": "#FFF8DC",
            "accent": "#000000",
            "placeholder": "#555555"
        }

cols = get_colors()

# ==============================================================================
# 3. CSS COMPLETO
# ==============================================================================
st.markdown(f"""
<style>
    /* 1. GERAL */
    .stApp {{ background-color: {cols['bg_page']} !important; color: {cols['text']} !important; }}
    section[data-testid="stSidebar"] {{ background-color: {cols['bg_sidebar']} !important; border-right: 1px solid {cols['border']} !important; }}
    section[data-testid="stSidebar"] * {{ color: {cols['text']} !important; }}
    
    /* 2. REMOÇÃO DE BORDAS DOS WRAPPERS */
    .stTextInput, .stSelectbox, .stMultiSelect, .stTextArea {{ border: none !important; box-shadow: none !important; }}
    .stTextInput > div, .stSelectbox > div, .stMultiSelect > div, .stTextArea > div {{ background-color: transparent !important; border: none !important; box-shadow: none !important; }}
    
    /* 3. ESTILO UNIFICADO PARA TODAS AS CAIXAS */
    div[data-baseweb="input"], 
    div[data-baseweb="select"] > div, 
    div[data-baseweb="base-input"] {{
        background-color: {cols['bg_component']} !important;
        border: 0.5px solid {cols['border']} !important;
        border-radius: 8px !important;
        color: {cols['text']} !important;
        box-shadow: none !important;
        min-height: 45px !important;
        height: 45px !important;
        display: flex !important;
        align-items: center !important;
        margin: 0px !important;
        box-sizing: border-box !important;
    }}
    
    /* Área de texto */
    .stTextArea textarea {{
        background-color: {cols['bg_component']} !important;
        border: 1px solid {cols['border']} !important;
        border-radius: 8px !important;
        color: {cols['text']} !important;
        box-shadow: none !important;
        margin: 0px !important;
        box-sizing: border-box !important;
    }}

    /* 4. LIMPEZA DO INPUT DE TEXTO */
    input[type="text"] {{
        background-color: transparent !important;
        border: 0px solid transparent !important;
        box-shadow: none !important;
        outline: none !important;
        color: {cols['text']} !important;
        padding-left: 10px !important;
        height: 100% !important;
        margin: 0 !important;
    }}

    /* 5. PLACEHOLDERS E ÍCONES */
    ::placeholder, div[data-baseweb="select"] span[aria-label="No options to select"] {{
        color: {cols['placeholder']} !important;
        opacity: 0.8 !important;
        -webkit-text-fill-color: {cols['placeholder']} !important;
    }}
    div[data-baseweb="select"] div {{ color: {cols['text']} !important; line-height: normal !important; }}
    div[data-baseweb="select"] svg {{ fill: {cols['text']} !important; }}

    /* 6. MENUS FLUTUANTES */
    div[data-baseweb="popover"], ul[data-baseweb="menu"] {{
        background-color: {cols['bg_component']} !important;
        border: 1px solid {cols['border']} !important;
        border-radius: 8px !important;
    }}
    li[data-baseweb="option"] {{
        background-color: {cols['bg_component']} !important;
        color: {cols['text']} !important;
    }}
    li[data-baseweb="option"]:hover {{
        background-color: {cols['hover']} !important;
        cursor: pointer;
    }}

    /* 7. BOTÕES */
    button {{
        background-color: {cols['bg_component']} !important;
        color: {cols['text']} !important;
        border: 1px solid {cols['border']} !important;
        border-radius: 8px !important;
        min-height: 45px !important;
        box-shadow: none !important;
        margin: 0 1px !important;
    }}
    button:hover {{
        border-color: #FFD700 !important;
        color: #FFD700 !important;
    }}

    /* 8. CARTÕES */
    div.css-card {{
        background-color: {cols['bg_component']};
        border: 1px solid {cols['border']};
        padding: 15px;
        margin-bottom: 10px;
        border-radius: 8px;
    }}
    h1, h2, h3, h4, p, label {{ color: {cols['text']} !important; }}
    
    /* 9. ABAS/TABS */
    div[data-baseweb="tab-list"] {{
        background-color: transparent !important;
    }}
    button[data-baseweb="tab"] {{
        background-color: transparent !important;
        border: none !important;
        color: {cols['text']} !important;
    }}
</style>
""", unsafe_allow_html=True)

# ==============================================================================
# 4. FUNÇÕES DE BANCO DE DADOS (SQLite)
# ==============================================================================

DISCIPLINAS = [
    "Outro",
    "Algebra Linear e Geometria Analítica",
    "Agoritmia e Programação Orientada a Objetos",
    "Competências Pessoais e Métodos do Trabalho",
    "Inglês Técnico",
    "Laboratório Projeto I",
    "Tecnologias, Sistemas e Redes Informáticas"
]

def get_db_path():
    current_dir = os.path.dirname(os.path.abspath(__file__)) 
    project_root = os.path.dirname(os.path.dirname(current_dir)) 
    return os.path.join(project_root, 'database', 'beewise.db')

def get_connection():
    return sqlite3.connect(get_db_path())

def init_study_rooms_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    # --- CORREÇÃO DO ERRO ---
    # 1. Cria a tabela users se não existir (para o JOIN funcionar)
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT,
        password TEXT,
        type TEXT
    )''')

    # 2. Tabelas do Módulo de Salas
    cursor.execute('''CREATE TABLE IF NOT EXISTS study_rooms (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        course TEXT NOT NULL,
        description TEXT,
        owner_id INTEGER NOT NULL,
        created_at TEXT NOT NULL
    )''')
    
    cursor.execute('''CREATE TABLE IF NOT EXISTS study_room_members (
        room_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        role TEXT NOT NULL,
        PRIMARY KEY (room_id, user_id)
    )''')
    
    cursor.execute('''CREATE TABLE IF NOT EXISTS study_room_messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        room_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        message TEXT NOT NULL,
        created_at TEXT NOT NULL
    )''')
    
    # 3. Cria utilizador de teste se a tabela estiver vazia (Evita erro de chave estrangeira)
    cursor.execute("SELECT count(*) FROM users")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO users (id, name, email, type) VALUES (?, ?, ?, ?)", 
                       (1, "Tester", "tester@beewise.pt", "admin"))
    
    conn.commit()
    conn.close()

def create_study_room(name, course, description, owner_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        created_at = datetime.now().isoformat()
        cursor.execute('INSERT INTO study_rooms (name, course, description, owner_id, created_at) VALUES (?, ?, ?, ?, ?)', 
                       (name, course, description, owner_id, created_at))
        room_id = cursor.lastrowid
        cursor.execute('INSERT INTO study_room_members (room_id, user_id, role) VALUES (?, ?, ?)', (room_id, owner_id, 'owner'))
        conn.commit()
        return True
    except:
        return False
    finally:
        conn.close()

def get_user_rooms(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT r.id, r.name, r.course, r.description 
        FROM study_rooms r
        JOIN study_room_members m ON r.id = m.room_id
        WHERE m.user_id = ? ORDER BY r.created_at DESC
    ''', (user_id,))
    rooms = cursor.fetchall()
    conn.close()
    return rooms

def get_room_messages(room_id):
    conn = get_connection()
    cursor = conn.cursor()
    # Este JOIN agora funcionará porque a tabela users foi criada
    cursor.execute('''
        SELECT u.name, m.message, m.created_at
        FROM study_room_messages m
        JOIN users u ON m.user_id = u.id
        WHERE m.room_id = ? ORDER BY m.created_at ASC
    ''', (room_id,))
    return cursor.fetchall()

def add_message(room_id, user_id, message):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO study_room_messages (room_id, user_id, message, created_at) VALUES (?, ?, ?, ?)',
                   (room_id, user_id, message, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def add_member_by_email(room_id, email, role):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT id FROM users WHERE email = ?', (email,))
    user = cursor.fetchone()
    if not user:
        conn.close()
        return False, "E-mail não encontrado na plataforma."
    try:
        cursor.execute('INSERT INTO study_room_members (room_id, user_id, role) VALUES (?, ?, ?)', (room_id, user[0], role))
        conn.commit()
        conn.close()
        return True, "Membro adicionado com sucesso!"
    except:
        conn.close()
        return False, "Utilizador já pertence a esta sala."

# ==============================================================================
# 5. BARRA LATERAL (Sidebar)
# ==============================================================================
# Chama a inicialização corrigida aqui
init_study_rooms_db()

with st.sidebar:
    st.title("BeeWise")
    st.write("---")
    
    texto_botao = "Modo Escuro" if not st.session_state.tema_escuro else "Modo Claro"
    if st.button(texto_botao):
        st.session_state.tema_escuro = not st.session_state.tema_escuro
        st.rerun()
    
    st.write("---")
    
    if "user_id" not in st.session_state:
        st.warning("Modo de Teste (Sem login)")
        st.session_state["user_id"] = 1
        st.session_state["user_name"] = "Tester"
        
    st.write(f"Olá, **{st.session_state.get('user_name')}**!")

# ==============================================================================
# 6. PÁGINA PRINCIPAL
# ==============================================================================
st.title("Salas de Estudo Colaborativo")
st.markdown("---")

col_left, col_right = st.columns([1, 2])

# --- COLUNA DA ESQUERDA: LISTA E CRIAÇÃO ---
with col_left:
    
    st.subheader("Criar Nova Sala")
    
    with st.form("create_room_form"):
        new_name = st.text_input("Nome da Sala *", placeholder="Ex: Estudo para Exame")
        new_course = st.selectbox("Disciplina", DISCIPLINAS)
        new_desc = st.text_input("Descrição (Opcional)")
        
        btn_create = st.form_submit_button("Criar Sala")
        if btn_create:
            if new_name:
                create_study_room(new_name, new_course, new_desc, st.session_state["user_id"])
                st.success("Sala criada!")
                st.rerun()
            else:
                st.error("O nome é obrigatório.")

    st.write("")
    st.subheader("Minhas Salas")
    
    my_rooms = get_user_rooms(st.session_state["user_id"])
    
    if not my_rooms:
        st.info("Você ainda não participa de nenhuma sala.")
    else:
        for r_id, r_name, r_course, r_desc in my_rooms:
            if st.button(f"Entrar: {r_name}", key=f"btn_{r_id}", use_container_width=True):
                st.session_state["selected_room_id"] = r_id
                st.rerun()
            
            st.markdown(f"""
            <div class="css-card" style="margin-top: -12px; padding: 10px;">
                <h4 style="margin:0;">{r_name}</h4>
                <p style="margin:0; font-size:0.9em;"><b>{r_course}</b></p>
                <small style="opacity:0.8;">{r_desc if r_desc else "Sem descrição"}</small>
            </div>
            """, unsafe_allow_html=True)

# --- COLUNA DA DIREITA: CHAT E MEMBROS ---
with col_right:
    if "selected_room_id" not in st.session_state or not st.session_state["selected_room_id"]:
        st.info("👈 Selecione uma sala na esquerda para abrir o chat.")
    else:
        room_id = st.session_state["selected_room_id"]
        
        tab_chat, tab_members = st.tabs(["💬 Chat da Sala", "👥 Membros"])
        
        # --- ABA CHAT ---
        with tab_chat:
            messages = get_room_messages(room_id)
            
            chat_container = st.container(height=450)
            with chat_container:
                if not messages:
                    st.markdown(f"<div style='text-align:center; color:{cols['placeholder']}'>Sem mensagens ainda. Diga olá! 👋</div>", unsafe_allow_html=True)
                
                for author, msg, date in messages:
                    dt_obj = datetime.fromisoformat(date)
                    time_str = dt_obj.strftime("%H:%M")
                    day_str = dt_obj.strftime("%d/%m")
                    
                    st.markdown(f"""
                    <div style="
                        background-color: {cols['bg_component']}; 
                        border: 1px solid {cols['border']}; 
                        border-radius: 12px; 
                        padding: 10px; 
                        margin-bottom: 8px;
                        width: fit-content;
                        max-width: 80%;">
                        <div style="font-weight:bold; font-size:0.85em; color:{cols['accent']}; margin-bottom:2px;">
                            {author} <span style="color:{cols['placeholder']}; font-weight:normal;">• {day_str} às {time_str}</span>
                        </div>
                        <div style="color:{cols['text']};">
                            {msg}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
            
            with st.form("chat_input_form", clear_on_submit=True):
                c1, c2 = st.columns([6, 1])
                with c1:
                    new_msg = st.text_input("Escreva sua mensagem...", placeholder="Digite aqui...", label_visibility="collapsed")
                with c2:
                    sent = st.form_submit_button("➤")
                
                if sent and new_msg.strip():
                    add_message(room_id, st.session_state["user_id"], new_msg)
                    st.rerun()

        # --- ABA MEMBROS ---
        with tab_members:
            st.subheader("Gerir Participantes")
            
            c_email, c_role, c_add = st.columns([3, 2, 1])
            with c_email:
                email_to_add = st.text_input("E-mail do Aluno/Tutor")
            with c_role:
                role_to_add = st.selectbox("Função", ["member", "tutor"])
            with c_add:
                st.write("") 
                if st.button("Adicionar"):
                    if email_to_add:
                        success, txt = add_member_by_email(room_id, email_to_add, role_to_add)
                        if success: st.success(txt)
                        else: st.error(txt)
                    else:
                        st.warning("Insira um e-mail.")
            
            st.divider()
            st.info("Lista de membros em breve.")