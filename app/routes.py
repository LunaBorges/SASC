from flask import render_template
from app import app

@app.route('/')
def index():
    return render_template('index.html')

from flask import render_template
from app import app

@app.route('/cadastro_clientes')
def cadastro_clientes():
    return render_template('cadastro_clientes.html')