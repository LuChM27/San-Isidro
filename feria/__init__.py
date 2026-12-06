import os
import secrets
from datetime import timedelta

from flask import Flask

from .formato import registrar_filtros


def _clave_secreta(instance_path):
    ruta = os.path.join(instance_path, "secret_key")
    if not os.path.exists(ruta):
        with open(ruta, "w") as f:
            f.write(secrets.token_hex(32))
    with open(ruta) as f:
        return f.read().strip()


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    os.makedirs(app.instance_path, exist_ok=True)
    app.config.update(
        DATABASE=os.path.join(app.instance_path, "feria.db"),
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_HTTPONLY=True,
        PERMANENT_SESSION_LIFETIME=timedelta(hours=12),
    )
    if test_config:
        app.config.update(test_config)
    if not app.config.get("SECRET_KEY"):
        app.config["SECRET_KEY"] = _clave_secreta(app.instance_path)

    from . import auth, db, donaciones, reportes, ventas

    app.teardown_appcontext(db.close_db)
    with app.app_context():
        db.init_db()

    registrar_filtros(app)
    app.jinja_env.globals["csrf"] = auth.csrf_input
    app.register_blueprint(auth.bp)
    app.register_blueprint(ventas.bp)
    app.register_blueprint(donaciones.bp)
    app.register_blueprint(reportes.bp)
    return app
