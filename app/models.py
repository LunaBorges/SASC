from . import db  # Importa o 'db' do arquivo __init__.py
from datetime import datetime # Vamos precisar para a data do agendamento

class Cliente(db.Model):
    __tablename__ = 'clientes' # Nome da tabela no banco
    
    id = db.Column(db.Integer, primary_key=True) # "Id, Inteiro, Chave Primária"
    nome = db.Column(db.String(100), nullable=False) # "Nome, Texto, 100, Obrigatório"
    telefone = db.Column(db.String(20), nullable=False) # "Telefone, Texto, 20, Obrigatório"
    email = db.Column(db.String(100), unique=True, nullable=False) # "Email, Texto, 100, único" e "Obrigatório" [cite: 114]
    senha = db.Column(db.String(100), nullable=False) # "Senha, Texto, 100, Obrigatório"

    # Relação com Agendamento (Um cliente pode ter vários agendamentos)
    # baseado no MER 
    agendamentos = db.relationship('Agendamento', back_populates='cliente')

class Funcionario(db.Model):
    __tablename__ = 'funcionarios' # Nome da tabela no banco
    
    # Colunas da Tabela 14
    id_funcionario = db.Column(db.Integer, primary_key=True) # "id_funcionario, Inteiro, Chave Primária"
    nome = db.Column(db.String(100), nullable=False) # "nome, Texto, 100, Obrigatório"
    especialidade = db.Column(db.String(100)) # "especialidade, Texto, 100, Opcional"
    telefone = db.Column(db.String(20)) # "telefone, Texto, 20, Opcional"

    # Relação com Agendamento (Um funcionário pode ter vários agendamentos)
    # Baseado no MER
    agendamentos = db.relationship('Agendamento', back_populates='funcionario')