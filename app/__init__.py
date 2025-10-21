from flask import Flask
from flask_sqlalchemy import SQLAlchemy

# 1. Cria a instância do banco de dados (ainda não ligada ao app)
db = SQLAlchemy()

def create_app():
    # 2. Cria a instância principal do aplicativo Flask
    app = Flask(__name__)
    
    # 3. Configuração do App
    # O caminho 'sqlite:///database.db' aponta para o arquivo na pasta principal 'SASC'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = 'uma-chave-secreta-muito-forte-mude-depois'

    # 4. Conecta o banco de dados ao app
    db.init_app(app)

    # 5. Importa os modelos (tabelas) ANTES de criar o banco
    from . import models

    # 6. Cria as tabelas do banco de dados (se não existirem)
    with app.app_context():
        db.create_all()

    # 7. Registra as rotas (as URLs do seu site)
    from . import routes
    routes.init_routes(app) # Vamos criar essa função 'init_routes' em breve

    # 8. Retorna o app criado
    return app
