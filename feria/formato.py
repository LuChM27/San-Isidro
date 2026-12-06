import re

from markupsafe import Markup

DENOMINACIONES = [100000, 50000, 20000, 10000, 5000, 2000, 1000]
CATEGORIAS = ["Comida", "Bebidas", "Artículos", "Rifas", "Dinero"]
MEDIOS = {"efectivo": "Efectivo", "transferencia": "Transferencia"}


def pesos(valor):
    if valor is None or valor == "":
        return ""
    return "$" + f"{int(round(valor)):,}".replace(",", ".")


def numero(valor):
    """Muestra 3.0 como 3 y 2.5 como 2,5."""
    if valor is None:
        return ""
    if float(valor).is_integer():
        return f"{int(valor):,}".replace(",", ".")
    return str(valor).replace(".", ",")


MAX_PESOS = 1_000_000_000
MAX_CANTIDAD = 1_000_000


def parse_pesos(texto):
    """'70.000' o '$70000' -> 70000. None si no es válido o es exagerado."""
    limpio = str(texto or "").replace("$", "").replace(".", "").replace(" ", "").strip()
    if not re.fullmatch(r"[0-9]{1,12}", limpio):
        return None
    valor = int(limpio)
    return valor if valor <= MAX_PESOS else None


def parse_cantidad(texto):
    limpio = str(texto or "").strip().replace(",", ".")
    try:
        valor = float(limpio)
    except ValueError:
        return None
    if valor != valor or abs(valor) > MAX_CANTIDAD:
        return None
    return valor


def plural(n, singular, plural_=None):
    return f"{n} {singular if n == 1 else (plural_ or singular + 's')}"


def registrar_filtros(app):
    app.jinja_env.filters["plural"] = plural
    app.jinja_env.filters["pesos"] = pesos
    app.jinja_env.filters["numero"] = numero
    app.jinja_env.globals.update(DENOMINACIONES=DENOMINACIONES, CATEGORIAS=CATEGORIAS, MEDIOS=MEDIOS)
