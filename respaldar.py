"""Copia segura de la base de datos a la carpeta respaldos/ (aunque el servidor esté encendido)."""
import os
import sqlite3
from datetime import datetime

BASE = os.path.dirname(os.path.abspath(__file__))
origen = os.path.join(BASE, "instance", "feria.db")
if not os.path.exists(origen):
    raise SystemExit("Todavía no hay base de datos (instance/feria.db). Inicia la app primero.")
os.makedirs(os.path.join(BASE, "respaldos"), exist_ok=True)
destino = os.path.join(BASE, "respaldos", f"feria-{datetime.now():%Y%m%d-%H%M%S}.db")
with sqlite3.connect(origen) as src, sqlite3.connect(destino) as dst:
    src.backup(dst)
print(f"Respaldo guardado en {destino}")
