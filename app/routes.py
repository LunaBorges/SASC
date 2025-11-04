from flask import render_template, request, redirect, url_for, flash, session
from . import db  # Importa o db de __init__.py
from .models import Cliente, Servico, Funcionario, Agendamento
from datetime import datetime
# NOVAS BIBLIOTECAS PARA CRIPTOGRAFIA (RNF04)
from werkzeug.security import generate_password_hash, check_password_hash

def init_routes(app):

    @app.route('/')
    def index():
        return render_template('index.html')

    # --- Rota de Cadastro de Cliente (RF01) ---
    # (ATUALIZADO COM CRIPTOGRAFIA RNF04)
    @app.route('/cadastro_cliente', methods=['GET', 'POST'])
    def cadastro_cliente():
        if request.method == 'POST':
            nome = request.form.get('nome')
            email = request.form.get('email')
            telefone = request.form.get('telefone')
            senha = request.form.get('senha')
            
            cliente_existente = Cliente.query.filter_by(email=email).first()
            if cliente_existente:
                flash('Este e-mail já está cadastrado. Tente fazer login.', 'error')
                return redirect(url_for('cadastro_cliente')) 
            
            # --- MUDANÇA AQUI: CRIPTOGRAFANDO A SENHA (RNF04) ---
            senha_hash = generate_password_hash(senha)
            # --- FIM DA MUDANÇA ---
            
            novo_cliente = Cliente(
                nome=nome,
                email=email,
                telefone=telefone,
                senha=senha_hash  # Salva a senha criptografada no banco
            )
            try:
                db.session.add(novo_cliente)
                db.session.commit()
                flash('Cadastro de cliente realizado com sucesso! Faça o login.', 'success')
                return redirect(url_for('login')) # Manda para o login após cadastrar
            except Exception as e:
                db.session.rollback()
                flash(f'Erro ao cadastrar cliente: {e}', 'error')
        return render_template('cadastro_cliente.html')
    
    # --- Rota de Login (Caso de Uso Tabela 5) ---
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        # Se o usuário já está logado, manda ele para a página de agendar
        if 'user_id' in session:
            return redirect(url_for('agendar'))

        if request.method == 'POST':
            email = request.form.get('email')
            senha = request.form.get('senha')

            # Procura o cliente pelo email
            cliente = Cliente.query.filter_by(email=email).first()

            # Verifica se o cliente existe E se a senha está correta
            # (Usando check_password_hash para comparar com a senha criptografada)
            if cliente and check_password_hash(cliente.senha, senha):
                # Se deu certo, salva o ID e o nome do cliente na "sessão"
                session['user_id'] = cliente.id
                session['user_name'] = cliente.nome
                flash(f'Login bem-sucedido! Bem-vindo(a), {cliente.nome}!', 'success')
                return redirect(url_for('agendar')) # Manda para a página de agendamento
            else:
                # Se o email ou a senha estiverem errados
                flash('E-mail ou senha incorretos. Tente novamente.', 'error')
                return redirect(url_for('login'))

        # Se for GET, apenas mostra a página de login
        return render_template('login.html')

    # --- Rota de Logout ---
    @app.route('/logout')
    def logout():
        # Remove os dados do usuário da sessão
        session.pop('user_id', None)
        session.pop('user_name', None)
        flash('Você saiu da sua conta.', 'success')
        return redirect(url_for('index')) # Manda de volta para a home


    # --- Rota de Cadastro de Serviço (RF02) ---
    @app.route('/cadastro_servico', methods=['GET', 'POST'])
    def cadastro_servico():
        # (O código do cadastro de serviço continua o mesmo...)
        if request.method == 'POST':
            nome_servico = request.form.get('nome_servico')
            duracao = request.form.get('duracao')
            preco = request.form.get('preco')
            novo_servico = Servico(nome_servico=nome_servico, duracao=int(duracao) if duracao else None, preco=float(preco) if preco else None)
            try:
                db.session.add(novo_servico)
                db.session.commit()
                flash('Serviço cadastrado com sucesso!', 'success')
                return redirect(url_for('cadastro_servico'))
            except Exception as e:
                db.session.rollback()
                flash(f'Erro ao cadastrar serviço: {e}', 'error')
        return render_template('cadastro_servico.html')
    
    # --- Rota de Cadastro de Profissional (RF03) ---
    # (ATUALIZADO com email, senha e criptografia)
    @app.route('/cadastro_profissional', methods=['GET', 'POST'])
    def cadastro_profissional():
        if request.method == 'POST':
            # 1. Pega os dados do formulário
            nome = request.form.get('nome')
            email = request.form.get('email')
            senha = request.form.get('senha')
            especialidade = request.form.get('especialidade')
            telefone = request.form.get('telefone')

            # 2. Verifica se o email já existe
            profissional_existente = Funcionario.query.filter_by(email=email).first()
            if profissional_existente:
                flash('Este e-mail já está cadastrado para outro profissional.', 'error')
                return redirect(url_for('cadastro_profissional'))

            # 3. Criptografa a senha (RNF04) 
            senha_hash = generate_password_hash(senha)

            # 4. Cria o novo profissional
            novo_profissional = Funcionario(
                nome=nome,
                email=email,
                senha=senha_hash,
                especialidade=especialidade,
                telefone=telefone
            )

            # 5. Salva no banco de dados
            try:
                db.session.add(novo_profissional)
                db.session.commit()
                flash('Profissional cadastrado com sucesso!', 'success')
                return redirect(url_for('cadastro_profissional'))
            except Exception as e:
                db.session.rollback()
                flash(f'Erro ao cadastrar profissional: {e}', 'error')

        # Se o método for GET, apenas mostra a página
        return render_template('profissionais.html') 
    
    # --- ROTA DE AGENDAMENTO (RF04) ---
    # (ATUALIZADO PARA USAR O LOGIN)
    @app.route('/agendar', methods=['GET', 'POST'])
    def agendar():
        # --- MUDANÇA AQUI: VERIFICA SE ESTÁ LOGADO ---
        if 'user_id' not in session:
            flash('Você precisa estar logado para fazer um agendamento.', 'error')
            return redirect(url_for('login'))
        # --- FIM DA MUDANÇA ---
        
        if request.method == 'POST':
            id_servico = request.form.get('servico')
            id_funcionario = request.form.get('funcionario')
            data_str = request.form.get('data')
            hora_str = request.form.get('hora')
            
            data_agendamento = datetime.strptime(data_str, '%Y-%m-%d').date()
            hora_agendamento = datetime.strptime(hora_str, '%H:%M').time()

            # VERIFICAÇÃO DE CONFLITO (RF05)
            agendamento_existente = Agendamento.query.filter_by(
                id_funcionario=int(id_funcionario),
                data_agendamento=data_agendamento,
                hora_agendamento=hora_agendamento
            ).first() 

            if agendamento_existente:
                flash('ERRO (RF05): Este profissional já possui um agendamento neste dia e horário. Por favor, escolha outro horário.', 'error')
                return redirect(url_for('agendar'))

            # --- MUDANÇA AQUI: USA O ID DA SESSÃO ---
            novo_agendamento = Agendamento(
                id_cliente=session['user_id'], # Pega o ID do usuário logado
                id_servico=int(id_servico),
                id_funcionario=int(id_funcionario),
                data_agendamento=data_agendamento,
                hora_agendamento=hora_agendamento,
                status='Confirmado'
            )
            # --- FIM DA MUDANÇA ---
            
            try:
                db.session.add(novo_agendamento)
                db.session.commit()
                flash('Agendamento realizado com sucesso!', 'success')
                return redirect(url_for('agendar')) 
            except Exception as e:
                db.session.rollback()
                flash(f'Erro ao agendar: {e}', 'error')
                return redirect(url_for('agendar'))

        servicos = Servico.query.all()
        profissionais = Funcionario.query.all()
        
        return render_template('agendar.html', servicos=servicos, profissionais=profissionais)

