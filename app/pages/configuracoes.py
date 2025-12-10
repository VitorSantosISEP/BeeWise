pip install streamlit
import streamlit as st
from app.utils.auth import hash_password
import sqlite3
from pathlib import Path

# Configuração da página
st.set_page_config(page_title="Configurações", page_icon="⚙️", layout="wide")

# Garantir que o utilizador está logado
if "user" not in st.session_state:
    st.error("Precisa ter a conta Iniciada para aceder a esta página.")
    st.stop()

user = st.session_state["user"]

# Caminho para a base de dados (ajusta se o teu for diferente)
DB_PATH = Path(__file__).parent.parent.parent / "database" / "beewise.db"

def get_conn():
    return sqlite3.connect(DB_PATH)

st.title("Perfil do utilizador")

col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("Foto de perfil")

    # Mostra avatar atual, se houver caminho gravado
    with get_conn() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT avatar_path FROM utilizadores WHERE id = ?",
            (user["id"],),
        )
        row = cursor.fetchone()

    avatar_path = row[0] if row and row[0] else None

    if avatar_path:
        st.image(avatar_path, width=150, caption="Seu avatar atual")

    uploaded = st.file_uploader(
        "Carregar nova foto (PNG/JPG)", type=["png", "jpg", "jpeg"]
    )

    if uploaded is not None:
        # pasta para guardar avatares
        avatars_dir = Path(__file__).parent.parent.parent / "assets" / "avatars"
        avatars_dir.mkdir(parents=True, exist_ok=True)

        new_path = avatars_dir / f"user_{user['id']}.png"
        with open(new_path, "wb") as f:
            f.write(uploaded.getbuffer())

        # grava caminho na BD
        with get_conn() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE utilizadores SET avatar_path = ? WHERE id = ?",
                (str(new_path), user["id"]),
            )
            conn.commit()

        st.success("Foto de perfil atualizada!")

