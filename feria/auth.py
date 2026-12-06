import functools
import time

from flask import Blueprint, abort, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from .db import crear_usuario, get_db

bp = Blueprint("auth", __name__)

MAX_INTENTOS = 5
BLOQUEO_SEG = 300
_intentos = {}  # nombre -> (fallos, desde)


def login_required(view):
    @functools.wraps(view)
    def envuelta(*args, **kwargs):
        if g.user is None:
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)

    return envuelta


def admin_required(view):
    @functools.wraps(view)
    @login_required
    def envuelta(*args, **kwargs):
        if g.user["rol"] != "admin":
            abort(403)
        return view(*args, **kwargs)

    return envuelta


@bp.before_app_request
def cargar_usuario():
    uid = session.get("user_id")
    g.user = None
    if uid is not None:
        g.user = get_db().execute("SELECT * FROM usuarios WHERE id = ? AND activo = 1", (uid,)).fetchone()
        if g.user is None:
            session.clear()


def _pin_valido(pin):
    return pin.isdigit() and 4 <= len(pin) <= 8


@bp.route("/login", methods=("GET", "POST"))
def login():
    error = None
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        pin = request.form.get("pin", "")
        clave = nombre.lower()
        fallos, desde = _intentos.get(clave, (0, 0))
        if fallos >= MAX_INTENTOS and time.time() - desde < BLOQUEO_SEG:
            error = "Demasiados intentos. Espera 5 minutos."
        else:
            user = get_db().execute(
                "SELECT * FROM usuarios WHERE nombre = ? AND activo = 1", (nombre,)
            ).fetchone()
            if user and check_password_hash(user["pin_hash"], pin):
                _intentos.pop(clave, None)
                session.clear()
                session["user_id"] = user["id"]
                session.permanent = True
                return redirect(url_for("reportes.inicio"))
            fallos = fallos + 1 if time.time() - desde < BLOQUEO_SEG else 1
            _intentos[clave] = (fallos, time.time())
            error = "Usuario o PIN incorrecto."
    return render_template("login.html", error=error)


@bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))


@bp.route("/cambiar-pin", methods=("GET", "POST"))
@login_required
def cambiar_pin():
    if request.method == "POST":
        actual = request.form.get("actual", "")
        nuevo = request.form.get("nuevo", "")
        if not check_password_hash(g.user["pin_hash"], actual):
            flash("El PIN actual no es correcto.", "error")
        elif not _pin_valido(nuevo):
            flash("El PIN nuevo debe tener entre 4 y 8 números.", "error")
        elif nuevo != request.form.get("confirmar", ""):
            flash("Los PIN nuevos no coinciden.", "error")
        else:
            db = get_db()
            db.execute(
                "UPDATE usuarios SET pin_hash = ?, debe_cambiar_pin = 0 WHERE id = ?",
                (generate_password_hash(nuevo), g.user["id"]),
            )
            db.commit()
            flash("PIN actualizado.", "ok")
            return redirect(url_for("reportes.inicio"))
    return render_template("cambiar_pin.html")


@bp.route("/usuarios", methods=("GET", "POST"))
@admin_required
def usuarios():
    db = get_db()
    if request.method == "POST":
        accion = request.form.get("accion", "crear")
        if accion == "crear":
            nombre = request.form.get("nombre", "").strip()
            pin = request.form.get("pin", "")
            rol = request.form.get("rol", "cajero")
            if not nombre:
                flash("Escribe el nombre.", "error")
            elif not _pin_valido(pin):
                flash("El PIN debe tener entre 4 y 8 números.", "error")
            elif rol not in ("admin", "cajero"):
                flash("Rol inválido.", "error")
            elif db.execute("SELECT 1 FROM usuarios WHERE nombre = ?", (nombre,)).fetchone():
                flash("Ya existe un usuario con ese nombre.", "error")
            else:
                crear_usuario(nombre, pin, rol)
                flash(f"Usuario {nombre} creado.", "ok")
                return redirect(url_for("auth.usuarios"))
        else:
            uid = int(request.form.get("id", 0))
            if uid == g.user["id"]:
                flash("No puedes modificar tu propio usuario aquí.", "error")
            elif accion == "toggle":
                db.execute("UPDATE usuarios SET activo = 1 - activo WHERE id = ?", (uid,))
                db.commit()
            elif accion == "reset":
                pin = request.form.get("pin", "")
                if _pin_valido(pin):
                    db.execute(
                        "UPDATE usuarios SET pin_hash = ? WHERE id = ?", (generate_password_hash(pin), uid)
                    )
                    db.commit()
                    flash("PIN restablecido.", "ok")
                else:
                    flash("El PIN debe tener entre 4 y 8 números.", "error")
            return redirect(url_for("auth.usuarios"))
    lista = db.execute("SELECT * FROM usuarios ORDER BY activo DESC, nombre").fetchall()
    return render_template("usuarios.html", usuarios=lista)
