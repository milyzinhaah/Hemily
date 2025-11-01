from flask import Flask, render_template, request, redirect, session, jsonify
import sqlite3
import hashlib
import os
from flask_cors import CORS  # Adicione esta linha

app = Flask(__name__)
app.secret_key = 'sua_chave_secreta_aqui'
app.config['DATABASE'] = 'usuarios.db'
CORS(app)  # Adicione esta linha para permitir requisições do frontend

# Criar banco de dados
def criar_banco():
    conn = sqlite3.connect(app.config['DATABASE'])
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            senha_hash TEXT NOT NULL,
            nome TEXT NOT NULL
        )
    ''')
    
    # Inserir usuário de exemplo se não existir
    senha_hash = hashlib.sha256("senha123".encode()).hexdigest()
    try:
        cursor.execute('INSERT INTO usuarios (email, senha_hash, nome) VALUES (?, ?, ?)',
                      ('usuario@exemplo.com', senha_hash, 'João Silva'))
        print("✅ Usuário de exemplo criado: usuario@exemplo.com / senha123")
    except sqlite3.IntegrityError:
        print("ℹ️ Usuário de exemplo já existe")
    
    conn.commit()
    conn.close()
    print("✅ Banco de dados criado/verificado")

# Verificar credenciais
def verificar_login(email, senha):
    conn = sqlite3.connect(app.config['DATABASE'])
    cursor = conn.cursor()
    
    senha_hash = hashlib.sha256(senha.encode()).hexdigest()
    cursor.execute('SELECT * FROM usuarios WHERE email = ? AND senha_hash = ?', 
                   (email, senha_hash))
    
    usuario = cursor.fetchone()
    conn.close()
    
    if usuario:
        print(f"✅ Login bem-sucedido para: {email}")
    else:
        print(f"❌ Login falhou para: {email}")
    
    return usuario is not None

@app.route('/')
def index():
    print("🔗 Página inicial acessada")
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        print(f"📨 Dados recebidos: {data}")
        
        email = data.get('email')
        senha = data.get('senha')
        
        if not email or not senha:
            return jsonify({'success': False, 'message': 'E-mail e senha são obrigatórios!'})
        
        if verificar_login(email, senha):
            session['usuario'] = email
            return jsonify({'success': True, 'message': 'Login bem-sucedido!'})
        else:
            return jsonify({'success': False, 'message': 'E-mail ou senha incorretos!'})
    
    except Exception as e:
        print(f"❌ Erro no servidor: {str(e)}")
        return jsonify({'success': False, 'message': f'Erro no servidor: {str(e)}'})

@app.route('/dashboard')
def dashboard():
    if 'usuario' in session:
        return f'''
        <html>
            <head>
                <title>Dashboard</title>
                <style>
                    body {{
                        background: linear-gradient(135deg, #8A05BE 0%, #3D0074 100%);
                        color: white;
                        padding: 50px;
                        text-align: center;
                        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    }}
                    .container {{
                        background: rgba(255, 255, 255, 0.1);
                        padding: 40px;
                        border-radius: 20px;
                        backdrop-filter: blur(10px);
                        max-width: 500px;
                        margin: 0 auto;
                    }}
                    a {{
                        color: white;
                        text-decoration: underline;
                        margin-top: 20px;
                        display: inline-block;
                    }}
                </style>
            </head>
            <body>
                <div class="container">
                    <h1>🎉 Bem-vindo ao Dashboard!</h1>
                    <p>Usuário: {session['usuario']}</p>
                    <a href="/logout">Sair</a>
                </div>
            </body>
        </html>
        '''
    return redirect('/')

@app.route('/logout')
def logout():
    session.pop('usuario', None)
    return redirect('/')

@app.route('/test')
def test():
    return jsonify({'status': 'OK', 'message': 'Servidor funcionando!'})

if __name__ == '__main__':
    print("🚀 Iniciando servidor Flask...")
    criar_banco()
    app.run(debug=True, host='127.0.0.1', port=5000)