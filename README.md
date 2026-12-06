# 🌽 Feria de San Isidro — Parroquia Nuestra Señora de Lourdes

Aplicación sencilla para llevar la **caja de la feria** desde el celular: cuánta plata entra, cómo entra (efectivo o transferencia), cuántos **bonos** (los billetes de la feria) se entregan y quién donó qué.

Funciona en un portátil con Windows que hace de servidor. Los voluntarios la abren desde sus celulares con un enlace de Cloudflare Tunnel. No hay que pagar hosting ni crear cuentas en ninguna parte.

<p align="center">
  <img src="docs/img/inicio.png" width="230" alt="Panel de inicio">
  <img src="docs/img/venta.png" width="230" alt="Venta de bonos">
  <img src="docs/img/donacion.png" width="230" alt="Registro de donación">
</p>

## ¿Qué hace?

| | |
|---|---|
| 💵 **Venta de bonos** | Escribes cuánto paga la persona y eliges **efectivo** o **transferencia** (con referencia opcional, por ejemplo Nequi). Luego marcas con **+ / −** cuántos billetes de bono entregas de cada valor ($1.000, $2.000, $5.000, $10.000, $20.000, $50.000, $100.000). Los bonos se dan **1 a 1** con lo pagado. La app te avisa si faltan o sobran bonos y no deja guardar hasta que cuadre. |
| 🎁 **Donaciones** | Registra **quién dona, qué dona y la cantidad**. Puedes agregar teléfono, unidad (kg, bultos, litros…), valor estimado y una categoría (Comida, Bebidas, Artículos, Rifas, Dinero u **Otro**, donde escribes la que quieras). |
| 📊 **Panel** | Muestra el total recaudado, cuánto entró en efectivo y cuánto por transferencia, cuántos billetes de cada valor se han entregado (sirve para cuadrar caja) y las últimas donaciones. |
| 📄 **Exportar** | Descarga todo en **Excel** (hojas Resumen, Ventas y Donaciones) o en **PDF** listo para imprimir. Puedes filtrar por fechas. |
| 👥 **Usuarios con PIN** | Cada voluntario entra con su nombre y PIN, y cada registro guarda quién lo hizo y a qué hora. Hay dos roles: **Cajero** (solo registra) y **Administrador** (además crea usuarios, exporta y anula). |
| ↩️ **Anular** | Si alguien se equivoca, un administrador **anula** el registro. No se borra: queda tachado, no suma en los totales y aparece marcado en los informes. |

---

## 🚀 Cómo ponerla a correr

### Paso 1 — Descargar (una sola vez)