with col2:
    st.subheader("Descrição de perfil")

    # Lê dados atuais
    with get_conn() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT bio, idioma, regiao, fuso_horario FROM utilizadores WHERE id = ?",
            (user["id"],),
        )
        row = cursor.fetchone()

    bio_atual = row[0] if row and row[0] else ""
    idioma_atual = row[1] if row and row[1] else "pt-PT"
    regiao_atual = row[2] if row and row[2] else ""
    fuso_atual = row[3] if row and row[3] else "Europe/Lisbon"

    bio = st.text_area(
        "Biografia/Descrição",
        value=bio_atual,
        max_chars=300,
        help="Uma breve apresentação sobre si, onde pode conter o nome do curso e interesses(máx. 300 caracteres).",
    )

    st.subheader("Preferências de idioma e região")

    idioma = st.selectbox(
        "Idioma",
        ["pt-PT", "pt-BR", "en"],
        index=["pt-PT", "pt-BR", "en"].index(idioma_atual)
        if idioma_atual in ["pt-PT", "pt-BR", "en"]
        else 0,
    )

    regiao = st.text_input("Região (país/cidade)", value=regiao_atual)

    fuso_horario = st.selectbox(
        "Fuso horário",
        ["Europe/Lisbon", "America/Sao_Paulo", "UTC"],
        index=["Europe/Lisbon", "America/Sao_Paulo", "UTC"].index(fuso_atual)
        if fuso_atual in ["Europe/Lisbon", "America/Sao_Paulo", "UTC"]
        else 0,
    )
    if st.button("Guardar alterações de perfil"):
        with get_conn() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                UPDATE utilizadores
                SET bio = ?, idioma = ?, regiao = ?, fuso_horario = ?
                WHERE id = ?
                """,
                (bio, idioma, regiao, fuso_horario, user["id"]),
            )
            conn.commit()

        # Atualiza também no session_state
        user["bio"] = bio
        user["idioma"] = idioma
        user["regiao"] = regiao
        user["fuso_horario"] = fuso_horario

        st.success("Perfil atualizado com sucesso!")

st.title("Configurações da conta:")
st.write(f"Utilizador: **{user['nome']}** ({user['email']})")

st.title("Autenticação da conta")
st.write(f"Utilizador: **{user['nome']}** ({user['email']})")

tab_pwd, tab_recovery, tab_session = st.tabs(
    ["Alterar palavra-passe", "Email de recuperação"]
)

with tab_pwd:
    st.subheader("Alterar palavra-passe")

    current_pwd = st.text_input(
        "Palavra-passe atual", type="password", key="current_pwd"
    )
    new_pwd = st.text_input(
        "Nova palavra-passe", type="password", key="new_pwd"
    )
    confirm_pwd = st.text_input(
        "Confirmar nova palavra-passe", type="password", key="confirm_pwd"
    )

    if st.button("Guardar nova palavra-passe"):
        if not current_pwd or not new_pwd or not confirm_pwd:
            st.warning("Preencha todos os campos.")
        elif new_pwd != confirm_pwd:
            st.error("A confirmação da nova palavra-passe não coincide.")
        elif len(new_pwd) < 8:
            st.warning("A nova palavra-passe deve ter pelo menos 8 caracteres.")
        else:
            # Verifica password atual na BD
            with get_conn() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT password_hash FROM utilizadores WHERE id = ?",
                    (user["id"],),
                )
                row = cursor.fetchone()

            if not row:
                st.error("Utilizador não encontrado.")
            else:
                stored_hash = row[0]
                if stored_hash != hash_password(current_pwd):
                    st.error("Palavra-passe atual incorreta.")
                else:
                    # Atualiza para nova password
                    new_hash = hash_password(new_pwd)
                    with get_conn() as conn:
                        cursor = conn.cursor()
                        cursor.execute(
                            "UPDATE utilizadores SET password_hash = ? WHERE id = ?",
                            (new_hash, user["id"]),
                        )
                        conn.commit()
                    st.success("Palavra-passe alterada com sucesso!")

with tab_recovery:
    st.subheader("Email de recuperação")

    # Lê valor atual da BD (se existir coluna recovery_email)
    with get_conn() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT recovery_email FROM utilizadores WHERE id = ?",
            (user["id"],),
        )
        row = cursor.fetchone()

    current_recovery = row[0] if row and row[0] is not None else ""

    new_recovery = st.text_input(
        "Email de recuperação",
        value=current_recovery,
    )

    if st.button("Guardar email de recuperação"):
        with get_conn() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE utilizadores SET recovery_email = ? WHERE id = ?",
                (new_recovery, user["id"]),
            )
            conn.commit()

        # Atualiza também no session_state, se estiver a guardar
        user["recovery_email"] = new_recovery
        st.success("Email de recuperação atualizado com sucesso!")

st.subheader("Preferências gerais:")
tema = st.selectbox("Tema", ["Claro", "Escuro"], index=0)
notif_email = st.checkbox("Receber notificações por email", value=True)

st.subheader("Atualizar dados do perfil")
novo_nome = st.text_input("Nome completo", value=user["nome"])
novo_curso = st.text_input("Curso", value=user.get("curso", ""))

if st.button("Guardar alterações"):
    with get_conn() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE utilizadores
            SET nome = ?, curso = ?, tema_preferido = ?, notif_email = ?
            WHERE id = ?
            """,
            (novo_nome, novo_curso, tema, int(notif_email), user["id"]),
        )
        conn.commit()

    # Atualiza também em memória
    user["nome"] = novo_nome
    user["curso"] = novo_curso
    user["tema_preferido"] = tema
    user["notificacao_email"] = bool(notif_email)
    st.success("Configurações atualizadas com sucesso!")
st.session_state["user"] = {
    "id": row[0],
    "nome": row[1],
    "email": row[2],
    "tipo": row[3],
    "curso": row[4],
    "tema_preferido": row[5],
}