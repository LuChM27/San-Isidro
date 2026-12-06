import pytest
from feria import create_app
from feria.db import get_db, crear_usuario


@pytest.fixture
def app(tmp_path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "t.db"), "SECRET_KEY": "test"})
    with app.app_context():
        crear_usuario("cajero1", "1111", "cajero")
    return app


@pytest.fixture
def client(app):
    return app.test_client()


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