1. Descarga la app con este enlace: **[⬇️ Descargar la Feria de San Isidro (.zip)](https://github.com/LuChM27/San-Isidro/archive/refs/heads/main.zip)**.
   También está en **[Releases](https://github.com/LuChM27/San-Isidro/releases/latest)**, como `feria-san-isidro.zip`.
2. Haz clic derecho sobre el archivo, elige **Extraer todo…** y descomprímelo, por ejemplo en el **Escritorio**.

### Paso 2 — Instalar Python (una sola vez)

1. Ve a <https://www.python.org/downloads/> y descarga Python 3.
2. Al abrir el instalador, **marca la casilla "Add python.exe to PATH"** ✅ y luego haz clic en *Install Now*.

### Paso 3 — Instalar Cloudflare Tunnel (una sola vez)

Abre el **menú Inicio**, busca **"Símbolo del sistema"**, ábrelo y pega:

```
winget install --id Cloudflare.cloudflared
```

Cuando termine, cierra esa ventana.

### Paso 4 — Encender la app (cada día de feria)

1. Abre la carpeta de la app y haz doble clic en **`iniciar.bat`**.
   - La primera vez tarda 1 o 2 minutos porque instala lo necesario. Necesita internet.
   - Si Windows muestra *"Windows protegió su PC"*, haz clic en **Más información → Ejecutar de todas formas**.
   - Se abre una **ventana negra** (el servidor) y el navegador en `http://localhost:5000`.
   - ⚠️ **No cierres la ventana negra** mientras dure la feria.
2. Haz doble clic en **`tunel.bat`**. Se abre otra ventana negra. Busca una línea con una dirección parecida a:
   ```
   https://palabras-al-azar.trycloudflare.com
   ```
   Esa es la dirección para los celulares. Mándala por WhatsApp a los voluntarios.
   - La dirección **cambia cada vez que abres `tunel.bat`**. Si lo reinicias, comparte la nueva.
   - Si todos están conectados al **mismo WiFi** que el portátil, también pueden usar la dirección `http://192.168.x.x:5000` que aparece en la ventana del servidor.

### Paso 5 — Primer ingreso

1. Entra con el usuario **`admin`** y el PIN **`1234`**.
2. La app te obliga a **cambiar el PIN**. No acepta PIN fáciles como 1234 o 0000.
3. Toca tu inicial (arriba a la derecha) y entra a **Usuarios**. Crea un usuario con PIN para cada voluntario de caja.
   - Cuando un voluntario entra por primera vez, la app también le pide cambiar el PIN.

### Paso 6 — Al terminar

1. Entra a **Exportar** y descarga el **Excel** y el **PDF**.
2. Haz doble clic en **`respaldar.bat`** para guardar una copia de la base de datos.
3. Cierra la ventana de **`tunel.bat`**. Así la app deja de estar en internet. Después cierra la del servidor.

---

## 💾 Respaldos y datos

- Todo se guarda en un solo archivo: **`instance\feria.db`**.
- **`respaldar.bat`** crea una copia con fecha y hora en la carpeta **`respaldos\`**. Se puede usar con la app encendida. Es buena idea hacerlo cada hora y al cerrar.
- Para empezar de cero en otra feria, mueve `instance\feria.db` a otra carpeta. La app crea una base nueva con `admin` / `1234`.

## 🔒 Seguridad

- El enlace del túnel es público, así que solo personas con usuario y PIN pueden entrar.
- Tras **5 PIN equivocados**, ese usuario queda bloqueado 5 minutos.
- Las sesiones duran 12 horas. Los formularios tienen protección contra envíos falsos (CSRF).
- No compartas el PIN de administrador. Para cajeros, usa usuarios con rol **Cajero**.

## ❓ Problemas comunes

| Problema | Solución |
|---|---|
| *"No se encontró Python"* | Reinstala Python marcando **"Add python.exe to PATH"** y vuelve a abrir `iniciar.bat`. |
| *"No se encontró cloudflared"* | Repite el Paso 3 y después cierra y vuelve a abrir `tunel.bat`. |
| El celular no abre el enlace | Revisa que **las dos** ventanas negras (servidor y túnel) sigan abiertas y que el portátil tenga internet. |
| *"La página expiró"* | Vuelve atrás, recarga la página e intenta otra vez. |
| Olvidé el PIN de un cajero | Un administrador entra a **Usuarios → Opciones → Restablecer PIN**. |
| El portátil se suspende | En Windows, en **Configuración → Sistema → Energía**, pon "Suspender" en **Nunca** mientras dure la feria. |

---

## 🛠️ Para desarrolladores

**Publicar una versión:** en GitHub ve a **Releases → Draft a new release**, crea la etiqueta (por ejemplo `v1.0.0`) y haz clic en **Publish**. La acción `.github/workflows/release.yml` arma `feria-san-isidro.zip` y lo adjunta al release automáticamente.

Python 3.10+, Flask, SQLite, openpyxl, reportlab y waitress.

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt pytest
.venv/bin/pytest -q                       # pruebas
.venv/bin/python run.py --sin-navegador   # servidor en http://localhost:5000
```

```
feria/
  auth.py         usuarios, PIN, roles, CSRF
  ventas.py       venta de bonos
  donaciones.py   donaciones
  reportes.py     panel, anulación, rutas de exportación
  exportes.py     generación de Excel y PDF
  db.py           esquema SQLite
  templates/  static/
tests/            pruebas con pytest
```
