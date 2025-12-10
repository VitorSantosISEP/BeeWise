import sqlite3
from pathlib import Path
import streamlit as st

# Caminho para a base de dados (ajusta se necessário)
DB_PATH = Path(__file__).parents[2] / "database" / "beewise.db"

def get_connection():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

# Funções auxiliares
def listar_topicos():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, titulo, autor_id, categoria, tags, criado_em
        FROM forum_topics
        ORDER BY criado_em DESC
    """)
    dados = cur.fetchall()
    conn.close()
    return dados

def obter_topico(topic_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, titulo, autor_id, categoria, tags, criado_em
        FROM forum_topics
        WHERE id = ?
    """, (topic_id,))
    topico = cur.fetchone()
    conn.close()
    return topico

def listar_respostas(topic_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT autor_id, conteudo, criado_em
        FROM forum_replies
        WHERE topic_id = ?
        ORDER BY criado_em ASC
    """, (topic_id,))
    respostas = cur.fetchall()
    conn.close()
    return respostas

def criar_topico(titulo, categoria, tags, autor_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO forum_topics (titulo, categoria, tags, autor_id)
        VALUES (?, ?, ?, ?)
    """, (titulo, categoria, tags, autor_id))
    conn.commit()
    conn.close()

def adicionar_resposta(topic_id, conteudo, autor_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO forum_replies (topic_id, conteudo, autor_id)
        VALUES (?, ?, ?)
    """, (topic_id, conteudo, autor_id))
    conn.commit()
    conn.close()

# Página principal do fórum
def main():
    st.title("📚 Fórum de Dúvidas")

    # Aqui usarias o utilizador logado da sessão
    current_user_id = st.session_state.get("user_id", 1)  # 1 só como exemplo

    # Colunas: lista de tópicos à esquerda, conteúdo à direita
    col_lista, col_conteudo = st.columns([1, 2])

    with col_lista:
        st.subheader("Discussões")
        topicos = listar_topicos()

        # Botão para abrir formulário de novo tópico
        if st.button("➕ Nova questão", use_container_width=True):
            st.session_state["forum_modo"] = "novo_topico"

        st.markdown("---")

        if not topicos:
            st.info("Ainda não há tópicos. Crie o primeiro!")
        else:
            for t in topicos:
                topic_id, titulo, autor_id, categoria, tags, criado_em = t
                if st.button(f"{titulo}", key=f"topic_{topic_id}", use_container_width=True):
                    st.session_state["forum_modo"] = "ver_topico"
                    st.session_state["forum_topic_id"] = topic_id
                st.caption(f"{categoria or 'Geral'} • {criado_em}")

    with col_conteudo:
        modo = st.session_state.get("forum_modo", "lista")

        # Formulário de novo tópico
        if modo == "novo_topico":
            st.subheader("Nova questão")
            titulo = st.text_input("Título da questão")
            categoria = st.selectbox("Categoria", ["Geral", "Matemática", "Programação", "Física", "Outro"])
            tags = st.text_input("Tags (separadas por vírgula)")
            descricao = st.text_area("Descreve a tua dúvida")

            if st.button("Publicar questão"):
                if not titulo or not descricao:
                    st.warning("Título e descrição são obrigatórios.")
                else:
                    criar_topico(titulo=titulo, categoria=categoria, tags=tags, autor_id=current_user_id)
                    # opcional: criar também a primeira resposta com a descrição
                    conn = get_connection()
                    cur = conn.cursor()
                    cur.execute("""
                        INSERT INTO forum_replies (topic_id, conteudo, autor_id)
                        VALUES ((SELECT MAX(id) FROM forum_topics), ?, ?)
                    """, (descricao, current_user_id))
                    conn.commit()
                    conn.close()

                    st.success("Questão publicada com sucesso.")
                    st.session_state["forum_modo"] = "lista"

        # Visualizar um tópico e respostas
        elif modo == "ver_topico":
            topic_id = st.session_state.get("forum_topic_id")
            if not topic_id:
                st.info("Selecione um tópico na lista à esquerda.")
            else:
                topico = obter_topico(topic_id)
                if not topico:
                    st.error("Tópico não encontrado.")
                else:
                    tid, titulo, autor_id, categoria, tags, criado_em = topico
                    st.subheader(titulo)
                    st.caption(f"{categoria or 'Geral'} • criado em {criado_em}")

                    # respostas existentes
                    st.markdown("---")
                    respostas = listar_respostas(topic_id)
                    if not respostas:
                        st.info("Ainda não há respostas. Seja o primeiro a responder.")
                    else:
                        for autor, conteudo, data in respostas:
                            with st.container():
                                st.markdown(f"**Utilizador {autor}** · _{data}_")
                                st.write(conteudo)
                                st.markdown("---")

                    # caixa para nova resposta
                    st.markdown("### Responder")
                    nova_resposta = st.text_area("Escreve a tua resposta aqui", key="resposta_text")
                    if st.button("Publicar resposta"):
                        if not nova_resposta.strip():
                            st.warning("A resposta não pode estar vazia.")
                        else:
                            adicionar_resposta(topic_id, nova_resposta, current_user_id)
                            st.success("Resposta enviada com sucesso.")
                            st.experimental_rerun()

        else:
            st.info("Selecione um tópico ou crie uma nova questão.")

if __name__ == "__main__":
    main()