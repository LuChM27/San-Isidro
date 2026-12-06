import sqlite3
from datetime import datetime

from flask import current_app, g
from werkzeug.security import generate_password_hash

ESQUEMA = """
CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT UNIQUE NOT NULL COLLATE NOCASE,
    pin_hash TEXT NOT NULL,
    rol TEXT NOT NULL CHECK (rol IN ('admin', 'cajero')),
    activo INTEGER NOT NULL DEFAULT 1,
    debe_cambiar_pin INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS ventas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha TEXT NOT NULL,
    monto INTEGER NOT NULL,
    medio TEXT NOT NULL CHECK (medio IN ('efectivo', 'transferencia')),
    referencia TEXT,
    comprador TEXT,
    billetes_json TEXT NOT NULL,
    usuario_id INTEGER NOT NULL REFERENCES usuarios(id),
    anulada INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS donaciones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha TEXT NOT NULL,
    donante TEXT NOT NULL,
    telefono TEXT,
    articulo TEXT NOT NULL,
    cantidad REAL NOT NULL,
    unidad TEXT,
    categoria TEXT,
    valor_estimado INTEGER,
    usuario_id INTEGER NOT NULL REFERENCES usuarios(id),
    anulada INTEGER NOT NULL DEFAULT 0
);
"""


def ahora():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def crear_usuario(nombre, pin, rol, debe_cambiar_pin=False):
    db = get_db()
    db.execute(
        "INSERT INTO usuarios (nombre, pin_hash, rol, debe_cambiar_pin) VALUES (?, ?, ?, ?)",
        (nombre.strip(), generate_password_hash(pin), rol, int(debe_cambiar_pin)),
    )
    db.commit()


def init_db():
    db = get_db()
    db.executescript(ESQUEMA)
    if db.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0] == 0:
        crear_usuario("admin", "1234", "admin", debe_cambiar_pin=True)
    db.commit()
