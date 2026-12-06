import json

from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from .auth import login_required
from .db import ahora, get_db
from .formato import DENOMINACIONES, MEDIOS, pesos, parse_pesos

bp = Blueprint("ventas", __name__, url_prefix="/ventas")


def validar_venta(monto, medio, billetes):
    errores = []
    if monto is None or monto <= 0:
        errores.append("Escribe un monto válido mayor a cero.")
    if medio not in MEDIOS:
        errores.append("Elige el medio de pago: efectivo o transferencia.")
    if any(c is None or c < 0 for c in billetes.values()):
        errores.append("Las cantidades de billetes no pueden ser negativas.")
        return errores
    suma = sum(d * c for d, c in billetes.items())
    if monto and monto > 0 and suma != monto:
        errores.append(f"Los billetes suman {pesos(suma)} y no coincide con lo pagado ({pesos(monto)}).")
    return errores


def _leer_billetes(form):
    billetes = {}
    for d in DENOMINACIONES:
        texto = (form.get(f"b_{d}") or "0").strip() or "0"
        try:
            billetes[d] = int(texto)
        except ValueError:
            billetes[d] = None
    return billetes


@bp.route("/nueva", methods=("GET", "POST"))
@login_required
def nueva():
    if request.method == "POST":
        monto = parse_pesos(request.form.get("monto"))
        medio = request.form.get("medio", "")
        billetes = _leer_billetes(request.form)
        errores = validar_venta(monto, medio, billetes)
        if not errores:
            usados = {str(d): c for d, c in billetes.items() if c}
            referencia = request.form.get("referencia", "").strip() if medio == "transferencia" else ""
            db = get_db()
            db.execute(
                "INSERT INTO ventas (fecha, monto, medio, referencia, billetes_json, usuario_id)"
                " VALUES (?, ?, ?, ?, ?, ?)",
                (ahora(), monto, medio, referencia or None, json.dumps(usados), g.user["id"]),
            )
            db.commit()
            flash(f"Venta registrada: {pesos(monto)} en bonos ({MEDIOS[medio].lower()}).", "ok")
            return redirect(url_for("ventas.nueva"))
        for e in errores:
            flash(e, "error")
    return render_template("ventas/nueva.html")


@bp.route("/")
@login_required
def lista():
    filas = get_db().execute(
        "SELECT v.*, u.nombre AS usuario FROM ventas v JOIN usuarios u ON u.id = v.usuario_id"
        " ORDER BY v.id DESC LIMIT 300"
    ).fetchall()
    ventas = [dict(f, billetes=json.loads(f["billetes_json"])) for f in filas]
    return render_template("ventas/lista.html", ventas=ventas)
