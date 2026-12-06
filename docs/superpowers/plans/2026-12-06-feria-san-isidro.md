# Feria San Isidro Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** App web Flask para registrar ventas de bonos y donaciones de la feria, con exportes Excel/PDF.

**Architecture:** Paquete `feria/` con app factory; `db.py` (SQLite + esquema), `auth.py` (PIN, roles), `ventas.py`, `donaciones.py`, `reportes.py` (consultas + Excel/PDF). Plantillas Jinja mobile-first con un solo CSS.

**Tech Stack:** Python 3.10+, Flask, SQLite, openpyxl, reportlab, waitress (servidor en Windows), pytest.

**Spec:** `docs/superpowers/specs/2026-12-06-feria-san-isidro-design.md`

## Global Constraints
- Interfaz en español; montos en pesos colombianos, formato `$70.000`.
- Denominaciones: 1000, 2000, 5000, 10000, 20000, 50000, 100000.
- Medios: `efectivo`, `transferencia`. Bonos 1:1.
- Categorías: Comida, Bebidas, Artículos, Rifas, Dinero, Otro (texto libre).
- PIN almacenado con `werkzeug.security` hash. Admin inicial `admin`/`1234`.
- Registros anulados nunca se borran; se excluyen de totales.

## Review Focus
- Suma de billetes ≠ monto → rechazar con mensaje, conservando lo digitado.
- Montos/cantidades negativos, cero o no numéricos → rechazar.
- Categoría "Otro" sin texto → rechazar.
- Cajero intentando exportar/anular/gestionar usuarios → 403.
- Exportes con cero registros o con filtro de fechas vacío → archivo válido.

---

### Task 1: Base, BD y autenticación
**Files:** `feria/__init__.py`, `feria/db.py`, `feria/auth.py`, `tests/conftest.py`, `tests/test_auth.py`, `requirements.txt`
**Produces:** `create_app(test_config=None)`, `get_db()`, `login_required`, `admin_required`; tablas `usuarios(id,nombre UNIQUE,pin_hash,rol,activo)`, `ventas(id,fecha,monto,medio,referencia,billetes_json,usuario_id,anulada)`, `donaciones(id,fecha,donante,telefono,articulo,cantidad,unidad,categoria,valor_estimado,usuario_id,anulada)`.
- [ ] Tests: login correcto redirige a `/`; PIN incorrecto muestra error; `/` sin sesión redirige a `/login`; cajero en `/usuarios` → 403; admin crea usuario.
- [ ] Implementar; pytest pasa; commit.

### Task 2: Ventas de bonos
**Files:** `feria/ventas.py`, `templates/ventas/*.html`, `tests/test_ventas.py`
**Produces:** `validar_venta(monto, medio, billetes: dict[int,int]) -> list[str]` (errores).
- [ ] Tests: venta 70000 con {50000:1,20000:1} se guarda; suma distinta → error; monto ≤0 → error; medio inválido → error.
- [ ] Implementar con UI +/− por denominación y total en vivo; commit.

### Task 3: Donaciones
**Files:** `feria/donaciones.py`, `templates/donaciones/*.html`, `tests/test_donaciones.py`
**Produces:** `validar_donacion(form) -> (dict, list[str])`.
- [ ] Tests: solo obligatorios se guarda; "Otro" usa texto libre como categoría; "Otro" vacío → error; cantidad ≤0 → error.
- [ ] Implementar; commit.

### Task 4: Panel, anulación y exportes
**Files:** `feria/reportes.py`, `templates/panel.html`, `tests/test_reportes.py`
**Produces:** `resumen(desde=None, hasta=None) -> dict` con `total_efectivo,total_transferencia,billetes,num_donaciones`; `/exportar/excel`, `/exportar/pdf`, `/anular/<tipo>/<id>`.
- [ ] Tests: resumen excluye anuladas; Excel tiene hojas Ventas/Donaciones/Resumen; PDF empieza con `%PDF`; exportes vacíos válidos; cajero → 403.
- [ ] Implementar; commit.

### Task 5: Arranque Windows y documentación
**Files:** `run.py`, `iniciar.bat`, `README.md`
- [ ] `run.py` sirve con waitress en `0.0.0.0:5000`; `iniciar.bat` crea venv, instala requisitos y ejecuta; README explica Cloudflare Tunnel (`cloudflared tunnel --url http://localhost:5000`).
- [ ] Prueba manual con Playwright en viewport móvil; commit y push.
