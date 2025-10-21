from flask import render_template

def init_routes(app):

    @app.route('/')
    def index():
        # Isso vai carregar seu arquivo 'index.html'
        return render_template('index.html')

    # Outras rotas (login, cadastro, etc.) virão aqui