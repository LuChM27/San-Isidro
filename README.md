# 🌽 Feria de San Isidro — Parroquia Nuestra Señora de Lourdes

App sencilla para la caja de la feria:

- **Venta de bonos.** Registra si el pago llega en **efectivo** o por **transferencia** y cuántos billetes de bono de cada valor se entregan ($1.000 a $100.000). Los bonos se dan 1 a 1 con lo pagado, y la app avisa si la suma de los billetes no cuadra.
- **Donaciones.** Registra quién dona, qué dona y cuánto. Teléfono, unidad, categoría (con opción **Otro**) y valor estimado son opcionales.
- **Panel.** Muestra los totales por medio de pago, los bonos entregados por denominación (para cuadrar caja) y las últimas donaciones.
- **Exportar** a **Excel** y **PDF**, con filtro por fechas (solo administradores).
- **Usuarios con PIN.** Cada registro guarda quién lo hizo. Los administradores pueden anular registros: no se borran, quedan marcados como anulados.

Funciona en celular, tableta y computador.

---

## 1. Preparar el portátil (una sola vez)

1. Instala **Python 3** desde <https://www.python.org/downloads/>.
   ⚠️ En el instalador marca la casilla **"Add Python to PATH"**.
2. Descarga esta carpeta: botón verde **Code → Download ZIP** en GitHub. Descomprímela, por ejemplo en el Escritorio.
3. Instala Cloudflare Tunnel. Abre *Símbolo del sistema* y escribe:
   ```
   winget install --id Cloudflare.cloudflared
   ```

## 2. El día de la feria

1. Haz doble clic en **`iniciar.bat`**. La primera vez tarda un poco porque instala lo necesario. Se abre el navegador en `http://localhost:5000`.
   **No cierres esa ventana negra**: es el servidor.
2. Haz doble clic en **`tunel.bat`**. Aparecerá una dirección parecida a
   `https://palabras-al-azar.trycloudflare.com`. Ábrela en los celulares.
   La dirección cambia cada vez que abres el túnel.
3. Ingresa con el usuario **`admin`** y el PIN **`1234`**. La app te pedirá cambiar el PIN; hazlo de inmediato.
4. Entra a **Menú (tu inicial arriba a la derecha) → Usuarios** y crea un usuario con PIN para cada voluntario de caja.

> Si todos están en la misma red WiFi, también pueden entrar sin túnel con la dirección que muestra la ventana del servidor (`http://192.168.x.x:5000`).

## 3. Respaldos

Todo se guarda en un solo archivo: `instance\feria.db`.
Haz doble clic en **`respaldar.bat`** de vez en cuando (por ejemplo, cada hora y al cerrar). Guarda una copia con fecha en la carpeta `respaldos\`.
Al terminar la feria, exporta el **Excel** y el **PDF** desde **Exportar**.

## Seguridad

- Tras 5 PIN incorrectos seguidos, ese usuario queda bloqueado 5 minutos.
- Los cajeros solo registran. Exportar, anular y gestionar usuarios es solo para administradores.
- Cuando acabe la feria, cierra `tunel.bat` para que la app deje de estar en internet.

---

## Para desarrolladores

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt pytest
.venv/bin/pytest -q      # pruebas
.venv/bin/python run.py  # servidor en :5000
```

Estructura: `feria/` (Flask: `auth.py`, `ventas.py`, `donaciones.py`, `reportes.py`, `exportes.py`, `db.py`), `tests/`, `docs/`.
