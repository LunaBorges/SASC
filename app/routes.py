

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


from flask import render_template, request, redirect, url_for, flash
from app.models import db, Client, Professional, Service


# -------- CLIENTES --------
def register_client_routes(app):
    @app.route('/clients')
    def clients_list():
        clients = Client.query.all()
        return render_template('clientes.html', clients=clients)

    @app.route('/client/create', methods=['POST'])
    def create_client():
        name = request.form['name']
        phone = request.form.get('phone')
        email = request.form.get('email')
        new_client = Client(name=name, phone=phone, email=email)
        db.session.add(new_client)
        db.session.commit()
        flash('Cliente cadastrado com sucesso!', 'success')
        return redirect(url_for('clients_list'))

# -------- PROFISSIONAIS --------
def register_professional_routes(app):
    @app.route('/professionals')
    def professionals_list():
        professionals = Professional.query.all()
        return render_template('profissionais.html', professionals=professionals)

    @app.route('/professional/create', methods=['POST'])
    def create_professional():
        name = request.form['name']
        new_prof = Professional(name=name)
        db.session.add(new_prof)
        db.session.commit()
        flash('Profissional cadastrado com sucesso!', 'success')
        return redirect(url_for('professionals_list'))

# -------- SERVIÇOS --------
def register_service_routes(app):
    @app.route('/services')
    def services_list():
        services = Service.query.all()
        return render_template('servicos.html', services=services)

    @app.route('/service/create', methods=['POST'])
    def create_service():
        name = request.form['name']
        duration = request.form.get('duration_minutes', type=int)
        new_service = Service(name=name, duration_minutes=duration)
        db.session.add(new_service)
        db.session.commit()
        flash('Serviço cadastrado com sucesso!', 'success')
        return redirect(url_for('services_list'))
