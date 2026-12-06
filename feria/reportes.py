from flask import Blueprint, render_template

from .auth import login_required

bp = Blueprint("reportes", __name__)


@bp.route("/")
@login_required
def inicio():
    return render_template("inicio.html", r={})


@bp.route("/exportar")
def exportar():
    return ""


@bp.route("/anular/<tipo>/<int:id>", methods=("POST",))
def anular(tipo, id):
    return ""
