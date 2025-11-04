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
    id_funcionario = db.Column(db.Integer, primary_key=True) 
    nome = db.Column(db.String(100), nullable=False) 
    especialidade = db.Column(db.String(100)) 
    telefone = db.Column(db.String(20)) 

    # --- NOVAS COLUNAS PARA LOGIN (Baseado no Caso de Uso Tabela 9)  ---
    email = db.Column(db.String(100), unique=True, nullable=False)
    senha = db.Column(db.String(200), nullable=False) # String longa para a senha criptografada
    # --- FIM DAS NOVAS COLUNAS ---

    # Relação com Agendamento
    agendamentos = db.relationship('Agendamento', back_populates='funcionario')
class Servico(db.Model):
    __tablename__ = 'servicos' # Nome da tabela no banco
    
    # Colunas da Tabela 15
    id_servico = db.Column(db.Integer, primary_key=True) # "id_servico, Inteiro, Chave Primária" 
    nome_servico = db.Column(db.String(100), nullable=False) # "nome_servico, Texto, 100, Obrigatório" 
    duracao = db.Column(db.Integer) # "duracao, Inteiro, Opcional" 
    preco = db.Column(db.Float) # "preco, Decimal, Opcional" (Usamos Float para decimal) 

    # Relação com Agendamento (Um serviço pode estar em vários agendamentos)
    # Baseado no seu MER
    agendamentos = db.relationship('Agendamento', back_populates='servico')

class Agendamento(db.Model):
    __tablename__ = 'agendamentos' # Nome da tabela no banco
    
    # Colunas da Tabela 16 
    id_agendamento = db.Column(db.Integer, primary_key=True) # "id_agendamento, Inteiro, Chave Primária" 
    data_agendamento = db.Column(db.Date, nullable=False) # "data_agendamento, Data, Obrigatório" 
    hora_agendamento = db.Column(db.Time, nullable=False) # "hora_agendamento, Hora, Obrigatório" 
    status = db.Column(db.String(50), default='Confirmado') # "status, Texto, 50, Opcional" 

    # --- Chaves Estrangeiras (FKs) ---
    # Elas conectam este agendamento às outras tabelas
    
    # "id_cliente, Inteiro, Chave Estrangeira" 
    id_cliente = db.Column(db.Integer, db.ForeignKey('clientes.id'), nullable=False)
    
    # "id_funcionario, Inteiro, Chave Estrangeira" 
    id_funcionario = db.Column(db.Integer, db.ForeignKey('funcionarios.id_funcionario'), nullable=False)
    
    # "id_servico, Inteiro, Chave Estrangeira" 
    id_servico = db.Column(db.Integer, db.ForeignKey('servicos.id_servico'), nullable=False)

    # --- Relações (para o Python) ---
    # Isso nos permite acessar os objetos diretamente (ex: agendamento.cliente)
    # É a implementação das linhas do MER 
    
    cliente = db.relationship('Cliente', back_populates='agendamentos')
    funcionario = db.relationship('Funcionario', back_populates='agendamentos')
    servico = db.relationship('Servico', back_populates='agendamentos')