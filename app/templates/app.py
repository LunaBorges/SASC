from flask import Flask
from models import db
from routes import (
    register_client_routes,
    register_professional_routes,
    register_service_routes
)

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///appointments.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = 'chave-super-secreta'

db.init_app(app)

# Registra as rotas
register_client_routes(app)
register_professional_routes(app)
register_service_routes(app)

with app.app_context():
    db.create_all()  # cria o banco se ainda não existir

if __name__ == '__main__':
    app.run(debug=True)
