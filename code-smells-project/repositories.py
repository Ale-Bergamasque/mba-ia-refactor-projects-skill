from database import get_db


def _product(row):
    return dict(row) if row else None


def list_products():
    return [_product(row) for row in get_db().execute("SELECT * FROM produtos").fetchall()]


def find_product(product_id):
    return _product(
        get_db().execute("SELECT * FROM produtos WHERE id = ?", (product_id,)).fetchone()
    )


def search_products(term, category, price_min, price_max):
    clauses = ["1 = 1"]
    params = []
    if term:
        clauses.append("(nome LIKE ? OR descricao LIKE ?)")
        wildcard = f"%{term}%"
        params.extend([wildcard, wildcard])
    if category:
        clauses.append("categoria = ?")
        params.append(category)
    if price_min is not None:
        clauses.append("preco >= ?")
        params.append(price_min)
    if price_max is not None:
        clauses.append("preco <= ?")
        params.append(price_max)
    query = "SELECT * FROM produtos WHERE " + " AND ".join(clauses)
    return [_product(row) for row in get_db().execute(query, params).fetchall()]


def insert_product(name, description, price, stock, category):
    db = get_db()
    cursor = db.execute(
        "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) "
        "VALUES (?, ?, ?, ?, ?)",
        (name, description, price, stock, category),
    )
    db.commit()
    return cursor.lastrowid


def update_product(product_id, name, description, price, stock, category):
    db = get_db()
    db.execute(
        "UPDATE produtos SET nome = ?, descricao = ?, preco = ?, estoque = ?, categoria = ? "
        "WHERE id = ?",
        (name, description, price, stock, category, product_id),
    )
    db.commit()


def delete_product(product_id):
    db = get_db()
    db.execute("DELETE FROM produtos WHERE id = ?", (product_id,))
    db.commit()


def list_users():
    rows = get_db().execute(
        "SELECT id, nome, email, tipo, criado_em FROM usuarios"
    ).fetchall()
    return [dict(row) for row in rows]


def find_user(user_id):
    row = get_db().execute(
        "SELECT id, nome, email, tipo, criado_em FROM usuarios WHERE id = ?",
        (user_id,),
    ).fetchone()
    return dict(row) if row else None


def find_user_with_password(email):
    row = get_db().execute(
        "SELECT id, nome, email, senha, tipo, criado_em FROM usuarios WHERE email = ?",
        (email,),
    ).fetchone()
    return dict(row) if row else None


def insert_user(name, email, password_hash, user_type="cliente"):
    db = get_db()
    cursor = db.execute(
        "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
        (name, email, password_hash, user_type),
    )
    db.commit()
    return cursor.lastrowid


def replace_password(user_id, password_hash):
    get_db().execute(
        "UPDATE usuarios SET senha = ? WHERE id = ?", (password_hash, user_id)
    )
    get_db().commit()


def list_orders(user_id=None):
    db = get_db()
    params = []
    where = ""
    if user_id is not None:
        where = "WHERE o.usuario_id = ?"
        params.append(user_id)
    rows = db.execute(
        "SELECT o.id, o.usuario_id, o.status, o.total, o.criado_em, "
        "i.produto_id, p.nome AS produto_nome, i.quantidade, i.preco_unitario "
        "FROM pedidos o LEFT JOIN itens_pedido i ON i.pedido_id = o.id "
        "LEFT JOIN produtos p ON p.id = i.produto_id "
        f"{where} ORDER BY o.id, i.id",
        params,
    ).fetchall()
    orders = {}
    for row in rows:
        order = orders.setdefault(
            row["id"],
            {
                "id": row["id"],
                "usuario_id": row["usuario_id"],
                "status": row["status"],
                "total": row["total"],
                "criado_em": row["criado_em"],
                "itens": [],
            },
        )
        if row["produto_id"] is not None:
            order["itens"].append({
                "produto_id": row["produto_id"],
                "produto_nome": row["produto_nome"] or "Desconhecido",
                "quantidade": row["quantidade"],
                "preco_unitario": row["preco_unitario"],
            })
    return list(orders.values())


def health_counts():
    db = get_db()
    return {
        table: db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        for table in ("produtos", "usuarios", "pedidos")
    }


def create_order(user_id, items):
    db = get_db()
    try:
        db.execute("BEGIN IMMEDIATE")
        total = 0
        products = []
        for item in items:
            product_id = item["produto_id"]
            quantity = item["quantidade"]
            product = db.execute(
                "SELECT id, nome, preco, estoque FROM produtos WHERE id = ?",
                (product_id,),
            ).fetchone()
            if product is None:
                raise ValueError(f"Produto {product_id} não encontrado")
            if product["estoque"] < quantity:
                raise ValueError(f"Estoque insuficiente para {product['nome']}")
            products.append((product, quantity))
            total += product["preco"] * quantity

        cursor = db.execute(
            "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, ?, ?)",
            (user_id, "pendente", total),
        )
        order_id = cursor.lastrowid
        for product, quantity in products:
            updated = db.execute(
                "UPDATE produtos SET estoque = estoque - ? WHERE id = ? AND estoque >= ?",
                (quantity, product["id"], quantity),
            )
            if updated.rowcount != 1:
                raise ValueError(f"Estoque insuficiente para {product['nome']}")
            db.execute(
                "INSERT INTO itens_pedido "
                "(pedido_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)",
                (order_id, product["id"], quantity, product["preco"]),
            )
        db.commit()
        return {"pedido_id": order_id, "total": total}
    except Exception:
        db.rollback()
        raise


def update_order_status(order_id, status):
    db = get_db()
    cursor = db.execute(
        "UPDATE pedidos SET status = ? WHERE id = ?", (status, order_id)
    )
    db.commit()
    return cursor.rowcount == 1


def sales_report():
    db = get_db()
    row = db.execute(
        "SELECT COUNT(*) AS total_pedidos, COALESCE(SUM(total), 0) AS faturamento "
        "FROM pedidos"
    ).fetchone()
    statuses = {
        status: db.execute(
            "SELECT COUNT(*) FROM pedidos WHERE status = ?", (status,)
        ).fetchone()[0]
        for status in ("pendente", "aprovado", "cancelado")
    }
    revenue = row["faturamento"]
    discount = revenue * 0.1 if revenue > 10000 else revenue * 0.05 if revenue > 5000 else revenue * 0.02 if revenue > 1000 else 0
    return {
        "total_pedidos": row["total_pedidos"],
        "faturamento_bruto": round(revenue, 2),
        "desconto_aplicavel": round(discount, 2),
        "faturamento_liquido": round(revenue - discount, 2),
        "pedidos_pendentes": statuses["pendente"],
        "pedidos_aprovados": statuses["aprovado"],
        "pedidos_cancelados": statuses["cancelado"],
        "ticket_medio": round(revenue / row["total_pedidos"], 2) if row["total_pedidos"] else 0,
    }


def reset_all(preserve_user_id):
    db = get_db()
    db.execute("DELETE FROM itens_pedido")
    db.execute("DELETE FROM pedidos")
    db.execute("DELETE FROM produtos")
    db.execute("DELETE FROM usuarios WHERE id != ?", (preserve_user_id,))
    db.commit()
