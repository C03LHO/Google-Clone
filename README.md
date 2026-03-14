# Google Clone — Sistema de Login e Cadastro

Mini sistema web que simula exatamente as telas de login e cadastro do Google.
Feito em Python com Flask e banco de dados SQLite.

---

## Estrutura do Projeto

```
google_clone/
├── app.py                  # Aplicação principal (rotas, banco de dados, lógica)
├── requirements.txt        # Dependências do projeto
├── usuarios.db             # Banco de dados SQLite (criado automaticamente)
└── templates/
    ├── login.html          # Tela de login — etapa 1 (e-mail)
    ├── login_senha.html    # Tela de login — etapa 2 (senha)
    ├── cadastro.html       # Tela de criação de conta
    └── home.html           # Página inicial após o login
```

---

## Como Instalar e Executar

### 1. Abra o terminal na pasta do projeto

```bash
cd c:\Users\aurel\Desktop\AntonioFudesa\google_clone
```

### 2. Crie um ambiente virtual

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

### 4. Execute o servidor

```bash
python app.py
```

### 5. Acesse no navegador

```
http://127.0.0.1:5000
```

---

## Rotas Disponíveis

| Rota | Descrição |
|------|-----------|
| `/` | Redireciona para login ou home |
| `/login` | Etapa 1 do login — digitar e-mail |
| `/login/senha` | Etapa 2 do login — digitar senha |
| `/cadastro` | Criar uma nova conta |
| `/home` | Página inicial após login (estilo Google) |
| `/logout` | Encerra a sessão |

---

## Funcionalidades

- **Login em 2 etapas** — igual ao fluxo real do Google (e-mail → senha)
- **Cadastro completo** — nome, sobrenome, e-mail, senha e confirmação
- **Banco de dados SQLite** — persistência local, arquivo `usuarios.db` criado automaticamente
- **Senhas criptografadas** — armazenadas com hash seguro via Werkzeug
- **Validação de formulários** — mensagens de erro idênticas às do Google
- **Sessão de usuário** — permanece logado ao navegar entre páginas
- **Mostrar/ocultar senha** — botão de visibilidade nos campos de senha
- **Design fiel ao Google** — cores, tipografia, layout e componentes idênticos

---

## Tecnologias Utilizadas

| Tecnologia | Função |
|------------|--------|
| Python 3 | Linguagem principal |
| Flask | Framework web |
| Flask-SQLAlchemy | ORM para o banco de dados |
| SQLite | Banco de dados local |
| Werkzeug | Hash seguro de senhas |
| HTML + CSS | Interface visual |

---

## Banco de Dados

O arquivo `usuarios.db` é criado automaticamente na primeira execução.
A tabela `usuario` contém:

| Campo | Tipo | Descrição |
|-------|------|-----------|
| id | Integer | Chave primária |
| nome | String | Primeiro nome |
| sobrenome | String | Sobrenome |
| email | String | E-mail único |
| senha_hash | String | Senha criptografada |

---

## Dependências

```
Flask==3.0.3
Flask-SQLAlchemy==3.1.1
Werkzeug==3.0.3
```
