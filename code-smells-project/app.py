import os

from flask import Flask, jsonify
from flask_cors import CORS
from werkzeug.exceptions import HTTPException

import controllers
import services
from auth import require_auth, require_role
from database import close_db, init_db


def create_app(test_config=None):
    app = Flask(__name__)
    secret_key = os.environ.get("SECRET_KEY")
    environment = os.environ.get("APP_ENV", "production").lower()
    reset_enabled = (
        os.environ.get("RESET_DB_ENABLED", "").lower() == "true"
        and environment in {"development", "testing"}
    )
    if not secret_key and not test_config:
        raise RuntimeError("SECRET_KEY must be configured")
    app.config.from_mapping(
        SECRET_KEY=secret_key or "test-only-secret",
        DATABASE=os.environ.get("LOJA_DB_PATH", "loja.db"),
        DEBUG=False,
        TESTING=False,
        APP_ENV=environment,
        RESET_DB_ENABLED=reset_enabled,
    )
    if test_config:
        app.config.update(test_config)
    if app.config["APP_ENV"].lower() == "production":
        app.config["RESET_DB_ENABLED"] = False
    CORS(app)
    app.teardown_appcontext(close_db)

    with app.app_context():
        init_db()

    def protected(handler, role=None):
        return require_role(role)(handler) if role else require_auth(handler)

    app.add_url_rule("/produtos", "listar_produtos", controllers.listar_produtos, methods=["GET"])
    app.add_url_rule("/produtos/busca", "buscar_produtos", controllers.buscar_produtos, methods=["GET"])
    app.add_url_rule("/produtos/<int:id>", "buscar_produto", controllers.buscar_produto, methods=["GET"])
    app.add_url_rule("/produtos", "criar_produto", protected(controllers.criar_produto, "admin"), methods=["POST"])
    app.add_url_rule("/produtos/<int:id>", "atualizar_produto", protected(controllers.atualizar_produto, "admin"), methods=["PUT"])
    app.add_url_rule("/produtos/<int:id>", "deletar_produto", protected(controllers.deletar_produto, "admin"), methods=["DELETE"])
    app.add_url_rule("/usuarios", "listar_usuarios", protected(controllers.listar_usuarios, "admin"), methods=["GET"])
    app.add_url_rule("/usuarios/<int:id>", "buscar_usuario", protected(controllers.buscar_usuario, "admin"), methods=["GET"])
    app.add_url_rule("/usuarios", "criar_usuario", controllers.criar_usuario, methods=["POST"])
    app.add_url_rule("/login", "login", controllers.login, methods=["POST"])
    app.add_url_rule("/pedidos", "criar_pedido", protected(controllers.criar_pedido), methods=["POST"])
    app.add_url_rule("/pedidos", "listar_todos_pedidos", protected(controllers.listar_todos_pedidos, "admin"), methods=["GET"])
    app.add_url_rule("/pedidos/usuario/<int:usuario_id>", "listar_pedidos_usuario", protected(controllers.listar_pedidos_usuario), methods=["GET"])
    app.add_url_rule("/pedidos/<int:pedido_id>/status", "atualizar_status_pedido", protected(controllers.atualizar_status_pedido, "admin"), methods=["PUT"])
    app.add_url_rule("/relatorios/vendas", "relatorio_vendas", protected(controllers.relatorio_vendas, "admin"), methods=["GET"])
    app.add_url_rule("/health", "health_check", controllers.health_check, methods=["GET"])
    app.add_url_rule("/admin/reset-db", "reset_database", protected(controllers.reset_database, "admin"), methods=["POST"])

    @app.route("/")
    def index():
        return jsonify({
            "mensagem": "Bem-vindo à API da Loja",
            "versao": "1.0.0",
            "endpoints": {
                "produtos": "/produtos",
                "usuarios": "/usuarios",
                "pedidos": "/pedidos",
                "login": "/login",
                "relatorios": "/relatorios/vendas",
                "health": "/health",
            },
        })

    @app.errorhandler(services.ServiceError)
    def handle_service_error(error):
        return jsonify({"erro": error.message}), error.status

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        if isinstance(error, HTTPException):
            return jsonify({"erro": error.description}), error.code
        app.logger.exception("Unhandled application error")
        return jsonify({"erro": "Erro interno do servidor"}), 500

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")), debug=False)
