from flask import Blueprint

bp = Blueprint("donaciones", __name__, url_prefix="/donaciones")


@bp.route("/nueva")
def nueva():
    return ""
