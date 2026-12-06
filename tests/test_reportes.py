import io

from openpyxl import load_workbook

from feria.db import get_db
from feria.reportes import resumen


def venta(c, monto, medio, **billetes):
    data = {"monto": str(monto), "medio": medio}
    data.update({f"b_{k[1:]}": str(v) for k, v in billetes.items()})
    return c.post("/ventas/nueva", data=data)


def poblar(c):
    venta(c, 70000, "efectivo", b50000=1, b20000=1)
    venta(c, 10000, "transferencia", b5000=2)
    c.post("/donaciones/nueva", data={"donante": "Ana", "articulo": "Gaseosas", "cantidad": "12"})


def test_resumen_y_anulacion(admin, app):
    poblar(admin)
    with app.app_context():
        r = resumen()
    assert r["total_efectivo"] == 70000 and r["total_transferencia"] == 10000
    assert r["total"] == 80000 and r["billetes"][5000] == 2 and r["num_donaciones"] == 1
    assert admin.post("/anular/venta/1").status_code == 302
    with app.app_context():
        r = resumen()
    assert r["total_efectivo"] == 0 and r["billetes"][50000] == 0


def test_resumen_filtra_fechas(admin, app):
    poblar(admin)
    with app.app_context():
        get_db().execute("UPDATE ventas SET fecha = '2026-05-15 10:00:00' WHERE id = 1")
        get_db().commit()
        assert resumen("2026-05-15", "2026-05-15")["total"] == 70000
        assert resumen("2026-05-16", None)["total_efectivo"] == 0


def test_excel(admin):
    poblar(admin)
    admin.post("/anular/donacion/1")
    r = admin.get("/exportar/excel")
    assert r.status_code == 200
    wb = load_workbook(io.BytesIO(r.data))
    assert wb.sheetnames == ["Resumen", "Ventas de bonos", "Donaciones"]
    assert wb["Ventas de bonos"].max_row == 3
    assert "ANULADA" in [c.value for c in wb["Donaciones"][2]]


def test_pdf(admin):
    poblar(admin)
    r = admin.get("/exportar/pdf?desde=2020-01-01&hasta=2099-12-31")
    assert r.status_code == 200 and r.data.startswith(b"%PDF")


def test_exportes_vacios(admin):
    assert load_workbook(io.BytesIO(admin.get("/exportar/excel").data))
    assert admin.get("/exportar/pdf").data.startswith(b"%PDF")


def test_fecha_invalida_se_ignora(admin):
    assert admin.get("/exportar/excel?desde=basura").status_code == 200


def test_cajero_sin_permiso(cajero):
    for url in ("/exportar", "/exportar/excel", "/exportar/pdf"):
        assert cajero.get(url).status_code == 403
    assert cajero.post("/anular/venta/1").status_code == 403


def test_panel_muestra_totales(admin):
    poblar(admin)
    html = admin.get("/").get_data(as_text=True)
    assert "$80.000" in html and "$70.000" in html
