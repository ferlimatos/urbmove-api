from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.security import generate_password_hash
import re
import jwt
from datetime import datetime, timedelta, timezone
from werkzeug.security import check_password_hash

app = Flask(__name__)

CORS(app)

CHAVE_SECRETA = "minha_chave_secreta"

usuarios = []
corridas = []

@app.route("/health", methods=["GET"])
def check_health():
    return jsonify ({'mensagem':'API Mobilidade urbana funcionando!'}), 200
    
@app.route("/usuarios", methods=["POST"])
def cadastrar_usuario():
    
    dados = request.get_json()
    
    #verifica se os dados recebidos é válido
    if not isinstance(dados, dict):
        return jsonify({"mensagem": "Dados inválidos"}), 400
    
    #extrai os campos do json(dados)
    nome = dados.get("nome","")
    email = dados.get("email","")
    senha = dados.get("senha","")
    confirmar_senha = dados.get("confirmar_senha","")
    
    #retirar espaços
    nome = nome.strip()
    email = email.strip().lower()
    
    #verifica se todos os campos estão preenchidos
    if not all([nome, email, senha, confirmar_senha]):
        return jsonify({"mensagem": "Todos os campos são obrigatórios"}), 400
    
    if senha != confirmar_senha:
        return jsonify({"mensagem": "As senhas não coincidem"}), 400
    
    senha_forte = (
        len(senha) >= 8
        and re.search(r"[A-Z]", senha)
        and re.search(r"[a-z]", senha)
        and re.search(r"[0-9]", senha)
        and re.search(r"[^A-Za-z0-9]", senha)
    )

    if not senha_forte:
        return jsonify({
            "erro": "A senha deve ter 8 caracteres, "
                    "maiúscula, minúscula, número e símbolo"
        }), 400
    
    
    if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        return jsonify({"mensagem": "Email inválido"}), 400

    for usuario in usuarios:
        if usuario["email"] == email:
            return jsonify({"mensagem": "Email já cadastrado"}), 409
        
    novo_usuario = {
        "id": len(usuarios) + 1,
        "nome": nome,
        "email": email,
        "senha_hash": generate_password_hash(senha)
    }

    usuarios.append(novo_usuario)

    return jsonify({"id": novo_usuario["id"],"email": novo_usuario["email"]}), 201

@app.route("/login", methods=["POST"])
def login():
    
    dados = request.get_json(silent=True) or {}

    #busca o usuário pelo email
    usuario = next(
        (u for u in usuarios if u["email"] == dados.get("email", "").strip().lower()),
        None
    )
    #verifica se email e senha estão corretos
    if (not usuario or not isinstance(dados.get("senha"), str)or not check_password_hash(usuario["senha_hash"], dados["senha"])):
        return jsonify({"erro": "Credenciais inválidas"}), 401

    #define os dados do token JWT
    payload = {
        "sub": str(usuario["id"]),
        "exp": datetime.now(timezone.utc) + timedelta(hours=2)
    }

    #assina o token usando a chave secreta
    token = jwt.encode(payload,CHAVE_SECRETA,algorithm="HS256")
    
    return jsonify({"token": token}), 200

def obter_usuario_logado():
    auth_header = request.headers.get("Authorization", "")
    
    if not auth_header.startswith("Bearer "):
        return None
    
    token = auth_header.split(" ")[1]
    
    try:
        dados_token = jwt.decode(token, CHAVE_SECRETA, algorithms=["HS256"])
        return int(dados_token["sub"])
    except jwt.PyJWTError:
        return None

@app.route("/usuarios", methods=["GET"])
def obter_perfil():
    usuario_id = obter_usuario_logado()
    
    if not usuario_id:
        return jsonify({"erro": "Token ausente, inválido ou expirado"}), 401
    
    # Busca o usuário na lista pelo ID extraído do token
    usuario = next((u for u in usuarios if u["id"] == usuario_id), None)
    
    if not usuario:
        return jsonify({"erro": "Usuário não encontrado"}), 404
    
    return jsonify({"id": usuario["id"],"nome": usuario["nome"],"email": usuario["email"]}), 200

if __name__ == "__main__":
    app.run(debug=True, port=5000)
