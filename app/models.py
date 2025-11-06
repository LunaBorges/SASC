from . import db  # Importa o 'db' do arquivo __init__.py
from datetime import datetime

class Cliente(db.Model):
    __tablename__ = 'clientes'
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    telefone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    senha = db.Column(db.String(255), nullable=False)  # Aumentado para 255

    # Relação com Agendamento
    agendamentos = db.relationship('Agendamento', back_populates='cliente')

class Funcionario(db.Model):
    __tablename__ = 'funcionarios'
    
    id_funcionario = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    especialidade = db.Column(db.String(100))
    telefone = db.Column(db.String(20))
    email = db.Column(db.String(100), unique=True, nullable=False)
    senha = db.Column(db.String(255), nullable=False)  # Aumentado para 255

    # Relação com Agendamento
    agendamentos = db.relationship('Agendamento', back_populates='funcionario')

class Servico(db.Model):
    __tablename__ = 'servicos'
    
    id_servico = db.Column(db.Integer, primary_key=True)
    nome_servico = db.Column(db.String(100), nullable=False)
    duracao = db.Column(db.Integer)

    # Relação com Agendamento
    agendamentos = db.relationship('Agendamento', back_populates='servico')

class Agendamento(db.Model):
    __tablename__ = 'agendamentos'
    
    id_agendamento = db.Column(db.Integer, primary_key=True)
    data_agendamento = db.Column(db.Date, nullable=False)
    hora_agendamento = db.Column(db.Time, nullable=False)
    status = db.Column(db.String(50), default='Confirmado')

    # --- Chaves Estrangeiras ---
    id_cliente = db.Column(db.Integer, db.ForeignKey('clientes.id'), nullable=False)
    id_funcionario = db.Column(db.Integer, db.ForeignKey('funcionarios.id_funcionario'), nullable=False)
    id_servico = db.Column(db.Integer, db.ForeignKey('servicos.id_servico'), nullable=False)

    # --- Relações ---
    cliente = db.relationship('Cliente', back_populates='agendamentos')
    funcionario = db.relationship('Funcionario', back_populates='agendamentos')
    servico = db.relationship('Servico', back_populates='agendamentos')