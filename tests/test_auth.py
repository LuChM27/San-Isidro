from tests.conftest import login


def test_login_correcto_redirige(client):
    r = login(client)
    assert r.status_code == 302 and r.headers["Location"].endswith("/")


def test_pin_incorrecto(client):
    r = login(client, pin="9999")
    assert "PIN incorrecto" in r.get_data(as_text=True)


def test_sin_sesion_redirige(client):
    r = client.get("/")
    assert r.status_code == 302 and "/login" in r.headers["Location"]


def test_cajero_no_gestiona_usuarios(cajero):
    assert cajero.get("/usuarios").status_code == 403


def test_admin_crea_usuario(admin, client):
    admin.post("/usuarios", data={"nombre": "maria", "pin": "4321", "rol": "cajero"})
    client.post("/logout")
    r = login(client, "maria", "4321")
    assert r.status_code == 302


def test_pin_debe_ser_numerico(admin):
    r = admin.post("/usuarios", data={"nombre": "x", "pin": "ab", "rol": "cajero"})
    assert "PIN" in r.get_data(as_text=True)


def test_bloqueo_tras_5_intentos(client):
    from feria import auth
    auth._intentos.clear()
    for _ in range(5):
        login(client, pin="0000")
    r = login(client)  # PIN correcto, pero bloqueado
    assert "Demasiados intentos" in r.get_data(as_text=True)
    auth._intentos.clear()


def test_admin_inicial_debe_cambiar_pin(app, client):
    from tests.conftest import marcar_pin_inicial
    marcar_pin_inicial(app)
    login(client)
    assert "PIN inicial" in client.get("/", follow_redirects=True).get_data(as_text=True)
    client.post("/cambiar-pin", data={"actual": "1234", "nuevo": "5678", "confirmar": "5678"})
    r = client.get("/")
    assert r.status_code == 200 and "PIN inicial" not in r.get_data(as_text=True)
