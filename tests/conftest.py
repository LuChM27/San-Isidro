import pytest
from feria import create_app
from feria.db import get_db, crear_usuario


@pytest.fixture
def app(tmp_path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "t.db"), "SECRET_KEY": "test",
                      "CSRF_ENABLED": False, "LOGIN_DELAY": 0})
    with app.app_context():
        crear_usuario("cajero1", "1111", "cajero")
        get_db().execute("UPDATE usuarios SET debe_cambiar_pin = 0")
        get_db().commit()
    return app


@pytest.fixture
def client(app):
    return app.test_client()


def marcar_pin_inicial(app, nombre="admin"):
    with app.app_context():
        get_db().execute("UPDATE usuarios SET debe_cambiar_pin = 1 WHERE nombre = ?", (nombre,))
        get_db().commit()


def login(client, nombre="admin", pin="1234"):
    return client.post("/login", data={"nombre": nombre, "pin": pin})


@pytest.fixture
def admin(client):
    login(client)
    return client


@pytest.fixture
def cajero(client):
    login(client, "cajero1", "1111")
    return client
