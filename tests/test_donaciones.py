from feria.db import get_db
from feria.donaciones import validar_donacion


def base(**extra):
    d = {"donante": "Doña Rosa", "articulo": "Arroz", "cantidad": "3"}
    d.update(extra)
    return d


def test_solo_obligatorios():
    datos, errores = validar_donacion(base())
    assert errores == [] and datos["cantidad"] == 3 and datos["categoria"] is None


def test_faltan_obligatorios():
    _, errores = validar_donacion({"donante": "", "articulo": "", "cantidad": ""})
    assert len(errores) == 3


def test_otro_usa_texto():
    datos, errores = validar_donacion(base(categoria="Otro", categoria_otro="Plantas"))
    assert errores == [] and datos["categoria"] == "Plantas"


def test_otro_vacio_error():
    _, errores = validar_donacion(base(categoria="Otro", categoria_otro=" "))
    assert errores


def test_cantidad_invalida():
    for c in ("0", "-2", "abc"):
        assert validar_donacion(base(cantidad=c))[1]


def test_cantidad_decimal_y_valor():
    datos, errores = validar_donacion(base(cantidad="2,5", unidad="kg", valor_estimado="15.000", telefono="300 123"))
    assert errores == [] and datos["cantidad"] == 2.5 and datos["valor_estimado"] == 15000


def test_valor_estimado_invalido():
    assert validar_donacion(base(valor_estimado="-5"))[1]


def test_registrar_y_listar(cajero, app):
    r = cajero.post("/donaciones/nueva", data=base(categoria="Comida", unidad="kg"))
    assert r.status_code == 302
    with app.app_context():
        d = get_db().execute("SELECT * FROM donaciones").fetchone()
    assert d["donante"] == "Doña Rosa" and d["categoria"] == "Comida"
    assert "Doña Rosa" in cajero.get("/donaciones/").get_data(as_text=True)
