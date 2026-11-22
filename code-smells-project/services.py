import hmac
import sqlite3

from werkzeug.security import check_password_hash, generate_password_hash

import repositories


VALID_CATEGORIES = {"informatica", "moveis", "vestuario", "geral", "eletronicos", "livros"}
VALID_STATUSES = {"pendente", "aprovado", "enviado", "entregue", "cancelado"}


class ServiceError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.message = message
        self.status = status


def _product_data(data):
    if not isinstance(data, dict):
        raise ServiceError("Dados inválidos")
    required = ("nome", "preco", "estoque")
    missing = next((field for field in required if field not in data), None)
    if missing:
        labels = {"nome": "Nome", "preco": "Preço", "estoque": "Estoque"}
        raise ServiceError(f"{labels[missing]} é obrigatório")
    name = data["nome"]
    price = data["preco"]
    stock = data["estoque"]
    if not isinstance(name, str) or not 2 <= len(name) <= 200:
        raise ServiceError("Nome deve ter entre 2 e 200 caracteres")
    if isinstance(price, bool) or not isinstance(price, (int, float)) or price < 0:
        raise ServiceError("Preço deve ser um número não negativo")
    if isinstance(stock, bool) or not isinstance(stock, int) or stock < 0:
        raise ServiceError("Estoque deve ser um inteiro não negativo")
    category = data.get("categoria", "geral")
    if category not in VALID_CATEGORIES:
        raise ServiceError("Categoria inválida")
    return name, data.get("descricao", ""), price, stock, category


def list_products():
    return repositories.list_products()


def get_product(product_id):
    product = repositories.find_product(product_id)
    if not product:
        raise ServiceError("Produto não encontrado", 404)
    return product


def search_products(args):
    try:
        price_min = float(args["preco_min"]) if args.get("preco_min") else None
        price_max = float(args["preco_max"]) if args.get("preco_max") else None
    except (TypeError, ValueError):
        raise ServiceError("Faixa de preço inválida")
    return repositories.search_products(
        args.get("q", ""), args.get("categoria"), price_min, price_max
    )


def create_product(data):
    values = _product_data(data)
    return repositories.insert_product(*values)


def update_product(product_id, data):
    get_product(product_id)
    return repositories.update_product(product_id, *_product_data(data))


def delete_product(product_id):
    get_product(product_id)
    try:
        repositories.delete_product(product_id)
    except sqlite3.IntegrityError:
        raise ServiceError("Produto possui itens de pedidos", 409)


def list_users():
    return repositories.list_users()


def get_user(user_id):
    user = repositories.find_user(user_id)
    if not user:
        raise ServiceError("Usuário não encontrado", 404)
    return user


def create_user(data):
    if not isinstance(data, dict):
        raise ServiceError("Dados inválidos")
    name, email, password = data.get("nome", ""), data.get("email", ""), data.get("senha", "")
    if not all(isinstance(value, str) and value for value in (name, email, password)):
        raise ServiceError("Nome, email e senha são obrigatórios")
    try:
        return repositories.insert_user(name, email, generate_password_hash(password))
    except Exception as error:
        if "UNIQUE constraint failed" in str(error):
            raise ServiceError("Email já cadastrado")
        raise


def authenticate(email, password):
    user = repositories.find_user_with_password(email)
    if not user:
        return None
    stored = user["senha"]
    is_hash = isinstance(stored, str) and ":" in stored and stored.split(":", 1)[0] in {
        "scrypt", "pbkdf2", "argon2"
    }
    valid = check_password_hash(stored, password) if is_hash else hmac.compare_digest(stored, password)
    if not valid:
        return None
    if not is_hash:
        repositories.replace_password(user["id"], generate_password_hash(password))
    return {key: user[key] for key in ("id", "nome", "email", "tipo")}


def create_order(actor, data):
    if not isinstance(data, dict) or not isinstance(data.get("itens"), list) or not data["itens"]:
        raise ServiceError("Pedido deve ter pelo menos 1 item")
    items = []
    for item in data["itens"]:
        if not isinstance(item, dict):
            raise ServiceError("Item de pedido inválido")
        product_id, quantity = item.get("produto_id"), item.get("quantidade")
        if not isinstance(product_id, int) or isinstance(product_id, bool):
            raise ServiceError("Produto inválido")
        if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
            raise ServiceError("Quantidade deve ser um inteiro positivo")
        items.append({"produto_id": product_id, "quantidade": quantity})
    requested_user = data.get("usuario_id", actor["id"])
    if actor["tipo"] != "admin" and requested_user != actor["id"]:
        raise ServiceError("Acesso negado", 403)
    if repositories.find_user(requested_user) is None:
        raise ServiceError("Usuário não encontrado", 404)
    try:
        return repositories.create_order(requested_user, items)
    except ValueError as error:
        raise ServiceError(str(error))


def list_user_orders(actor, user_id):
    if actor["tipo"] != "admin" and actor["id"] != user_id:
        raise ServiceError("Acesso negado", 403)
    return repositories.list_orders(user_id)


def list_all_orders(actor):
    if actor["tipo"] != "admin":
        raise ServiceError("Acesso negado", 403)
    return repositories.list_orders()


def update_order_status(actor, order_id, data):
    if actor["tipo"] != "admin":
        raise ServiceError("Acesso negado", 403)
    status = data.get("status") if isinstance(data, dict) else None
    if status not in VALID_STATUSES:
        raise ServiceError("Status inválido")
    if not repositories.update_order_status(order_id, status):
        raise ServiceError("Pedido não encontrado", 404)


def sales_report(actor):
    if actor["tipo"] != "admin":
        raise ServiceError("Acesso negado", 403)
    return repositories.sales_report()


def health_counts():
    return repositories.health_counts()


def reset_database(actor, enabled=False):
    if not enabled:
        raise ServiceError("Reset de banco desabilitado neste ambiente", 403)
    if actor["tipo"] != "admin":
        raise ServiceError("Acesso negado", 403)
    repositories.reset_all(actor["id"])
