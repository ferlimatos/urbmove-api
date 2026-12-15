from flask import Blueprint, request, jsonify
from dados import corridas
from auth.autenticacao import obter_usuario_logado

corridas_bp = Blueprint("corridas", __name__)


@corridas_bp.route("/corridas", methods=["POST"])
def solicitar_corrida():
    usuario_id = obter_usuario_logado()
    if not usuario_id:
        return jsonify({"erro": "Token ausente, inválido ou expirado"}), 401

    # verifica se já existe corrida "em andamento" para este usuário
    corrida_ativa = any(
        c["usuario_id"] == usuario_id and c["status"] == "EM_ANDAMENTO"
        for c in corridas
    )
    if corrida_ativa:
        return jsonify({"erro": "Você já possui uma corrida em andamento"}), 409

    # validação dados
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return jsonify({"erro": "Dados inválidos"}), 400

    origem = str(dados.get("origem", "")).strip()
    destino = str(dados.get("destino", "")).strip()

    if not origem or not destino:
        return jsonify({"erro": "Origem e destino são obrigatórios"}), 400

    # verifica se a distância é um número
    try:
        distancia_km = float(dados.get("distancia_km", 0))
        if distancia_km <= 0:
            raise ValueError()
    except (ValueError, TypeError):
        return jsonify({"erro": "A distância em km deve ser um número positivo"}), 400
    
    # calcular corrida: valor = 5.00 + (distancia_km * 2.50)
    valor = round(5.00 + (float(distancia_km) * 2.50), 2)

    nova_corrida = {
        "id": len(corridas) + 1,
        "usuario_id": usuario_id,
        "origem": origem,
        "destino": destino,
        "distancia_km": float(distancia_km),
        "valor": valor,
        "status": "EM_ANDAMENTO"
    }

    corridas.append(nova_corrida)

    return jsonify(nova_corrida), 201


@corridas_bp.route("/corridas", methods=["GET"])
def listar_corridas():
    usuario_id = obter_usuario_logado()
    if not usuario_id:
        return jsonify({"erro": "Token ausente, inválido ou expirado"}), 401

    minhas_corridas = [c for c in corridas if c["usuario_id"] == usuario_id]

    return jsonify(minhas_corridas), 200


@corridas_bp.route("/corridas", methods=["PATCH"])
def encerrar_corrida():
    usuario_id = obter_usuario_logado()
    if not usuario_id:
        return jsonify({"erro": "Token ausente, inválido ou expirado"}), 401

    for corrida in corridas:
        if corrida["usuario_id"] == usuario_id and corrida["status"] == "EM_ANDAMENTO":
            corrida["status"] = "FINALIZADA"
            return jsonify({
                "id": corrida["id"],
                "status": corrida["status"],
                "valor_total": corrida["valor"]
            }), 200
        
    return jsonify({"erro": "Nenhuma corrida em andamento encontrada"}), 404