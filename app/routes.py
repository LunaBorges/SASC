from flask import render_template, request, redirect, url_for, flash, session
from . import db  # Importa o db de __init__.py
from .models import Cliente, Servico, Funcionario, Agendamento
from datetime import datetime
from sqlalchemy import func, extract # Para fazer contagens e filtrar por Mês/Ano
from werkzeug.security import generate_password_hash, check_password_hash
from fpdf import FPDF
from flask import make_response

# --- IMPORTS PARA O RF10 ---
from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadTimeSignature
from flask import current_app # Para pegar a SECRET_KEY
# --- FIM DOS IMPORTS ---


# --- FUNÇÃO HELPER (PDF) ---
def fix_text(text):
    return str(text).encode('latin-1', 'replace').decode('latin-1')

def init_routes(app):

    @app.route('/')
    def index():
        return render_template('index.html')

    # --- ROTAS DE CLIENTE ---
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
            senha_hash = generate_password_hash(senha)
            novo_cliente = Cliente(nome=nome, email=email, telefone=telefone, senha=senha_hash)
            try:
                db.session.add(novo_cliente)
                db.session.commit()
                flash('Cadastro de cliente realizado com sucesso! Faça o login.', 'success')
                return redirect(url_for('login'))
            except Exception as e:
                db.session.rollback()
                flash(f'Erro ao cadastrar cliente: {e}', 'error')
        return render_template('cadastro_cliente.html')
    
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if 'user_id' in session:
            return redirect(url_for('servicos'))
        if request.method == 'POST':
            email = request.form.get('email')
            senha = request.form.get('senha')
            cliente = Cliente.query.filter_by(email=email).first()
            if cliente and check_password_hash(cliente.senha, senha):
                session['user_id'] = cliente.id
                session['user_name'] = cliente.nome
                flash(f'Login bem-sucedido! Bem-vindo(a), {cliente.nome}!', 'success')
                return redirect(url_for('servicos'))
            else:
                flash('E-mail ou senha incorretos. Tente novamente.', 'error')
                return redirect(url_for('login'))
        return render_template('login.html')

    @app.route('/logout')
    def logout():
        session.pop('user_id', None)
        session.pop('user_name', None)
        flash('Você saiu da sua conta.', 'success')
        return redirect(url_for('index'))

    # --- ROTAS RF10 (ESQUECI SENHA - CLIENTE) ---
    @app.route('/esqueci_senha', methods=['GET', 'POST'])
    def esqueci_senha():
        s = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
        if request.method == 'POST':
            email = request.form.get('email')
            cliente = Cliente.query.filter_by(email=email).first()
            if cliente:
                token = s.dumps(cliente.email, salt='email-reset-salt')
                reset_url = url_for('reset_senha', token=token, _external=True)
                flash(f'SIMULAÇÃO (RF10): O link de redefinição foi gerado. '
                      f'Clique aqui: <a href="{reset_url}">{reset_url}</a>', 'info')
            else:
                flash('Se este e-mail estiver cadastrado, um link será enviado.', 'info')
            return redirect(url_for('esqueci_senha'))
        return render_template('esqueci_senha.html')

    @app.route('/reset_senha/<token>', methods=['GET', 'POST'])
    def reset_senha(token):
        s = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
        try:
            email = s.loads(token, salt='email-reset-salt', max_age=3600)
        except (SignatureExpired, BadTimeSignature):
            flash('O link de redefinição é inválido ou expirou.', 'error')
            return redirect(url_for('login'))
        if request.method == 'POST':
            senha1 = request.form.get('senha1')
            senha2 = request.form.get('senha2')
            if senha1 != senha2:
                flash('As senhas não conferem. Tente novamente.', 'error')
                return redirect(url_for('reset_senha', token=token))
            cliente = Cliente.query.filter_by(email=email).first()
            if cliente:
                nova_senha_hash = generate_password_hash(senha1)
                cliente.senha = nova_senha_hash
                db.session.commit()
                flash('Sua senha foi redefinida com sucesso! Você já pode fazer login.', 'success')
                return redirect(url_for('login'))
        return render_template('reset_senha.html', token=token)
    # --- FIM DAS ROTAS (RF10) ---

    # --- ROTAS DE AGENDAMENTO (CLIENTE) ---
    @app.route('/servicos')
    def servicos():
        if 'user_id' not in session:
            flash('Você precisa estar logado para ver os serviços.', 'error')
            return redirect(url_for('login'))
        cliente_atual = Cliente.query.get(session['user_id'])
        if not cliente_atual:
            session.pop('user_id', None)
            session.pop('user_name', None)
            flash('Sua conta foi removida ou desativada. Faça o login novamente.', 'error')
            return redirect(url_for('login'))
        lista_de_servicos = Servico.query.all()
        return render_template('servicos.html', servicos=lista_de_servicos)

    @app.route('/agendar', methods=['GET', 'POST'])
    def agendar():
        if 'user_id' not in session:
            flash('Você precisa estar logado para fazer um agendamento.', 'error')
            return redirect(url_for('login'))
        cliente_atual = Cliente.query.get(session['user_id'])
        if not cliente_atual:
            session.pop('user_id', None)
            session.pop('user_name', None)
            flash('Sua conta foi removida ou desativada. Faça o login novamente.', 'error')
            return redirect(url_for('login'))
        if request.method == 'POST':
            id_servico = request.form.get('servico')
            id_funcionario = request.form.get('funcionario')
            data_str = request.form.get('data')
            hora_str = request.form.get('hora')
            data_agendamento = datetime.strptime(data_str, '%Y-%m-%d').date()
            hora_agendamento = datetime.strptime(hora_str, '%H:%M').time()
            agendamento_existente = Agendamento.query.filter_by(id_funcionario=int(id_funcionario), data_agendamento=data_agendamento, hora_agendamento=hora_agendamento).first() 
            if agendamento_existente:
                flash('ERRO (RF05): Este profissional já possui um agendamento neste dia e horário.', 'error')
                return redirect(url_for('agendar'))
            novo_agendamento = Agendamento(id_cliente=session['user_id'], id_servico=int(id_servico), id_funcionario=int(id_funcionario), data_agendamento=data_agendamento, hora_agendamento=hora_agendamento, status='Confirmado')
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
        servico_preselecionado = request.args.get('servico_id', type=int)
        return render_template('agendar.html', servicos=servicos, profissionais=profissionais, servico_preselecionado=servico_preselecionado)

    @app.route('/meus_agendamentos')
    def meus_agendamentos():
        if 'user_id' not in session:
            flash('Você precisa estar logado para ver seus agendamentos.', 'error')
            return redirect(url_for('login'))
        cliente_atual = Cliente.query.get(session['user_id'])
        if not cliente_atual:
            session.pop('user_id', None)
            session.pop('user_name', None)
            flash('Sua conta foi removida ou desativada. Faça o login novamente.', 'error')
            return redirect(url_for('login'))
        id_cliente_logado = session['user_id']
        agendamentos_do_cliente = Agendamento.query.filter_by(id_cliente=id_cliente_logado).join(Servico).join(Funcionario).add_columns(Agendamento.id_agendamento, Agendamento.data_agendamento, Agendamento.hora_agendamento, Agendamento.status, Servico.nome_servico, Funcionario.nome.label('nome_funcionario')).order_by(Agendamento.data_agendamento.desc(), Agendamento.hora_agendamento.desc()).all()
        return render_template('meus_agendamentos.html', agendamentos=agendamentos_do_cliente)

    @app.route('/cancelar_agendamento/<int:agendamento_id>', methods=['POST'])
    def cancelar_agendamento(agendamento_id):
        if 'user_id' not in session:
            flash('Você precisa estar logado para cancelar.', 'error')
            return redirect(url_for('login'))
        cliente_atual = Cliente.query.get(session['user_id'])
        if not cliente_atual:
            session.pop('user_id', None)
            session.pop('user_name', None)
            flash('Sua conta foi removida ou desativada. Faça o login novamente.', 'error')
            return redirect(url_for('login'))
        agendamento_para_cancelar = Agendamento.query.get(agendamento_id)
        if not agendamento_para_cancelar:
            flash('Agendamento não encontrado.', 'error')
        elif agendamento_para_cancelar.id_cliente != session['user_id']:
            flash('Você não tem permissão para cancelar este agendamento.', 'error')
        else:
            try:
                agendamento_para_cancelar.status = 'Cancelado pelo Cliente'
                db.session.commit()
                flash('Agendamento cancelado com sucesso.', 'success')
            except Exception as e:
                db.session.rollback()
                flash(f'Erro ao cancelar: {e}', 'error')
        return redirect(url_for('meus_agendamentos'))

    @app.route('/editar_agendamento/<int:agendamento_id>', methods=['GET'])
    def editar_agendamento(agendamento_id):
        if 'user_id' not in session:
            flash('Você precisa estar logado para editar.', 'error')
            return redirect(url_for('login'))
        cliente_atual = Cliente.query.get(session['user_id'])
        if not cliente_atual:
            session.pop('user_id', None)
            session.pop('user_name', None)
            flash('Sua conta foi removida ou desativada. Faça o login novamente.', 'error')
            return redirect(url_for('login'))
        agendamento = Agendamento.query.get(agendamento_id)
        if not agendamento:
            flash('Agendamento não encontrado.', 'error')
            return redirect(url_for('meus_agendamentos'))
        if agendamento.id_cliente != session['user_id']:
            flash('Você não tem permissão para editar este agendamento.', 'error')
            return redirect(url_for('meus_agendamentos'))
        servicos = Servico.query.all()
        profissionais = Funcionario.query.all()
        return render_template('editar_agendamento.html', 
                               agendamento=agendamento, 
                               servicos=servicos, 
                               profissionais=profissionais)

    @app.route('/atualizar_agendamento/<int:agendamento_id>', methods=['POST'])
    def atualizar_agendamento(agendamento_id):
        if 'user_id' not in session:
            flash('Você precisa estar logado para atualizar.', 'error')
            return redirect(url_for('login'))
        cliente_atual = Cliente.query.get(session['user_id'])
        if not cliente_atual:
            session.pop('user_id', None)
            session.pop('user_name', None)
            flash('Sua conta foi removida ou desativada. Faça o login novamente.', 'error')
            return redirect(url_for('login'))
        agendamento = Agendamento.query.get(agendamento_id)
        if not agendamento:
            flash('Agendamento não encontrado.', 'error')
            return redirect(url_for('meus_agendamentos'))
        if agendamento.id_cliente != session['user_id']:
            flash('Você não tem permissão para editar este agendamento.', 'error')
            return redirect(url_for('meus_agendamentos'))
        id_servico = request.form.get('servico')
        id_funcionario = request.form.get('funcionario')
        data_str = request.form.get('data')
        hora_str = request.form.get('hora')
        data_agendamento = datetime.strptime(data_str, '%Y-%m-%d').date()
        hora_agendamento = datetime.strptime(hora_str, '%H:%M').time()
        agendamento_existente = Agendamento.query.filter_by(id_funcionario=int(id_funcionario), data_agendamento=data_agendamento, hora_agendamento=hora_agendamento).filter(Agendamento.id_agendamento != agendamento_id).first()
        if agendamento_existente:
            flash('ERRO (RF05): Este profissional já possui outro agendamento neste dia e horário.', 'error')
            return redirect(url_for('editar_agendamento', agendamento_id=agendamento_id))
        try:
            agendamento.id_servico = int(id_servico)
            agendamento.id_funcionario = int(id_funcionario)
            agendamento.data_agendamento = data_agendamento
            agendamento.hora_agendamento = hora_agendamento
            agendamento.status = 'Confirmado'
            db.session.commit()
            flash('Agendamento atualizado com sucesso!', 'success')
            return redirect(url_for('meus_agendamentos'))
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao atualizar: {e}', 'error')
            return redirect(url_for('editar_agendamento', agendamento_id=agendamento_id))

    # --- ROTAS DE ADMINISTRAÇÃO ---

    @app.route('/cadastro_servico', methods=['GET', 'POST'])
    def cadastro_servico():
        if 'admin_id' not in session:
            flash('Você não tem permissão para acessar esta página.', 'error')
            return redirect(url_for('admin_login'))
        if request.method == 'POST':
            nome_servico = request.form.get('nome_servico')
            duracao = request.form.get('duracao')
            novo_servico = Servico(nome_servico=nome_servico, duracao=int(duracao) if duracao else None)
            try:
                db.session.add(novo_servico)
                db.session.commit()
                flash('Serviço cadastrado com sucesso!', 'success')
                return redirect(url_for('cadastro_servico'))
            except Exception as e:
                db.session.rollback()
                flash(f'Erro ao cadastrar serviço: {e}', 'error')
        return render_template('cadastro_servico.html')
    
    @app.route('/cadastro_profissional', methods=['GET', 'POST'])
    def cadastro_profissional():
        # (A trava está desativada para criar o primeiro admin)
        # if 'admin_id' not in session:
        #     flash('Você não tem permissão para acessar esta página.', 'error')
        #     return redirect(url_for('admin_login'))
        if request.method == 'POST':
            nome = request.form.get('nome')
            email = request.form.get('email')
            senha = request.form.get('senha')
            especialidade = request.form.get('especialidade')
            telefone = request.form.get('telefone')
            profissional_existente = Funcionario.query.filter_by(email=email).first()
            if profissional_existente:
                flash('Este e-mail já está cadastrado para outro profissional.', 'error')
                return redirect(url_for('cadastro_profissional'))
            senha_hash = generate_password_hash(senha)
            novo_profissional = Funcionario(nome=nome, email=email, senha=senha_hash, especialidade=especialidade, telefone=telefone)
            try:
                db.session.add(novo_profissional)
                db.session.commit()
                flash('Profissional cadastrado com sucesso!', 'success')
                return redirect(url_for('admin_login'))
            except Exception as e:
                db.session.rollback()
                flash(f'Erro ao cadastrar profissional: {e}', 'error')
        return render_template('cadastro_profissional.html')

    @app.route('/admin_login', methods=['GET', 'POST'])
    def admin_login():
        if 'admin_id' in session:
            return redirect(url_for('agenda_completa'))
        if request.method == 'POST':
            email = request.form.get('email')
            senha = request.form.get('senha')
            profissional = Funcionario.query.filter_by(email=email).first()
            if profissional and check_password_hash(profissional.senha, senha):
                session['admin_id'] = profissional.id_funcionario
                session['admin_name'] = profissional.nome
                flash(f'Login de admin bem-sucedido! Bem-vindo(a), {profissional.nome}!', 'success')
                return redirect(url_for('agenda_completa'))
            else:
                flash('E-mail ou senha de administrador incorretos.', 'error')
                return redirect(url_for('admin_login'))
        return render_template('admin_login.html')

    @app.route('/admin_logout')
    def admin_logout():
        session.pop('admin_id', None)
        session.pop('admin_name', None)
        flash('Você saiu da sua conta de administrador.', 'success')
        return redirect(url_for('index'))

    # --- NOVAS ROTAS PARA "ESQUECI SENHA" DO ADMIN ---
    @app.route('/admin/esqueci_senha', methods=['GET', 'POST'])
    def admin_esqueci_senha():
        s = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
        if request.method == 'POST':
            email = request.form.get('email')
            # Procura um PROFISSIONAL/ADMIN
            profissional = Funcionario.query.filter_by(email=email).first()

            if profissional:
                # Usa um 'salt' (segredo) diferente para o admin
                token = s.dumps(profissional.email, salt='admin-reset-salt')
                reset_url = url_for('admin_reset_senha', token=token, _external=True)
                
                flash(f'SIMULAÇÃO (ADMIN): O link de redefinição foi gerado. '
                      f'Clique aqui: <a href="{reset_url}">{reset_url}</a>', 'info')
            else:
                flash('Se este e-mail estiver cadastrado, um link será enviado.', 'info')
            
            return redirect(url_for('admin_esqueci_senha'))
        
        # Reutiliza o template do cliente, mas a rota é de admin
        return render_template('admin_esqueci_senha.html')

    @app.route('/admin/reset_senha/<token>', methods=['GET', 'POST'])
    def admin_reset_senha(token):
        s = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
        try:
            # Tenta decodificar o token com o 'salt' do admin
            email = s.loads(token, salt='admin-reset-salt', max_age=3600)
        
        except (SignatureExpired, BadTimeSignature):
            flash('O link de redefinição é inválido ou expirou.', 'error')
            return redirect(url_for('admin_login'))

        if request.method == 'POST':
            senha1 = request.form.get('senha1')
            senha2 = request.form.get('senha2')

            if senha1 != senha2:
                flash('As senhas não conferem. Tente novamente.', 'error')
                return redirect(url_for('admin_reset_senha', token=token))
            
            # Encontra o PROFISSIONAL/ADMIN
            profissional = Funcionario.query.filter_by(email=email).first()
            if profissional:
                nova_senha_hash = generate_password_hash(senha1)
                profissional.senha = nova_senha_hash
                db.session.commit()
                flash('Sua senha de admin foi redefinida com sucesso! Você já pode fazer login.', 'success')
                return redirect(url_for('admin_login'))

        # Reutiliza o template do cliente
        return render_template('admin_reset_senha.html', token=token)
    # --- FIM DAS ROTAS DO ADMIN RF10 ---

    @app.route('/admin/gerenciar_servicos')
    def gerenciar_servicos():
        if 'admin_id' not in session:
            flash('Você não tem permissão para acessar esta página.', 'error')
            return redirect(url_for('admin_login'))
        try:
            lista_de_servicos = Servico.query.all()
        except Exception as e:
            flash(f'Erro ao carregar serviços: {e}', 'error')
            lista_de_servicos = []
        return render_template('gerenciar_servicos.html', servicos=lista_de_servicos)

    @app.route('/admin/excluir_servico/<int:servico_id>', methods=['POST'])
    def excluir_servico(servico_id):
        if 'admin_id' not in session:
            flash('Você não tem permissão para esta ação.', 'error')
            return redirect(url_for('admin_login'))
        servico_para_excluir = Servico.query.get(servico_id)
        if servico_para_excluir:
            try:
                Agendamento.query.filter_by(id_servico=servico_id).delete()
                db.session.delete(servico_para_excluir)
                db.session.commit()
                flash('Serviço e seus agendamentos foram excluídos com sucesso.', 'success')
            except Exception as e:
                db.session.rollback()
                flash(f'Erro ao excluir serviço: {e}', 'error')
        else:
            flash('Serviço não encontrado.', 'error')
        return redirect(url_for('gerenciar_servicos'))
    
    @app.route('/admin/editar_servico/<int:servico_id>', methods=['GET'])
    def editar_servico(servico_id):
        if 'admin_id' not in session:
            flash('Você não tem permissão para esta ação.', 'error')
            return redirect(url_for('admin_login'))
        servico = Servico.query.get(servico_id)
        if not servico:
            flash('Serviço não encontrado.', 'error')
            return redirect(url_for('gerenciar_servicos'))
        return render_template('editar_servico.html', servico=servico)

    @app.route('/admin/atualizar_servico/<int:servico_id>', methods=['POST'])
    def atualizar_servico(servico_id):
        if 'admin_id' not in session:
            flash('Você não tem permissão para esta ação.', 'error')
            return redirect(url_for('admin_login'))
        servico = Servico.query.get(servico_id)
        if not servico:
            flash('Serviço não encontrado.', 'error')
            return redirect(url_for('gerenciar_servicos'))
        nome_servico = request.form.get('nome_servico')
        duracao = request.form.get('duracao')
        try:
            servico.nome_servico = nome_servico
            servico.duracao = int(duracao) if duracao else None
            db.session.commit()
            flash('Serviço atualizado com sucesso!', 'success')
            return redirect(url_for('gerenciar_servicos'))
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao atualizar serviço: {e}', 'error')
            return redirect(url_for('editar_servico', servico_id=servico_id))
    
    # --- ROTA DA SUA COLEGA (RF09) ---
    @app.route('/admin/gerenciar_usuarios')
    def gerenciar_usuarios():
        if 'admin_id' not in session:
            flash('Você não tem permissão para acessar esta página.', 'error')
            return redirect(url_for('admin_login'))
        try:
            lista_de_clientes = Cliente.query.all()
        except Exception as e:
            flash(f'Erro ao carregar clientes: {e}', 'error')
            lista_de_clientes = []
        return render_template('gerenciar_usuarios.html', clientes=lista_de_clientes)

    @app.route('/admin/excluir_usuario/<int:cliente_id>', methods=['POST'])
    def excluir_usuario(cliente_id):
        if 'admin_id' not in session:
            flash('Você não tem permissão para esta ação.', 'error')
            return redirect(url_for('admin_login'))
        cliente_para_excluir = Cliente.query.get(cliente_id)
        if cliente_para_excluir:
            try:
                Agendamento.query.filter_by(id_cliente=cliente_id).delete()
                db.session.delete(cliente_para_excluir)
                db.session.commit()
                flash('Cliente e seus agendamentos foram excluídos com sucesso.', 'success')
            except Exception as e:
                db.session.rollback()
                flash(f'Erro ao excluir cliente: {e}', 'error')
        else:
            flash('Cliente não encontrado.', 'error')
        return redirect(url_for('gerenciar_usuarios'))
    
    # --- NOSSAS NOVAS ROTAS (Gerenciar Profissionais) ---
    @app.route('/admin/gerenciar_profissionais')
    def gerenciar_profissionais():
        if 'admin_id' not in session:
            flash('Você não tem permissão para acessar esta página.', 'error')
            return redirect(url_for('admin_login'))
        try:
            lista_de_profissionais = Funcionario.query.all()
        except Exception as e:
            flash(f'Erro ao carregar profissionais: {e}', 'error')
            lista_de_profissionais = []
        return render_template('gerenciar_profissionais.html', profissionais=lista_de_profissionais)

    @app.route('/admin/excluir_profissional/<int:profissional_id>', methods=['POST'])
    def excluir_profissional(profissional_id):
        if 'admin_id' not in session:
            flash('Você não tem permissão para esta ação.', 'error')
            return redirect(url_for('admin_login'))
        if profissional_id == session['admin_id']:
            flash('Erro: Você não pode excluir sua própria conta de administrador!', 'error')
            return redirect(url_for('gerenciar_profissionais'))
        profissional_para_excluir = Funcionario.query.get(profissional_id)
        if profissional_para_excluir:
            try:
                Agendamento.query.filter_by(id_funcionario=profissional_id).delete()
                db.session.delete(profissional_para_excluir)
                db.session.commit()
                flash('Profissional e seus agendamentos foram excluídos com sucesso.', 'success')
            except Exception as e:
                db.session.rollback()
                flash(f'Erro ao excluir profissional: {e}', 'error')
        else:
            flash('Profissional não encontrado.', 'error')
        return redirect(url_for('gerenciar_profissionais'))
    
    @app.route('/admin/editar_profissional/<int:profissional_id>', methods=['GET'])
    def editar_profissional(profissional_id):
        if 'admin_id' not in session:
            flash('Você não tem permissão para esta ação.', 'error')
            return redirect(url_for('admin_login'))
        profissional = Funcionario.query.get(profissional_id)
        if not profissional:
            flash('Profissional não encontrado.', 'error')
            return redirect(url_for('gerenciar_profissionais'))
        return render_template('editar_profissional.html', profissional=profissional)

    @app.route('/admin/atualizar_profissional/<int:profissional_id>', methods=['POST'])
    def atualizar_profissional(profissional_id):
        if 'admin_id' not in session:
            flash('Você não tem permissão para esta ação.', 'error')
            return redirect(url_for('admin_login'))
        profissional = Funcionario.query.get(profissional_id)
        if not profissional:
            flash('Profissional não encontrado.', 'error')
            return redirect(url_for('gerenciar_profissionais'))
        nome = request.form.get('nome')
        email = request.form.get('email')
        especialidade = request.form.get('especialidade')
        telefone = request.form.get('telefone')
        email_existente = Funcionario.query.filter(Funcionario.email == email, Funcionario.id_funcionario != profissional_id).first()
        if email_existente:
            flash('Este e-mail já está em uso por outro profissional.', 'error')
            return redirect(url_for('editar_profissional', profissional_id=profissional_id))
        try:
            profissional.nome = nome
            profissional.email = email
            profissional.especialidade = especialidade
            profissional.telefone = telefone
            db.session.commit()
            flash('Profissional atualizado com sucesso!', 'success')
            return redirect(url_for('gerenciar_profissionais'))
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao atualizar profissional: {e}', 'error')
            return redirect(url_for('editar_profissional', profissional_id=profissional_id))

    # --- ROTA DE RELATÓRIOS (ADMIN) ---
    
    @app.route('/admin/relatorios')
    def relatorios():
        if 'admin_id' not in session:
            flash('Você não tem permissão para acessar esta página.', 'error')
            return redirect(url_for('admin_login'))
        hoje = datetime.utcnow()
        mes_atual = hoje.month
        ano_atual = hoje.year
        agendamentos_por_servico = db.session.query(
            Servico.nome_servico,
            func.count(Agendamento.id_agendamento).label('total')
        ).join(
            Agendamento, Servico.id_servico == Agendamento.id_servico
        ).filter(
            extract('month', Agendamento.data_agendamento) == mes_atual,
            extract('year', Agendamento.data_agendamento) == ano_atual,
            Agendamento.status == 'Confirmado'
        ).group_by(
            Servico.nome_servico
        ).order_by(
            func.count(Agendamento.id_agendamento).desc()
        ).all()
        total_cancelamentos = Agendamento.query.filter(
            extract('month', Agendamento.data_agendamento) == mes_atual,
            extract('year', Agendamento.data_agendamento) == ano_atual,
            Agendamento.status == 'Cancelado pelo Admin'
        ).count() + Agendamento.query.filter(
            extract('month', Agendamento.data_agendamento) == mes_atual,
            extract('year', Agendamento.data_agendamento) == ano_atual,
            Agendamento.status == 'Cancelado pelo Cliente'
        ).count()
        total_agendamentos_mes = Agendamento.query.filter(
            extract('month', Agendamento.data_agendamento) == mes_atual,
            extract('year', Agendamento.data_agendamento) == ano_atual,
            Agendamento.status == 'Confirmado'
        ).count()
        return render_template('relatorios.html',
                               agendamentos_por_servico=agendamentos_por_servico,
                               total_cancelamentos=total_cancelamentos,
                               total_agendamentos_mes=total_agendamentos_mes,
                               mes=mes_atual,
                               ano=ano_atual)

    # --- Rota para Gerar PDF do Relatório (ADMIN) (Tabela 11) ---
    @app.route('/admin/relatorios/pdf')
    def relatorio_pdf():
        if 'admin_id' not in session:
            flash('Você não tem permissão para acessar esta página.', 'error')
            return redirect(url_for('admin_login'))
        
        # --- (Pega os mesmos dados da rota de relatórios) ---
        hoje = datetime.utcnow()
        mes_atual = hoje.month
        ano_atual = hoje.year
        agendamentos_por_servico = db.session.query(
            Servico.nome_servico,
            func.count(Agendamento.id_agendamento).label('total')
        ).join(
            Agendamento, Servico.id_servico == Agendamento.id_servico
        ).filter(
            extract('month', Agendamento.data_agendamento) == mes_atual,
            extract('year', Agendamento.data_agendamento) == ano_atual,
            Agendamento.status == 'Confirmado'
        ).group_by(
            Servico.nome_servico
        ).order_by(
            func.count(Agendamento.id_agendamento).desc()
        ).all()
        total_cancelamentos = Agendamento.query.filter(
            extract('month', Agendamento.data_agendamento) == mes_atual,
            extract('year', Agendamento.data_agendamento) == ano_atual,
            Agendamento.status == 'Cancelado pelo Admin'
        ).count() + Agendamento.query.filter(
            extract('month', Agendamento.data_agendamento) == mes_atual,
            extract('year', Agendamento.data_agendamento) == ano_atual,
            Agendamento.status == 'Cancelado pelo Cliente'
        ).count()
        total_agendamentos_mes = Agendamento.query.filter(
            extract('month', Agendamento.data_agendamento) == mes_atual,
            extract('year', Agendamento.data_agendamento) == ano_atual,
            Agendamento.status == 'Confirmado'
        ).count()

        # --- CORREÇÃO DO PDF (Plano M - O mais simples) ---
        
        # Função helper para consertar acentos para o FPDF
        def fix_text(text):
            return str(text).encode('latin-1', 'replace').decode('latin-1')

        pdf = FPDF()
        pdf.add_page()
        pdf.set_font('Helvetica', 'B', 16) # Usa 'Helvetica' (padrão)
        
        pdf.cell(0, 10, fix_text('Relatório de Agendamentos SASC'), 0, 1, 'C')
        pdf.set_font('Helvetica', '', 12)
        pdf.cell(0, 10, fix_text(f'Relatório referente ao Mês/Ano: {mes_atual}/{ano_atual}'), 0, 1, 'C')
        pdf.ln(10)

        pdf.set_font('Helvetica', 'B', 12)
        pdf.cell(0, 10, fix_text('Resumo do Mês'), 0, 1)
        pdf.set_font('Helvetica', '', 12)
        pdf.cell(0, 10, fix_text(f"Total de Agendamentos Confirmados: {total_agendamentos_mes}"), 0, 1)
        pdf.cell(0, 10, fix_text(f"Total de Cancelamentos: {total_cancelamentos}"), 0, 1)
        pdf.ln(10)

        pdf.set_font('Helvetica', 'B', 12)
        pdf.cell(0, 10, fix_text('Agendamentos por Serviço (Confirmados)'), 0, 1)
        
        if agendamentos_por_servico:
            pdf.set_font('Helvetica', 'B', 10)
            pdf.cell(100, 10, fix_text('Nome do Serviço'), 1, 0, 'C')
            pdf.cell(50, 10, fix_text('Quantidade'), 1, 1, 'C')
            
            pdf.set_font('Helvetica', '', 10)
            for servico in agendamentos_por_servico:
                pdf.cell(100, 10, fix_text(servico.nome_servico), 1, 0)
                pdf.cell(50, 10, fix_text(str(servico.total)), 1, 1, 'C')
        else:
            pdf.set_font('Helvetica', '', 12)
            pdf.cell(0, 10, fix_text("Nenhum agendamento confirmado este mês."), 0, 1)

        # 4. Envia o PDF para o Navegador
        response = make_response(pdf.output(dest='S'))
        response.headers.set('Content-Disposition', f'attachment; filename=relatorio_SASC_{ano_atual}_{mes_atual}.pdf')
        response.headers.set('Content-Type', 'application/pdf')
        return response
    
    # --- Rota para o Admin Cancelar Agendamento (Tabela 10) ---
    @app.route('/admin/cancelar_agendamento/<int:agendamento_id>', methods=['POST'])
    def admin_cancelar_agendamento(agendamento_id):
        if 'admin_id' not in session:
            flash('Você não tem permissão para esta ação.', 'error')
            return redirect(url_for('admin_login'))
        agendamento_para_cancelar = Agendamento.query.get(agendamento_id)
        if agendamento_para_cancelar:
            try:
                agendamento_para_cancelar.status = 'Cancelado pelo Admin'
                db.session.commit()
                flash('Agendamento cancelado pelo administrador.', 'success')
            except Exception as e:
                db.session.rollback()
                flash(f'Erro ao cancelar agendamento: {e}', 'error')
        else:
            flash('Agendamento não encontrado.', 'error')
        return redirect(url_for('agenda_completa'))

    # --- Rota de Agenda Completa (ADMIN) (Tabela 10) ---
    @app.route('/admin/agenda_completa')
    def agenda_completa():
        if 'admin_id' not in session:
            flash('Você não tem permissão para acessar esta página.', 'error')
            return redirect(url_for('admin_login'))
        try:
            agendamentos_confirmados = Agendamento.query.filter_by(status='Confirmado')\
                                                   .join(Cliente)\
                                                   .join(Servico)\
                                                   .join(Funcionario)\
                                                   .add_columns(
                                                       Agendamento.id_agendamento,
                                                       Agendamento.data_agendamento,
                                                       Agendamento.hora_agendamento,
                                                       Cliente.nome.label('nome_cliente'),
                                                       Servico.nome_servico,
                                                       Funcionario.nome.label('nome_funcionario')
                                                   )\
                                                   .order_by(Agendamento.data_agendamento.asc(), Agendamento.hora_agendamento.asc())\
                                                   .all()
        except Exception as e:
            flash(f'Erro ao carregar a agenda: {e}', 'error')
            agendamentos_confirmados = []
        return render_template('admin_agenda_completa.html', agendamentos=agendamentos_confirmados)

    # --- FIM DO init_routes ---
    # (NENHUM CÓDIGO DEVE VIR DEPOIS DESTE PONTO, EXCETO SE ESTIVER FORA DA FUNÇÃO)