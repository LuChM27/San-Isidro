from flask import Blueprint

bp = Blueprint("ventas", __name__, url_prefix="/ventas")


@bp.route("/nueva")
def nueva():
    return ""
