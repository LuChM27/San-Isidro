from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from .auth import login_required
from .db import ahora, get_db
from .paginacion import paginar
from .formato import CATEGORIAS, parse_cantidad, parse_pesos

bp = Blueprint("donaciones", __name__, url_prefix="/donaciones")


def validar_donacion(form):
    """Devuelve (datos_limpios, errores)."""
    errores = []
    texto = lambda k: (form.get(k) or "").strip()

    donante, articulo = texto("donante"), texto("articulo")
    if not donante:
        errores.append("Escribe el nombre de quien dona.")
    if not articulo:
        errores.append("Escribe qué se dona.")
    cantidad = parse_cantidad(texto("cantidad"))
    if cantidad is None or cantidad <= 0:
        errores.append("Escribe una cantidad mayor a cero.")

    categoria = texto("categoria") or None
    if categoria == "Otro":
        categoria = texto("categoria_otro") or None
        if not categoria:
            errores.append("Escribe la categoría en «Otro».")
    elif categoria and categoria not in CATEGORIAS:
        errores.append("Categoría inválida.")

    valor = None
    if texto("valor_estimado"):
        valor = parse_pesos(texto("valor_estimado"))
        if valor is None:
            errores.append("El valor estimado debe ser un número en pesos.")

    datos = {
        "donante": donante,
        "telefono": texto("telefono") or None,
        "articulo": articulo,
        "cantidad": cantidad,
        "unidad": texto("unidad") or None,
        "categoria": categoria,
        "valor_estimado": valor,
    }
    return datos, errores


@bp.route("/nueva", methods=("GET", "POST"))
@login_required
def nueva():
    if request.method == "POST":
        datos, errores = validar_donacion(request.form)
        if not errores:
            db = get_db()
            db.execute(
                "INSERT INTO donaciones (fecha, donante, telefono, articulo, cantidad, unidad, categoria,"
                " valor_estimado, usuario_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (ahora(), datos["donante"], datos["telefono"], datos["articulo"], datos["cantidad"],
                 datos["unidad"], datos["categoria"], datos["valor_estimado"], g.user["id"]),
            )
            db.commit()
            flash(f"¡Gracias! Donación de {datos['donante']} registrada.", "ok")
            return redirect(url_for("donaciones.nueva"))
        for e in errores:
            flash(e, "error")
    return render_template("donaciones/nueva.html")


@bp.route("/")
@login_required
def lista():
    donaciones, pag = paginar(
        get_db(),
        "SELECT d.*, u.nombre AS usuario FROM donaciones d JOIN usuarios u ON u.id = d.usuario_id ORDER BY d.id DESC",
    )
    return render_template("donaciones/lista.html", donaciones=donaciones, pag=pag)
