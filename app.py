from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import text
import os

app = Flask(__name__)
app.secret_key = 'chave_secreta_google_clone_2024'

# Banco de dados SQLite
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(BASE_DIR, 'usuarios.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

PERGUNTAS_SEGURANCA = [
    "Qual o nome do seu primeiro animal de estimação?",
    "Qual o nome da sua escola primária?",
    "Em qual cidade você nasceu?",
    "Qual o nome do seu melhor amigo de infância?",
    "Qual era o modelo do primeiro carro da sua família?",
    "Qual o apelido da sua mãe?",
    "Qual o nome do seu personagem favorito de infância?",
]


# Modelo de usuário
class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    sobrenome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    senha_hash = db.Column(db.String(256), nullable=False)
    pergunta_seguranca = db.Column(db.String(200), nullable=True)
    resposta_hash = db.Column(db.String(256), nullable=True)

    def definir_senha(self, senha):
        self.senha_hash = generate_password_hash(senha)

    def verificar_senha(self, senha):
        return check_password_hash(self.senha_hash, senha)

    def definir_resposta(self, resposta):
        self.resposta_hash = generate_password_hash(resposta.lower().strip())

    def verificar_resposta(self, resposta):
        if not self.resposta_hash:
            return False
        return check_password_hash(self.resposta_hash, resposta.lower().strip())


# Cria as tabelas e migra colunas novas se necessário
with app.app_context():
    db.create_all()
    with db.engine.connect() as conn:
        colunas = [row[1] for row in conn.execute(text("PRAGMA table_info(usuario)")).fetchall()]
        if 'pergunta_seguranca' not in colunas:
            conn.execute(text("ALTER TABLE usuario ADD COLUMN pergunta_seguranca VARCHAR(200)"))
            conn.commit()
        if 'resposta_hash' not in colunas:
            conn.execute(text("ALTER TABLE usuario ADD COLUMN resposta_hash VARCHAR(256)"))
            conn.commit()


# Rota principal — redireciona para login
@app.route('/')
def index():
    if 'usuario_id' in session:
        return redirect(url_for('home'))
    return redirect(url_for('login'))


# Login — etapa 1: e-mail
@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'usuario_id' in session:
        return redirect(url_for('home'))

    erro = None

    if request.method == 'POST':
        email = request.form.get('email', '').strip()

        if not email:
            erro = 'Digite um endereço de e-mail.'
        elif '@' not in email:
            erro = 'Digite um endereço de e-mail válido.'
        else:
            usuario = Usuario.query.filter_by(email=email).first()
            if not usuario:
                erro = 'Não foi possível encontrar sua Conta do Google.'
            else:
                session['login_email'] = email
                return redirect(url_for('login_senha'))

    return render_template('login.html', erro=erro)


# Login — etapa 2: senha
@app.route('/login/senha', methods=['GET', 'POST'])
def login_senha():
    if 'usuario_id' in session:
        return redirect(url_for('home'))

    email = session.get('login_email')
    if not email:
        return redirect(url_for('login'))

    usuario = Usuario.query.filter_by(email=email).first()
    if not usuario:
        return redirect(url_for('login'))

    erro = None

    if request.method == 'POST':
        senha = request.form.get('senha', '')

        if not senha:
            erro = 'Digite uma senha.'
        elif not usuario.verificar_senha(senha):
            erro = 'Senha incorreta. Tente novamente.'
        else:
            session.pop('login_email', None)
            session['usuario_id'] = usuario.id
            session['usuario_nome'] = usuario.nome
            session['usuario_email'] = usuario.email
            return redirect(url_for('home'))

    nome_exibicao = usuario.nome + ' ' + usuario.sobrenome
    return render_template('login_senha.html', email=email, nome=nome_exibicao, erro=erro)


# Cadastro
@app.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    if 'usuario_id' in session:
        return redirect(url_for('home'))

    erros = {}

    if request.method == 'POST':
        nome = request.form.get('nome', '').strip()
        sobrenome = request.form.get('sobrenome', '').strip()
        email = request.form.get('email', '').strip()
        senha = request.form.get('senha', '')
        confirmar_senha = request.form.get('confirmar_senha', '')
        pergunta = request.form.get('pergunta_seguranca', '').strip()
        resposta = request.form.get('resposta_seguranca', '').strip()

        if not nome:
            erros['nome'] = 'Digite seu nome.'
        if not sobrenome:
            erros['sobrenome'] = 'Digite seu sobrenome.'
        if not email:
            erros['email'] = 'Digite um endereço de e-mail.'
        elif '@' not in email or '.' not in email:
            erros['email'] = 'Digite um endereço de e-mail válido.'
        elif Usuario.query.filter_by(email=email).first():
            erros['email'] = 'Esse endereço de e-mail já está em uso.'
        if not senha:
            erros['senha'] = 'Digite uma senha.'
        elif len(senha) < 8:
            erros['senha'] = 'Use 8 caracteres ou mais na senha.'
        if not confirmar_senha:
            erros['confirmar_senha'] = 'Confirme sua senha.'
        elif senha != confirmar_senha:
            erros['confirmar_senha'] = 'As senhas não coincidem.'
        if not pergunta or pergunta not in PERGUNTAS_SEGURANCA:
            erros['pergunta_seguranca'] = 'Selecione uma pergunta de segurança.'
        if not resposta:
            erros['resposta_seguranca'] = 'Digite uma resposta.'
        elif len(resposta) < 3:
            erros['resposta_seguranca'] = 'A resposta deve ter pelo menos 3 caracteres.'

        if not erros:
            novo_usuario = Usuario(nome=nome, sobrenome=sobrenome, email=email)
            novo_usuario.definir_senha(senha)
            novo_usuario.pergunta_seguranca = pergunta
            novo_usuario.definir_resposta(resposta)
            db.session.add(novo_usuario)
            db.session.commit()

            session['usuario_id'] = novo_usuario.id
            session['usuario_nome'] = novo_usuario.nome
            session['usuario_email'] = novo_usuario.email
            return redirect(url_for('home'))

    return render_template('cadastro.html', erros=erros, form=request.form,
                           perguntas=PERGUNTAS_SEGURANCA)


# Recuperação de senha — etapa 1: e-mail
@app.route('/recuperar-senha', methods=['GET', 'POST'])
def recuperar_senha():
    erro = None

    if request.method == 'POST':
        email = request.form.get('email', '').strip()

        if not email:
            erro = 'Digite um endereço de e-mail.'
        else:
            usuario = Usuario.query.filter_by(email=email).first()
            if not usuario:
                erro = 'Não foi possível encontrar uma conta com esse e-mail.'
            elif not usuario.pergunta_seguranca:
                erro = 'Esta conta não possui pergunta de segurança cadastrada.'
            else:
                session['recovery_email'] = email
                return redirect(url_for('recuperar_pergunta'))

    return render_template('recuperar_senha.html', erro=erro)


# Recuperação de senha — etapa 2: pergunta de segurança
@app.route('/recuperar-senha/pergunta', methods=['GET', 'POST'])
def recuperar_pergunta():
    email = session.get('recovery_email')
    if not email:
        return redirect(url_for('recuperar_senha'))

    usuario = Usuario.query.filter_by(email=email).first()
    if not usuario:
        return redirect(url_for('recuperar_senha'))

    erro = None

    if request.method == 'POST':
        resposta = request.form.get('resposta', '').strip()

        if not resposta:
            erro = 'Digite sua resposta.'
        elif not usuario.verificar_resposta(resposta):
            erro = 'Resposta incorreta. Tente novamente.'
        else:
            session['recovery_ok'] = True
            return redirect(url_for('recuperar_nova_senha'))

    return render_template('recuperar_pergunta.html',
                           pergunta=usuario.pergunta_seguranca,
                           email=email,
                           erro=erro)


# Recuperação de senha — etapa 3: nova senha
@app.route('/recuperar-senha/nova-senha', methods=['GET', 'POST'])
def recuperar_nova_senha():
    email = session.get('recovery_email')
    if not email or not session.get('recovery_ok'):
        return redirect(url_for('recuperar_senha'))

    usuario = Usuario.query.filter_by(email=email).first()
    if not usuario:
        return redirect(url_for('recuperar_senha'))

    erros = {}

    if request.method == 'POST':
        nova_senha = request.form.get('nova_senha', '')
        confirmar = request.form.get('confirmar_senha', '')

        if not nova_senha:
            erros['nova_senha'] = 'Digite a nova senha.'
        elif len(nova_senha) < 8:
            erros['nova_senha'] = 'Use 8 caracteres ou mais na senha.'
        if not confirmar:
            erros['confirmar_senha'] = 'Confirme a nova senha.'
        elif nova_senha != confirmar:
            erros['confirmar_senha'] = 'As senhas não coincidem.'

        if not erros:
            usuario.definir_senha(nova_senha)
            db.session.commit()
            session.pop('recovery_email', None)
            session.pop('recovery_ok', None)
            return redirect(url_for('login_senha_recuperada'))

    return render_template('recuperar_nova_senha.html', erros=erros)


# Confirmação de senha redefinida
@app.route('/login/senha-recuperada')
def login_senha_recuperada():
    return render_template('login.html', erro=None, sucesso='Senha redefinida com sucesso! Faça login.')


# Página inicial após login
@app.route('/home')
def home():
    if 'usuario_id' not in session:
        return redirect(url_for('login'))
    return render_template('home.html',
                           nome=session.get('usuario_nome'),
                           email=session.get('usuario_email'))


# Logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


if __name__ == '__main__':
    app.run(debug=True, port=5000)
