from app import create_app

# Cria a aplicação chamando a nossa função
app = create_app()

# Executa o servidor
if __name__ == '__main__':
    app.run(debug=True)