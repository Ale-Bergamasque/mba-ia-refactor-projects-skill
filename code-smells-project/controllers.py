from flask import current_app, g, jsonify, request, session

import services


def _body():
    return request.get_json(silent=True)


def listar_produtos():
    return jsonify({"dados": services.list_products(), "sucesso": True}), 200


def buscar_produto(id):
    return jsonify({"dados": services.get_product(id), "sucesso": True}), 200


def buscar_produtos():
    resultados = services.search_products(request.args)
    return jsonify({"dados": resultados, "total": len(resultados), "sucesso": True}), 200


def criar_produto():
    product_id = services.create_product(_body())
    return jsonify({"dados": {"id": product_id}, "sucesso": True, "mensagem": "Produto criado"}), 201


def atualizar_produto(id):
    services.update_product(id, _body())
    return jsonify({"sucesso": True, "mensagem": "Produto atualizado"}), 200


def deletar_produto(id):
    services.delete_product(id)
    return jsonify({"sucesso": True, "mensagem": "Produto deletado"}), 200


def listar_usuarios():
    return jsonify({"dados": services.list_users(), "sucesso": True}), 200


def buscar_usuario(id):
    return jsonify({"dados": services.get_user(id), "sucesso": True}), 200


def criar_usuario():
    user_id = services.create_user(_body())
    return jsonify({"dados": {"id": user_id}, "sucesso": True}), 201


def login():
    data = _body()
    if not isinstance(data, dict) or not data.get("email") or not data.get("senha"):
        raise services.ServiceError("Email e senha são obrigatórios")
    user = services.authenticate(data["email"], data["senha"])
    if user is None:
        return jsonify({"erro": "Email ou senha inválidos", "sucesso": False}), 401
    session.clear()
    session["user_id"] = user["id"]
    return jsonify({"dados": user, "sucesso": True, "mensagem": "Login OK"}), 200


def criar_pedido():
    result = services.create_order(g.current_user, _body())
    return jsonify({"dados": result, "sucesso": True, "mensagem": "Pedido criado com sucesso"}), 201


def listar_pedidos_usuario(usuario_id):
    return jsonify({"dados": services.list_user_orders(g.current_user, usuario_id), "sucesso": True}), 200


def listar_todos_pedidos():
    return jsonify({"dados": services.list_all_orders(g.current_user), "sucesso": True}), 200


def atualizar_status_pedido(pedido_id):
    services.update_order_status(g.current_user, pedido_id, _body())
    return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200


def relatorio_vendas():
    return jsonify({"dados": services.sales_report(g.current_user), "sucesso": True}), 200


def health_check():
    return jsonify({
        "status": "ok",
        "database": "connected",
        "versao": "1.0.0",
    }), 200


def reset_database():
    services.reset_database(
        g.current_user, enabled=current_app.config["RESET_DB_ENABLED"]
    )
    return jsonify({"mensagem": "Banco de dados resetado", "sucesso": True}), 200
