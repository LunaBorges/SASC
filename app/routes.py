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


from flask import render_template, request, redirect, url_for, flash
from app import app

@app.route('/cadastro_servico', methods=['GET', 'POST'])
def cadastro_servico():
    if request.method == 'POST':
        nome = request.form['nome']
        descricao = request.form['descricao']
        # Salvar no banco de dados (adapte conforme seu banco)
        import sqlite3
        conn = sqlite3.connect('app/database.db')
        cursor = conn.cursor()
        cursor.execute('INSERT INTO servicos (nome, descricao) VALUES (?, ?)', (nome, descricao))
        conn.commit()
        conn.close()
        flash('Serviço cadastrado com sucesso!')
        return redirect(url_for('cadastro_servico'))
    return render_template('cadastro_servico.html')