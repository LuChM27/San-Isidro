# Feria San Isidro – Parroquia Nuestra Señora de Lourdes — Diseño

## Intención
Registrar durante la feria: (1) la venta de bonos (billetes colombianos falsos que sirven de dinero en la feria) según el medio de pago (efectivo o transferencia), y (2) las donaciones recibidas (quién dona, qué y cuánto). Exportar todo a Excel y PDF. Debe ser bonito, fácil y usable en celular.

## Despliegue
Un portátil Windows actúa como servidor; otros dispositivos acceden por Cloudflare Tunnel.

## Decisiones
- **Stack:** Python + Flask + SQLite (`feria.db`), openpyxl (Excel), reportlab (PDF). Arranque con `iniciar.bat`.
- **Acceso:** usuarios con nombre + PIN (hash). Roles: `admin` (usuarios, exportar, anular) y `cajero` (registrar). Primer arranque crea `admin` / PIN `1234` que debe cambiarse.
- **Bonos:** siempre 1:1 con lo pagado. El cajero marca cuántos billetes de cada denominación entrega ($1.000, 2.000, 5.000, 10.000, 20.000, 50.000, 100.000); la app valida que la suma = monto pagado. Se guarda medio, referencia opcional, usuario y hora.
- **Donaciones:** obligatorios donante, artículo, cantidad. Opcionales: teléfono, categoría (lista: Comida, Bebidas, Artículos, Rifas, Dinero, u "Otro" con texto libre), unidad, valor estimado.
- **Anulación:** el admin anula (no borra) registros; los anulados se excluyen de totales y se marcan en exportes.
- **Panel:** totales por medio de pago, bonos entregados por denominación, donaciones recientes.
- **Exportar:** Excel (hojas Ventas, Donaciones, Resumen) y PDF, con filtro opcional de fechas.

## Enfoques considerados
- Flask+SQLite (elegido): simple en Windows, BD en un archivo.
- Node+Express: equivalente, librerías PDF/Excel más pesadas.
- .exe empaquetado: no requiere instalación pero difícil de mantener/probar.

## No-objetivos
Control de gasto de bonos dentro de la feria, inventario por puesto.
