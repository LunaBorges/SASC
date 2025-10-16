import sqlite3
from flask_sqlalchemy import SQLAlchemy


def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    # Tabela de Clientes (RF01)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            login TEXT UNIQUE NOT NULL,
            senha TEXT NOT NULL,
            telefone TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL
        );
    ''')

    # Tabela de Serviços (RF02)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS servicos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            duracao_media_minutos INTEGER NOT NULL
        );
    ''')
    
    # Tabela de Profissionais (RF03)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS profissionais (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL
        );
    ''')

    # Tabela de Agendamentos (RF04)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS agendamentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_cliente INTEGER,
            id_profissional INTEGER,
            id_servico INTEGER,
            data_hora DATETIME NOT NULL,
            FOREIGN KEY (id_cliente) REFERENCES clientes(id),
            FOREIGN KEY (id_profissional) REFERENCES profissionais(id),
            FOREIGN KEY (id_servico) REFERENCES servicos(id)
        );
    ''')

    conn.commit()
    conn.close()

# Para inicializar o banco de dados pela primeira vez
if __name__ == '__main__':
    init_db()
    print("Banco de dados 'database.db' criado com sucesso.")

    from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Client(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(30))
    email = db.Column(db.String(120))

class Professional(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)

class Service(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False)
