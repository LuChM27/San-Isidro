import functools
import secrets
import threading
import time

from flask import Blueprint, abort, current_app, flash, g, redirect, render_template, request, session, url_for
from markupsafe import Markup
from werkzeug.security import check_password_hash, generate_password_hash

from .db import crear_usuario, get_db

bp = Blueprint("auth", __name__)

MAX_INTENTOS = 5
BLOQUEO_SEG = 300
_intentos = {}  # nombre -> (fallos, desde)
_candado = threading.Lock()
_HASH_FALSO = generate_password_hash("no-existe")
PINES_FACILES = {"1234", "12345", "123456", "4321", "1111", "0000", "2580", "123123"}
LIBRES_PIN_INICIAL = {"auth.cambiar_pin", "auth.logout", "static"}


def csrf_token():
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(16)
    return session["csrf"]


def csrf_input():
    return Markup('<input type="hidden" name="csrf_token" value="%s">' % csrf_token())


@bp.before_app_request
def verificar_csrf():
    if request.method == "POST" and current_app.config.get("CSRF_ENABLED", True):
        enviado = request.form.get("csrf_token", "")
        if not enviado or not secrets.compare_digest(enviado, session.get("csrf", "")):
            abort(400, "La página expiró. Vuelve atrás, recarga e intenta de nuevo.")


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
        elif g.user["debe_cambiar_pin"] and request.endpoint not in LIBRES_PIN_INICIAL:
            return redirect(url_for("auth.cambiar_pin"))


def _pin_valido(pin):
    return pin.isdecimal() and pin.isascii() and 4 <= len(pin) <= 8


def _pin_facil(pin):
    return pin in PINES_FACILES or len(set(pin)) == 1


@bp.route("/login", methods=("GET", "POST"))
def login():
    error = None
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        pin = request.form.get("pin", "")
        clave = nombre.lower()
        with _candado:
            fallos, desde = _intentos.get(clave, (0, 0))
            bloqueado = fallos >= MAX_INTENTOS and time.time() - desde < BLOQUEO_SEG
        if bloqueado:
            error = "Demasiados intentos. Espera 5 minutos."
        else:
            user = get_db().execute(
                "SELECT * FROM usuarios WHERE nombre = ? AND activo = 1", (nombre,)
            ).fetchone()
            correcto = check_password_hash(user["pin_hash"] if user else _HASH_FALSO, pin)
            if user and correcto:
                with _candado:
                    _intentos.pop(clave, None)
                session.clear()
                session["user_id"] = user["id"]
                session.permanent = True
                return redirect(url_for("reportes.inicio"))
            with _candado:
                fallos, desde = _intentos.get(clave, (0, 0))
                fallos = fallos + 1 if time.time() - desde < BLOQUEO_SEG else 1
                _intentos[clave] = (fallos, time.time())
            time.sleep(current_app.config.get("LOGIN_DELAY", 1))
            error = "Usuario o PIN incorrecto."
    return render_template("login.html", error=error)


@bp.route("/logout", methods=("POST",))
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
        elif _pin_facil(nuevo):
            flash("Ese PIN es muy fácil de adivinar. Elige otro.", "error")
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
            texto_id = request.form.get("id", "")
            uid = int(texto_id) if texto_id.isdecimal() else 0
            if not uid:
                flash("Usuario inválido.", "error")
            elif uid == g.user["id"]:
                flash("No puedes modificar tu propio usuario aquí.", "error")
            elif accion == "toggle":
                db.execute("UPDATE usuarios SET activo = 1 - activo WHERE id = ?", (uid,))
                db.commit()
            elif accion == "reset":
                pin = request.form.get("pin", "")
                if _pin_valido(pin):
                    db.execute(
                        "UPDATE usuarios SET pin_hash = ?, debe_cambiar_pin = 1 WHERE id = ?",
                        (generate_password_hash(pin), uid),
                    )
                    db.commit()
                    flash("PIN restablecido.", "ok")
                else:
                    flash("El PIN debe tener entre 4 y 8 números.", "error")
            return redirect(url_for("auth.usuarios"))
    lista = db.execute("SELECT * FROM usuarios ORDER BY activo DESC, nombre").fetchall()
    return render_template("usuarios.html", usuarios=lista)