# --- Rota de Listar Agendamentos (RF06) ---
    @app.route('/meus_agendamentos')
    def meus_agendamentos():
        # 1. Verifica se o cliente está logado
        if 'user_id' not in session:
            flash('Você precisa estar logado para ver seus agendamentos.', 'error')
            return redirect(url_for('login'))

        # 2. Busca os agendamentos do cliente logado no banco de dados
        id_cliente_logado = session['user_id']
        

        agendamentos_do_cliente = Agendamento.query.filter_by(id_cliente=id_cliente_logado)\
                                               .join(Servico)\
                                               .join(Funcionario)\
                                               .add_columns(
                                                   # --- MUDANÇA AQUI ---
                                                   Agendamento.id_agendamento, # Precisamos do ID para o botão "Cancelar"
                                                   # --- FIM DA MUDANÇA ---
                                                   Agendamento.data_agendamento,
                                                   Agendamento.hora_agendamento,
                                                   Agendamento.status,
                                                   Servico.nome_servico,
                                                   Funcionario.nome.label('nome_funcionario')
                                               )\
                                               .order_by(Agendamento.data_agendamento.desc(), Agendamento.hora_agendamento.desc())\
                                               .all()

        # 3. Manda a lista de agendamentos para o HTML
        return render_template('meus_agendamentos.html', agendamentos=agendamentos_do_cliente) 
    
    # --- Rota de Cancelar Agendamento (RF07) ---
    @app.route('/cancelar_agendamento/<int:agendamento_id>', methods=['POST'])
    def cancelar_agendamento(agendamento_id):
        # 1. Verifica se o cliente está logado
        if 'user_id' not in session:
            flash('Você precisa estar logado para cancelar.', 'error')
            return redirect(url_for('login'))

        # 2. Encontra o agendamento no banco de dados
        agendamento_para_cancelar = Agendamento.query.get(agendamento_id)

        # 3. Verifica se o agendamento existe e se pertence ao usuário logado
        if not agendamento_para_cancelar:
            flash('Agendamento não encontrado.', 'error')
        elif agendamento_para_cancelar.id_cliente != session['user_id']:
            flash('Você não tem permissão para cancelar este agendamento.', 'error')
        else:
            # 4. Se tudo estiver OK, cancela o agendamento
            try:
                agendamento_para_cancelar.status = 'Cancelado'
                db.session.commit()
                flash('Agendamento cancelado com sucesso.', 'success')
            except Exception as e:
                db.session.rollback()
                flash(f'Erro ao cancelar: {e}', 'error')
        
        # 5. Volta para a página "Meus Agendamentos"
        return redirect(url_for('meus_agendamentos')) 
    
    # --- Rota de Editar Agendamento (RF08) - PASSO 1: Carregar a Página ---
    @app.route('/editar_agendamento/<int:agendamento_id>', methods=['GET'])
    def editar_agendamento(agendamento_id):
        # 1. Verifica se o cliente está logado
        if 'user_id' not in session:
            flash('Você precisa estar logado para editar.', 'error')
            return redirect(url_for('login'))

        # 2. Encontra o agendamento no banco de dados
        agendamento = Agendamento.query.get(agendamento_id)

        # 3. Verifica se o agendamento existe e se pertence ao usuário logado
        if not agendamento:
            flash('Agendamento não encontrado.', 'error')
            return redirect(url_for('meus_agendamentos'))
        if agendamento.id_cliente != session['user_id']:
            flash('Você não tem permissão para editar este agendamento.', 'error')
            return redirect(url_for('meus_agendamentos'))
        
        # 4. Busca as listas de serviços e profissionais (para os dropdowns)
        servicos = Servico.query.all()
        profissionais = Funcionario.query.all()

        # 5. Envia o agendamento e as listas para um NOVO HTML
        return render_template('editar_agendamento.html', 
                               agendamento=agendamento, 
                               servicos=servicos, 
                               profissionais=profissionais) 
    
    # --- Rota de Editar Agendamento (RF08) - PASSO 2: Salvar a Atualização ---
    @app.route('/atualizar_agendamento/<int:agendamento_id>', methods=['POST'])
    def atualizar_agendamento(agendamento_id):
        # 1. Verifica se o cliente está logado
        if 'user_id' not in session:
            flash('Você precisa estar logado para atualizar.', 'error')
            return redirect(url_for('login'))

        # 2. Encontra o agendamento que o cliente está editando
        agendamento = Agendamento.query.get(agendamento_id)

        # 3. Verifica se ele existe e pertence ao cliente
        if not agendamento:
            flash('Agendamento não encontrado.', 'error')
            return redirect(url_for('meus_agendamentos'))
        if agendamento.id_cliente != session['user_id']:
            flash('Você não tem permissão para editar este agendamento.', 'error')
            return redirect(url_for('meus_agendamentos'))

        # 4. Pega os novos dados do formulário
        id_servico = request.form.get('servico')
        id_funcionario = request.form.get('funcionario')
        data_str = request.form.get('data')
        hora_str = request.form.get('hora')
        
        # 5. Converte data e hora
        data_agendamento = datetime.strptime(data_str, '%Y-%m-%d').date()
        hora_agendamento = datetime.strptime(hora_str, '%H:%M').time()

        # --- VERIFICAÇÃO DE CONFLITO (RF05) ---
        agendamento_existente = Agendamento.query.filter_by(
            id_funcionario=int(id_funcionario),
            data_agendamento=data_agendamento,
            hora_agendamento=hora_agendamento
        ).filter(
            # IMPORTANTE: Exclui o próprio agendamento que estamos editando da checagem
            Agendamento.id_agendamento != agendamento_id 
        ).first()

        if agendamento_existente:
            flash('ERRO (RF05): Este profissional já possui outro agendamento neste dia e horário.', 'error')
            # Redireciona de volta para a página de EDIÇÃO
            return redirect(url_for('editar_agendamento', agendamento_id=agendamento_id))

        # 6. Se passou na verificação, ATUALIZA o agendamento
        try:
            agendamento.id_servico = int(id_servico)
            agendamento.id_funcionario = int(id_funcionario)
            agendamento.data_agendamento = data_agendamento
            agendamento.hora_agendamento = hora_agendamento
            agendamento.status = 'Confirmado' # Caso esteja editando um cancelado
            
            db.session.commit() # Salva as mudanças
            flash('Agendamento atualizado com sucesso!', 'success')
            return redirect(url_for('meus_agendamentos')) # Volta para a lista
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao atualizar: {e}', 'error')
            return redirect(url_for('editar_agendamento', agendamento_id=agendamento_id))