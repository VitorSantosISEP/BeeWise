import streamlit as st
import pandas as pd
import os
from datetime import datetime

# ==============================================================================
# 1. CONFIGURAÇÃO DA PÁGINA
# ==============================================================================
st.set_page_config(
    page_title="Plataforma de Estudo",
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
# 3. CSS (AJUSTE FINO DE LARGURA)
# ==============================================================================
st.markdown(f"""
<style>
    /* 1. GERAL */
    .stApp {{
        background-color: {cols['bg_page']} !important;
        color: {cols['text']} !important;
    }}

    section[data-testid="stSidebar"] {{
        background-color: {cols['bg_sidebar']} !important;
        border-right: 1px solid {cols['border']} !important;
    }}
    
    section[data-testid="stSidebar"] * {{
        color: {cols['text']} !important;
    }}

    /* 2. REMOÇÃO DE BORDAS DOS WRAPPERS */
    .stTextInput, .stSelectbox, .stMultiSelect, .stTextArea {{
        border: none !important;
        box-shadow: none !important;
    }}
    
    .stTextInput > div, .stSelectbox > div, .stMultiSelect > div, .stTextArea > div {{
        background-color: transparent !important;
        border: none !important;
        box-shadow: none !important;
    }}

    /* 3. ESTILO UNIFICADO PARA TODAS AS CAIXAS */
    
    div[data-baseweb="input"],          /* Texto */
    div[data-baseweb="select"] > div,   /* Seleção */
    div[data-baseweb="base-input"]      /* Multi-seleção */
    {{
        background-color: {cols['bg_component']} !important;
        border: 0.5px solid {cols['border']} !important; 
        border-radius: 8px !important;
        color: {cols['text']} !important;
        box-shadow: none !important;
        
        /* ALTURA FIXA */
        min-height: 45px !important;
        height: 45px !important;
        
        /* Centralizar conteúdo */
        display: flex !important;
        align-items: center !important;

        /* --- O AJUSTE DE 1 PIXEL ESTÁ AQUI --- */
        /* Adiciona 1px de espaço invisível em cada lado, reduzindo a largura visual */
        margin: 0px !important; 
        /* Garante que o cálculo da largura inclui a borda */
        box-sizing: border-box !important; 
    }}
    
    /* Área de texto */
    .stTextArea textarea {{
        background-color: {cols['bg_component']} !important;
        border: 1px solid {cols['border']} !important; 
        border-radius: 8px !important;
        color: {cols['text']} !important;
        box-shadow: none !important;
        margin: 0px !important; /* Aplica o mesmo ajuste de margem */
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
    ::placeholder, 
    div[data-baseweb="select"] span[aria-label="No options to select"] {{
        color: {cols['placeholder']} !important;
        opacity: 0.8 !important;
        -webkit-text-fill-color: {cols['placeholder']} !important;
    }}
    
    /* Texto dentro dos Selects */
    div[data-baseweb="select"] div {{
        color: {cols['text']} !important;
        line-height: normal !important;
    }}
    
    div[data-baseweb="select"] svg {{ 
        fill: {cols['text']} !important; 
    }}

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
        margin: 0 1px !important; /* Ajuste também nos botões para alinhar */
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
    
    h1, h2, h3, h4, p, label {{
        color: {cols['text']} !important;
    }}
    
    /* File Uploader */
    div[data-testid="stFileUploader"] section {{
        background-color: {cols['bg_component']} !important;
        border: 1px dashed {cols['border']} !important;
        border-radius: 8px !important;
        margin: 0 1px !important;
    }}
    div[data-testid="stFileUploader"] section span {{
        color: {cols['text']} !important;
    }}

</style>
""", unsafe_allow_html=True)

# ==============================================================================
# 4. SISTEMA DE DADOS
# ==============================================================================
PASTA_UPLOADS = 'beewise_uploads'
ARQUIVO_DB = 'biblioteca_metadata.csv'

if not os.path.exists(PASTA_UPLOADS):
    os.makedirs(PASTA_UPLOADS)

def carregar_dados():
    colunas = ["data", "tutor", "disciplina", "tipo", "topico", "nivel", "arquivo", "caminho"]
    if not os.path.exists(ARQUIVO_DB):
        return pd.DataFrame(columns=colunas)
    try:
        df = pd.read_csv(ARQUIVO_DB)
        if not set(colunas).issubset(df.columns):
            return pd.DataFrame(columns=colunas)
        return df
    except:
        return pd.DataFrame(columns=colunas)

def salvar_dados(novo_dado):
    df = carregar_dados()
    novo_df = pd.concat([df, pd.DataFrame([novo_dado])], ignore_index=True)
    novo_df.to_csv(ARQUIVO_DB, index=False)

# ==============================================================================
# 5. BARRA LATERAL
# ==============================================================================
with st.sidebar:
    st.title("BeeWise")
    st.write("---")
    
    texto_botao = "Modo Escuro" if not st.session_state.tema_escuro else "Modo Claro"
    
    if st.button(texto_botao):
        st.session_state.tema_escuro = not st.session_state.tema_escuro
        st.rerun()

    st.write("---")
    
    pagina = st.radio(
        "Navegação", 
        ["Página Inicial","Biblioteca",  "Salas de Estudo", "Tutoria", "Fórum", "Dashboard", "Configurações"]
    )

# ==============================================================================
# 6. PÁGINA PRINCIPAL
# ==============================================================================
if pagina == "Biblioteca":
    st.title("Biblioteca de Materiais")
    st.markdown("---")

    # --- FILTROS ---
    st.subheader("Pesquisa")
    df = carregar_dados()
    
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        termo = st.text_input("Palavra-chave")
    with c2:
        filtro_disc = st.multiselect("Disciplina", df['disciplina'].unique() if not df.empty else [])
    with c3:
        filtro_ano = st.multiselect("Ano", df['nivel'].unique() if not df.empty else [])
    with c4:
        filtro_tipo = st.multiselect("Tipo", df['tipo'].unique() if not df.empty else [])

    st.markdown("---")

    # --- UPLOAD ESTÁTICO ---
    st.subheader("Enviar Novo Material")
    
    with st.form("upload_form", clear_on_submit=True):
        col_a, col_b = st.columns(2)
        with col_a:
            tutor = st.text_input("Nome do Tutor *")
            disciplina = st.selectbox("Disciplina", ["Outro","Algebra Linear e Geometria Analítica", "Agoritmia e Programação Orientada a Objetos", "Competências Pessoais e Métodos do Trabalho", "Inglês Técnico", "Laboratório Projeto I", "Tecnologias, Sistemas e Redes Informáticas"])
            nivel = st.selectbox("Nível", ["1º Ano", "2º Ano", "3º Ano", "Mestrado"])
        with col_b:
            tipo = st.selectbox("Tipo de Ficheiro", ["Outro","Resumo", "Ficha", "Exame", "Trabalho","Código"])
            topico = st.text_input("Tópico *")
            arquivo = st.file_uploader("Ficheiro", type=['pdf', 'docx', 'png', 'jpg'])
        
        st.write("")
        if st.form_submit_button("Publicar Material"):
            if tutor and topico and arquivo:
                caminho = os.path.join(PASTA_UPLOADS, arquivo.name)
                with open(caminho, "wb") as f:
                    f.write(arquivo.getbuffer())
                
                dados = {
                    "data": datetime.now().strftime("%d/%m/%Y"),
                    "tutor": tutor, "disciplina": disciplina, "tipo": tipo,
                    "topico": topico, "nivel": nivel, "arquivo": arquivo.name, "caminho": caminho
                }
                salvar_dados(dados)
                st.success("Enviado com sucesso!")
                st.rerun()
            else:
                st.error("Preencha todos os campos obrigatórios.")

    st.markdown("---")

    # --- RESULTADOS ---
    st.subheader("Resultados")
    if not df.empty:
        df_show = df.copy()
        
        if termo:
            df_show = df_show[df_show['topico'].str.contains(termo, case=False)]
        if filtro_disc:
            df_show = df_show[df_show['disciplina'].isin(filtro_disc)]
        if filtro_ano:
            df_show = df_show[df_show['nivel'].isin(filtro_ano)]
        if filtro_tipo:
            df_show = df_show[df_show['tipo'].isin(filtro_tipo)]
        
        modo = st.radio("Visualização:", ["Cartões", "Tabela", "Lista"], horizontal=True)
        st.write("")

        if not df_show.empty:
            if modo == "Cartões":
                for i, row in df_show.iterrows():
                    st.markdown(f"""
                    <div class="css-card">
                        <h3 style="margin:0;">{row['disciplina']}</h3>
                        <p><b>{row['topico']}</b></p>
                        <small>{row['tutor']} | {row['nivel']} | {row['tipo']}</small>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    if os.path.exists(row['caminho']):
                        with open(row['caminho'], "rb") as f:
                            st.download_button("Baixar", f, file_name=row['arquivo'], key=f"c_{i}")
                    st.write("") 
            elif modo == "Tabela":
                st.dataframe(df_show, use_container_width=True, hide_index=True)
            elif modo == "Lista":
                for i, row in df_show.iterrows():
                    c1, c2 = st.columns([4, 1])
                    c1.markdown(f"**{row['disciplina']}** - {row['topico']}")
                    if os.path.exists(row['caminho']):
                        with open(row['caminho'], "rb") as f:
                            c2.download_button("Baixar", f, file_name=row['arquivo'], key=f"l_{i}")
                    st.divider()
        else:
            st.warning("Nada encontrado.")
    else:
        st.info("Biblioteca sem material.")

else:
    st.title(pagina)
    st.info("Em Desenvolvimento...")