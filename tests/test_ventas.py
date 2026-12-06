import json

from feria.db import get_db
from feria.ventas import validar_venta


def test_validar_ok():
    assert validar_venta(70000, "efectivo", {50000: 1, 20000: 1}) == []


def test_validar_suma_distinta():
    errores = validar_venta(70000, "efectivo", {50000: 1})
    assert any("no coincide" in e for e in errores)


def test_validar_monto_invalido():
    assert validar_venta(0, "efectivo", {}) and validar_venta(None, "efectivo", {})


def test_validar_medio_invalido():
    assert any("medio" in e.lower() for e in validar_venta(1000, "cheque", {1000: 1}))


def test_validar_cantidad_negativa():
    assert validar_venta(1000, "efectivo", {2000: -1, 1000: 3})


def test_registrar_venta(cajero, app):
    r = cajero.post("/ventas/nueva", data={
        "monto": "70.000", "medio": "transferencia", "referencia": "Nequi 123",
        "b_50000": "1", "b_20000": "1",
    })
    assert r.status_code == 302
    with app.app_context():
        v = get_db().execute("SELECT * FROM ventas").fetchone()
    assert v["monto"] == 70000 and v["medio"] == "transferencia" and v["referencia"] == "Nequi 123"
    assert json.loads(v["billetes_json"]) == {"50000": 1, "20000": 1}


def test_venta_mal_conserva_datos(cajero, app):
    r = cajero.post("/ventas/nueva", data={"monto": "70000", "medio": "efectivo", "b_50000": "1"})
    html = r.get_data(as_text=True)
    assert r.status_code == 200 and "no coincide" in html and 'value="70000"' in html
    with app.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM ventas").fetchone()[0] == 0


def test_lista_ventas(cajero):
    cajero.post("/ventas/nueva", data={"monto": "5000", "medio": "efectivo", "b_5000": "1"})
    assert "$5.000" in cajero.get("/ventas/").get_data(as_text=True)
