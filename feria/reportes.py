import json
from datetime import date, datetime

from flask import Blueprint, abort, flash, redirect, render_template, request, send_file, url_for

from .auth import admin_required, login_required
from .db import get_db
from .formato import DENOMINACIONES

bp = Blueprint("reportes", __name__)

TABLAS = {"venta": ("ventas", "ventas.lista"), "donacion": ("donaciones", "donaciones.lista")}


def _fecha(texto):
    try:
        return date.fromisoformat(texto).isoformat() if texto else None
    except ValueError:
        return None


def _filtro(desde, hasta):
    sql, params = "", []
    if desde:
        sql += " AND date(x.fecha) >= ?"
        params.append(desde)
    if hasta:
        sql += " AND date(x.fecha) <= ?"
        params.append(hasta)
    return sql, params


def obtener_ventas(desde=None, hasta=None):
    sql, params = _filtro(desde, hasta)
    filas = get_db().execute(
        "SELECT x.*, u.nombre AS usuario FROM ventas x JOIN usuarios u ON u.id = x.usuario_id"
        " WHERE 1=1" + sql + " ORDER BY x.id", params
    ).fetchall()
    return [dict(f, billetes={int(k): v for k, v in json.loads(f["billetes_json"]).items()}) for f in filas]


def obtener_donaciones(desde=None, hasta=None):
    sql, params = _filtro(desde, hasta)
    filas = get_db().execute(
        "SELECT x.*, u.nombre AS usuario FROM donaciones x JOIN usuarios u ON u.id = x.usuario_id"
        " WHERE 1=1" + sql + " ORDER BY x.id", params
    ).fetchall()
    return [dict(f) for f in filas]


def resumen(desde=None, hasta=None, ventas=None, donaciones=None):
    ventas = obtener_ventas(desde, hasta) if ventas is None else ventas
    donaciones = obtener_donaciones(desde, hasta) if donaciones is None else donaciones
    validas = [v for v in ventas if not v["anulada"]]
    dons = [d for d in donaciones if not d["anulada"]]
    billetes = {d: 0 for d in DENOMINACIONES}
    for v in validas:
        for d, c in v["billetes"].items():
            billetes[d] = billetes.get(d, 0) + c
    efectivo = sum(v["monto"] for v in validas if v["medio"] == "efectivo")
    transferencia = sum(v["monto"] for v in validas if v["medio"] == "transferencia")
    return {
        "total_efectivo": efectivo,
        "total_transferencia": transferencia,
        "total": efectivo + transferencia,
        "num_ventas": len(validas),
        "num_ventas_efectivo": sum(1 for v in validas if v["medio"] == "efectivo"),
        "num_ventas_transferencia": sum(1 for v in validas if v["medio"] == "transferencia"),
        "num_anuladas": len(ventas) - len(validas) + len(donaciones) - len(dons),
        "billetes": billetes,
        "num_billetes": sum(billetes.values()),
        "num_donaciones": len(dons),
        "num_donantes": len({d["donante"].strip().lower() for d in dons}),
        "valor_donado": sum(d["valor_estimado"] or 0 for d in dons),
        "por_categoria": _por_categoria(dons),
    }


def _por_categoria(dons):
    conteo = {}
    for d in dons:
        c = d["categoria"] or "Sin categoría"
        conteo[c] = conteo.get(c, 0) + 1
    return sorted(conteo.items(), key=lambda x: (-x[1], x[0]))


@bp.route("/")
@login_required
def inicio():
    hoy = date.today().isoformat()
    recientes = get_db().execute(
        "SELECT * FROM donaciones WHERE anulada = 0 ORDER BY id DESC LIMIT 5"
    ).fetchall()
    return render_template("inicio.html", r=resumen(), hoy=resumen(hoy, hoy), recientes=recientes)


@bp.route("/anular/<tipo>/<int:id>", methods=("POST",))
@admin_required
def anular(tipo, id):
    if tipo not in TABLAS:
        abort(404)
    tabla, destino = TABLAS[tipo]
    db = get_db()
    cur = db.execute(f"UPDATE {tabla} SET anulada = 1 WHERE id = ?", (id,))
    db.commit()
    if cur.rowcount:
        flash(f"Registro #{id} anulado.", "ok")
    return redirect(url_for(destino))


def _rango():
    return _fecha(request.args.get("desde")), _fecha(request.args.get("hasta"))


@bp.route("/exportar")
@admin_required
def exportar():
    desde, hasta = _rango()
    return render_template("exportar.html", desde=desde, hasta=hasta, r=resumen(desde, hasta))


def _nombre_archivo(ext):
    return f"feria-san-isidro-{datetime.now():%Y%m%d-%H%M}.{ext}"


@bp.route("/exportar/excel")
@admin_required
def exportar_excel():
    from .exportes import generar_excel

    desde, hasta = _rango()
    ventas, dons = obtener_ventas(desde, hasta), obtener_donaciones(desde, hasta)
    datos = generar_excel(ventas, dons, resumen(ventas=ventas, donaciones=dons), desde, hasta)
    return send_file(datos, as_attachment=True, download_name=_nombre_archivo("xlsx"),
                     mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")


@bp.route("/exportar/pdf")
@admin_required
def exportar_pdf():
    from .exportes import generar_pdf

    desde, hasta = _rango()
    ventas, dons = obtener_ventas(desde, hasta), obtener_donaciones(desde, hasta)
    datos = generar_pdf(ventas, dons, resumen(ventas=ventas, donaciones=dons), desde, hasta)
    return send_file(datos, as_attachment=True, download_name=_nombre_archivo("pdf"), mimetype="application/pdf")
