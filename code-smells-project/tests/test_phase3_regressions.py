import os
import sqlite3
import tempfile
import unittest

from werkzeug.security import generate_password_hash

os.environ.setdefault("SECRET_KEY", "test-import-secret")

from app import create_app
from database import get_db


class Phase3RegressionTests(unittest.TestCase):
    def setUp(self):
        self.database = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self.database.close()
        self.app = create_app(
            {
                "TESTING": True,
                "APP_ENV": "testing",
                "RESET_DB_ENABLED": False,
                "DATABASE": self.database.name,
                "SECRET_KEY": "test-secret",
            }
        )
        with self.app.app_context():
            db = get_db()
            db.executemany(
                "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
                [
                    ("Test Admin", "admin@test", generate_password_hash("admin-pass"), "admin"),
                    ("Test Client", "client@test", generate_password_hash("client-pass"), "cliente"),
                    ("Legacy User", "legacy@test", "legacy-pass", "cliente"),
                ],
            )
            db.execute(
                "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) "
                "VALUES (?, ?, ?, ?, ?)",
                ("Test Product", "fixture", 10, 2, "geral"),
            )
            db.commit()
        self.client = self.app.test_client()

    def tearDown(self):
        os.unlink(self.database.name)

    def login(self, email, password, expected=200):
        response = self.client.post(
            "/login", json={"email": email, "senha": password}
        )
        self.assertEqual(response.status_code, expected)
        return response

    def user_id(self, email):
        with self.app.app_context():
            return get_db().execute(
                "SELECT id FROM usuarios WHERE email = ?", (email,)
            ).fetchone()[0]

    def product_id(self):
        with self.app.app_context():
            return get_db().execute(
                "SELECT id FROM produtos WHERE nome = ?", ("Test Product",)
            ).fetchone()[0]

    def test_reset_is_rejected_when_disabled(self):
        self.login("admin@test", "admin-pass")

        response = self.client.post("/admin/reset-db")

        self.assertEqual(response.status_code, 403)

    def test_reset_is_allowed_only_when_explicitly_enabled(self):
        self.app.config["RESET_DB_ENABLED"] = True
        self.login("admin@test", "admin-pass")

        response = self.client.post("/admin/reset-db")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.login("admin@test", "admin-pass").status_code, 200)
        with self.app.app_context():
            self.assertEqual(
                get_db().execute("SELECT COUNT(*) FROM usuarios").fetchone()[0], 1
            )

    def test_production_cannot_enable_reset_from_environment(self):
        production_app = create_app(
            {
                "TESTING": True,
                "APP_ENV": "production",
                "RESET_DB_ENABLED": True,
                "DATABASE": self.database.name,
                "SECRET_KEY": "test-secret",
            }
        )
        self.assertFalse(production_app.config["RESET_DB_ENABLED"])

        client = production_app.test_client()
        client.post("/login", json={"email": "admin@test", "senha": "admin-pass"})
        self.assertEqual(client.post("/admin/reset-db").status_code, 403)

    def test_foreign_keys_are_enabled_and_enforced(self):
        with self.app.app_context():
            db = get_db()
            self.assertEqual(db.execute("PRAGMA foreign_keys").fetchone()[0], 1)
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute(
                    "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, ?, ?)",
                    (999999, "pendente", 1),
                )
            db.rollback()

    def test_order_rejects_nonexistent_user(self):
        self.login("admin@test", "admin-pass")

        response = self.client.post(
            "/pedidos",
            json={
                "usuario_id": 999999,
                "itens": [{"produto_id": self.product_id(), "quantidade": 1}],
            },
        )

        self.assertEqual(response.status_code, 404)

    def test_deleting_referenced_product_returns_conflict(self):
        self.login("admin@test", "admin-pass")
        response = self.client.post(
            "/pedidos",
            json={
                "usuario_id": self.user_id("client@test"),
                "itens": [{"produto_id": self.product_id(), "quantidade": 1}],
            },
        )
        self.assertEqual(response.status_code, 201)

        response = self.client.delete(f"/produtos/{self.product_id()}")

        self.assertEqual(response.status_code, 409)

    def test_legacy_plaintext_password_is_rehashed_after_login(self):
        self.login("legacy@test", "legacy-pass")

        with self.app.app_context():
            stored = get_db().execute(
                "SELECT senha FROM usuarios WHERE email = ?", ("legacy@test",)
            ).fetchone()[0]
        self.assertNotEqual(stored, "legacy-pass")
        self.assertIn(":", stored)

    def test_incorrect_password_is_rejected(self):
        self.login("admin@test", "incorrect-pass", expected=401)

    def test_health_does_not_expose_internal_metadata(self):
        response = self.client.get("/health")
        payload = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertNotIn("counts", payload)
        self.assertNotIn("ambiente", payload)


if __name__ == "__main__":
    unittest.main()
