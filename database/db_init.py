import sqlite3
from pathlib import Path
import hashlib
from datetime import datetime

# Caminho do banco de dados
DB_PATH = Path(__file__).parent / "beewise.db"

def get_connection():
    """Obtém conexão com o SQLite"""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn

def hash_password(password: str) -> str:
    """Hash da password (básico para aprendizado)"""
    return hashlib.sha256(password.encode()).hexdigest()

def init_database():
    """Inicializa o banco de dados com as tabelas necessárias"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Tabela de Utilizadores
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        nome TEXT NOT NULL,
        tipo_user TEXT NOT NULL CHECK(tipo_user IN ('admin', 'tutor', 'aluno')),
        data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        ativo BOOLEAN DEFAULT 1
    )
    ''')
    
    # Tabela de Alunos
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER UNIQUE NOT NULL,
        matricula TEXT UNIQUE,
        curso TEXT,
        ano_letivo INTEGER,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    ''')
    
    # Tabela de Tutores
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS tutors (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER UNIQUE NOT NULL,
        cadeira_especialidade TEXT,
        creditos_ganhos INTEGER DEFAULT 0,
        verificado BOOLEAN DEFAULT 0,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    ''')
    
    # Tabela de Posts no Fórum
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS forum_posts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        titulo TEXT NOT NULL,
        conteudo TEXT NOT NULL,
        cadeira TEXT,
        data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        resolvido BOOLEAN DEFAULT 0,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    ''')
    
    # Tabela de Respostas no Fórum
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS forum_respostas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        post_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        conteudo TEXT NOT NULL,
        data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        util_count INTEGER DEFAULT 0,
        FOREIGN KEY(post_id) REFERENCES forum_posts(id),
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    ''')
    
    # Tabela de Materiais (Biblioteca)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS materials (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        nome_arquivo TEXT NOT NULL,
        tipo TEXT,
        cadeira TEXT,
        ano INTEGER,
        descricao TEXT,
        data_upload TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        caminho_arquivo TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    ''')
    
    # Tabela de Salas de Estudo
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS study_rooms (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        cadeira TEXT NOT NULL,
        criador_id INTEGER NOT NULL,
        data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        max_participantes INTEGER DEFAULT 10,
        FOREIGN KEY(criador_id) REFERENCES users(id)
    )
    ''')
    
    # Tabela de Membros das Salas de Estudo
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS study_room_members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        room_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        data_entrada TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(room_id) REFERENCES study_rooms(id),
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    ''')
    
    # Tabela de Sessões de Tutoria
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS tutoring_sessions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tutor_id INTEGER NOT NULL,
        aluno_id INTEGER NOT NULL,
        cadeira TEXT NOT NULL,
        data_sessao TIMESTAMP,
        duracao INTEGER,
        status TEXT DEFAULT 'agendada',
        FOREIGN KEY(tutor_id) REFERENCES users(id),
        FOREIGN KEY(aluno_id) REFERENCES users(id)
    )
    ''')
    
    conn.commit()
    conn.close()
    print("✅ Base de dados inicializada com sucesso!")

def criar_utilizador_teste():
    """Cria utilizadores de teste para facilitar testes iniciais"""
    conn = get_connection()
    cursor = conn.cursor()
    
    usuarios_teste = [
        ('admin@beewise.pt', hash_password('admin123'), 'Administrador', 'admin'),
        ('joao.tutor@beewise.pt', hash_password('tutor123'), 'João Silva (Tutor)', 'tutor'),
        ('maria.aluno@beewise.pt', hash_password('aluno123'), 'Maria Santos (Aluno)', 'aluno'),
    ]
    
    for email, password_hash, nome, tipo in usuarios_teste:
        try:
            cursor.execute('''
            INSERT INTO users (email, password_hash, nome, tipo_user)
            VALUES (?, ?, ?, ?)
            ''', (email, password_hash, nome, tipo))
        except sqlite3.IntegrityError:
            print(f"⚠️ Utilizador {email} já existe")
    
    conn.commit()
    conn.close()
    print("✅ Utilizadores de teste criados!")

if __name__ == "__main__":
    init_database()
    criar_utilizador_teste()