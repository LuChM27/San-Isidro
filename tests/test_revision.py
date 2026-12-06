"""Pruebas de los hallazgos de la revisión final."""
import io

from openpyxl import load_workbook

from feria.formato import parse_cantidad, parse_pesos
from tests.conftest import login, marcar_pin_inicial


def test_admin_con_pin_inicial_es_forzado_a_cambiarlo(app, client):
    marcar_pin_inicial(app)
    login(client)
    r = client.get("/exportar")
    assert r.status_code == 302 and "/cambiar-pin" in r.headers["Location"]


def test_no_acepta_1234_como_nuevo_pin(client, app):
    login(client, "cajero1", "1111")
    r = client.post("/cambiar-pin", data={"actual": "1111", "nuevo": "1234", "confirmar": "1234"})
    assert "fácil" in r.get_data(as_text=True)


def _admin_listo(client):
    login(client)
    return client


def test_pdf_con_texto_tipo_etiqueta(client):
    c = _admin_listo(client)
    c.post("/donaciones/nueva", data={"donante": "papa <b>", "articulo": "<i>Rifa", "cantidad": "1"})
    r = c.get("/exportar/pdf")
    assert r.status_code == 200 and r.data.startswith(b"%PDF")


def test_excel_no_genera_formulas(client):
    c = _admin_listo(client)
    c.post("/donaciones/nueva", data={"donante": "=1+", "articulo": "@x", "cantidad": "1"})
    wb = load_workbook(io.BytesIO(c.get("/exportar/excel").data))
    fila = wb["Donaciones"][2]
    assert fila[2].data_type == "s" and fila[4].data_type == "s"


def test_numeros_extremos():
    assert parse_pesos("²") is None
    assert parse_pesos("9" * 30) is None
    assert parse_cantidad("1e300") is None


def test_monto_enorme_no_revienta(cajero):
    r = cajero.post("/ventas/nueva", data={"monto": "1" + "0" * 25, "medio": "efectivo", "b_100000": "1" + "0" * 20})
    assert r.status_code == 200


def test_id_invalido_en_usuarios(client):
    c = _admin_listo(client)
    r = c.post("/usuarios", data={"accion": "toggle", "id": "abc"})
    assert r.status_code == 302


def test_csrf_rechaza_post_sin_token(app):
    app.config["CSRF_ENABLED"] = True
    c = app.test_client()
    r = c.post("/login", data={"nombre": "admin", "pin": "1234"})
    assert r.status_code == 400


def test_historial_pagina(cajero):
    for _ in range(3):
        cajero.post("/ventas/nueva", data={"monto": "1000", "medio": "efectivo", "b_1000": "1"})
    html = cajero.get("/ventas/?por_pagina=2&pagina=2").get_data(as_text=True)
    assert html.count('class="item ') == 1


def test_logout_por_get_no_cierra_sesion(cajero):
    assert cajero.get("/logout").status_code == 405
    assert cajero.get("/").status_code == 200


def test_logout_por_post_cierra_sesion(cajero):
    r = cajero.post("/logout")
    assert r.status_code == 302 and "/login" in r.headers["Location"]
    assert cajero.get("/").status_code == 302


def test_logout_post_sin_token_rechazado(app):
    app.config["CSRF_ENABLED"] = True
    c = app.test_client()
    assert c.post("/logout").status_code == 400
