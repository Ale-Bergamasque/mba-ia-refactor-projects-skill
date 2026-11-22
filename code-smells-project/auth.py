from functools import wraps

from flask import g, jsonify, session

import services


def current_user():
    user_id = session.get("user_id")
    if user_id is None:
        return None
    try:
        return services.get_user(user_id)
    except services.ServiceError:
        session.clear()
        return None


def require_auth(handler):
    @wraps(handler)
    def wrapped(*args, **kwargs):
        user = current_user()
        if user is None:
            return jsonify({"erro": "Autenticação necessária"}), 401
        g.current_user = user
        return handler(*args, **kwargs)

    return wrapped


def require_role(role):
    def decorator(handler):
        @wraps(handler)
        @require_auth
        def wrapped(*args, **kwargs):
            if g.current_user["tipo"] != role:
                return jsonify({"erro": "Acesso negado"}), 403
            return handler(*args, **kwargs)

        return wrapped

    return decorator
