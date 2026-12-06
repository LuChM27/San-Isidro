"""Generación de archivos Excel y PDF."""
import io
from xml.sax.saxutils import escape
from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from .formato import MEDIOS, numero, pesos

TITULO = "Feria de San Isidro"
PARROQUIA = "Parroquia Nuestra Señora de Lourdes"
VERDE = "1F6B3A"
FORMATO_PESOS = '"$"#,##0'


def _periodo(desde, hasta):
    if desde and hasta:
        return f"Del {desde} al {hasta}"
    if desde:
        return f"Desde {desde}"
    if hasta:
        return f"Hasta {hasta}"
    return "Todo el período"


def _billetes_texto(billetes):
    return ", ".join(f"{c}×{pesos(d)}" for d, c in sorted(billetes.items(), reverse=True) if c)


def _estado(fila):
    return "ANULADA" if fila["anulada"] else "OK"


# ---------- Excel ----------

def _hoja(ws, encabezados, filas, anchos, columnas_pesos=()):
    ws.append(encabezados)
    for celda in ws[1]:
        celda.font = Font(bold=True, color="FFFFFF")
        celda.fill = PatternFill("solid", fgColor=VERDE)
        celda.alignment = Alignment(vertical="center")
    gris = Font(color="999999", strike=True)
    for fila in filas:
        ws.append(fila)
        for celda in ws[ws.max_row]:
            if isinstance(celda.value, str) and celda.value[:1] in ("=", "+", "-", "@"):
                celda.data_type = "s"  # evita que Excel lo interprete como fórmula
        if fila and fila[-1] == "ANULADA":
            for celda in ws[ws.max_row]:
                celda.font = gris
    for i, ancho in enumerate(anchos, start=1):
        ws.column_dimensions[get_column_letter(i)].width = ancho
    for col in columnas_pesos:
        for (celda,) in ws.iter_rows(min_row=2, min_col=col, max_col=col):
            celda.number_format = FORMATO_PESOS
    ws.freeze_panes = "A2"
    if filas:
        ws.auto_filter.ref = ws.dimensions


def generar_excel(ventas, donaciones, r, desde=None, hasta=None):
    wb = Workbook()
    ws = wb.active
    ws.title = "Resumen"
    ws.append([TITULO])
    ws["A1"].font = Font(bold=True, size=16, color=VERDE)
    ws.append([PARROQUIA])
    ws.append([f"{_periodo(desde, hasta)} · Generado {datetime.now():%Y-%m-%d %H:%M}"])
    ws.append([])
    filas = [
        ("Recaudado en efectivo", r["total_efectivo"], True),
        ("Recaudado por transferencia", r["total_transferencia"], True),
        ("TOTAL RECAUDADO (= bonos entregados)", r["total"], True),
        ("Número de ventas", r["num_ventas"], False),
        ("Registros anulados", r["num_anuladas"], False),
        ("Donaciones recibidas", r["num_donaciones"], False),
        ("Donantes distintos", r["num_donantes"], False),
        ("Valor estimado donado", r["valor_donado"], True),
    ]
    for etiqueta, valor, es_pesos in filas:
        ws.append([etiqueta, valor])
        if es_pesos:
            ws.cell(ws.max_row, 2).number_format = FORMATO_PESOS
        if etiqueta.startswith("TOTAL"):
            ws.cell(ws.max_row, 1).font = ws.cell(ws.max_row, 2).font = Font(bold=True)
    ws.append([])
    ws.append(["Bonos entregados por denominación", "Cantidad", "Valor"])
    for celda in ws[ws.max_row]:
        celda.font = Font(bold=True, color="FFFFFF")
        celda.fill = PatternFill("solid", fgColor=VERDE)
    for d, c in r["billetes"].items():
        ws.append([pesos(d), c, d * c])
        ws.cell(ws.max_row, 3).number_format = FORMATO_PESOS
    ws.column_dimensions["A"].width = 40
    ws.column_dimensions["B"].width = 16
    ws.column_dimensions["C"].width = 16

    _hoja(
        wb.create_sheet("Ventas de bonos"),
        ["#", "Fecha", "Monto", "Medio", "Referencia", "Billetes entregados", "Registró", "Estado"],
        [[v["id"], v["fecha"], v["monto"], MEDIOS[v["medio"]], v["referencia"] or "",
          _billetes_texto(v["billetes"]), v["usuario"], _estado(v)] for v in ventas],
        [6, 20, 14, 15, 24, 40, 16, 11],
        columnas_pesos=(3,),
    )
    _hoja(
        wb.create_sheet("Donaciones"),
        ["#", "Fecha", "Donante", "Teléfono", "Artículo", "Cantidad", "Unidad", "Categoría",
         "Valor estimado", "Registró", "Estado"],
        [[d["id"], d["fecha"], d["donante"], d["telefono"] or "", d["articulo"], d["cantidad"],
          d["unidad"] or "", d["categoria"] or "", d["valor_estimado"], d["usuario"], _estado(d)]
         for d in donaciones],
        [6, 20, 26, 16, 30, 10, 12, 16, 15, 16, 11],
        columnas_pesos=(9,),
    )
    salida = io.BytesIO()
    wb.save(salida)
    salida.seek(0)
    return salida


# ---------- PDF ----------

def _tabla(datos, anchos, alinear_derecha=()):
    t = Table(datos, colWidths=anchos, repeatRows=1)
    estilo = [
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#" + VERDE)),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#FBF7EE")]),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#E8DFCF")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    for col in alinear_derecha:
        estilo.append(("ALIGN", (col, 0), (col, -1), "RIGHT"))
    for i, fila in enumerate(datos[1:], start=1):
        if fila and fila[-1] == "ANULADA":
            estilo.append(("TEXTCOLOR", (0, i), (-1, i), colors.HexColor("#999999")))
    t.setStyle(TableStyle(estilo))
    return t


def generar_pdf(ventas, donaciones, r, desde=None, hasta=None):
    salida = io.BytesIO()
    doc = SimpleDocTemplate(salida, pagesize=landscape(letter), leftMargin=1.5 * cm, rightMargin=1.5 * cm,
                            topMargin=1.5 * cm, bottomMargin=1.5 * cm, title=f"{TITULO} - Informe")
    est = getSampleStyleSheet()
    h1 = ParagraphStyle("h1", parent=est["Title"], textColor=colors.HexColor("#" + VERDE), alignment=0, spaceAfter=2)
    h2 = ParagraphStyle("h2", parent=est["Heading2"], textColor=colors.HexColor("#" + VERDE), spaceBefore=14)
    celda = ParagraphStyle("celda", parent=est["BodyText"], fontSize=8.5, leading=10)
    p = lambda t: Paragraph(escape(str(t or "")), celda)

    hist = [
        Paragraph(TITULO, h1),
        Paragraph(f"{PARROQUIA} · {_periodo(desde, hasta)} · Generado {datetime.now():%Y-%m-%d %H:%M}", est["Normal"]),
        Spacer(1, 10),
    ]
    resumen_tabla = [
        ["Concepto", "Valor"],
        ["Recaudado en efectivo", pesos(r["total_efectivo"])],
        ["Recaudado por transferencia", pesos(r["total_transferencia"])],
        ["TOTAL RECAUDADO (= bonos entregados)", pesos(r["total"])],
        ["Ventas registradas", str(r["num_ventas"])],
        ["Donaciones recibidas / donantes", f"{r['num_donaciones']} / {r['num_donantes']}"],
        ["Valor estimado donado", pesos(r["valor_donado"])],
        ["Registros anulados", str(r["num_anuladas"])],
    ]
    billetes_tabla = [["Bono", "Cantidad", "Valor"]] + [
        [pesos(d), str(c), pesos(d * c)] for d, c in r["billetes"].items()
    ]
    lado = Table([[_tabla(resumen_tabla, [7 * cm, 4 * cm], (1,)), _tabla(billetes_tabla, [3 * cm, 2.5 * cm, 3.5 * cm], (1, 2))]],
                 colWidths=[12 * cm, 10 * cm])
    lado.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    hist += [Paragraph("Resumen", h2), lado]

    hist.append(Paragraph("Ventas de bonos", h2))
    if ventas:
        datos = [["#", "Fecha", "Monto", "Medio", "Referencia", "Billetes", "Registró", "Estado"]] + [
            [v["id"], v["fecha"][:16], pesos(v["monto"]), MEDIOS[v["medio"]], p(v["referencia"]),
             p(_billetes_texto(v["billetes"])), p(v["usuario"]), _estado(v)] for v in ventas
        ]
        hist.append(_tabla(datos, [1 * cm, 2.8 * cm, 2.3 * cm, 2.6 * cm, 4 * cm, 6.5 * cm, 2.8 * cm, 2 * cm], (2,)))
    else:
        hist.append(Paragraph("No hay ventas en este período.", est["Normal"]))

    hist.append(Paragraph("Donaciones", h2))
    if donaciones:
        datos = [["#", "Fecha", "Donante", "Teléfono", "Artículo", "Cantidad", "Categoría", "Valor est.", "Estado"]] + [
            [d["id"], d["fecha"][:16], p(d["donante"]), p(d["telefono"]), p(d["articulo"]),
             p(f"{numero(d['cantidad'])} {d['unidad'] or ''}"), p(d["categoria"]),
             pesos(d["valor_estimado"]), _estado(d)] for d in donaciones
        ]
        hist.append(_tabla(datos, [1 * cm, 2.8 * cm, 4 * cm, 2.6 * cm, 5 * cm, 2.4 * cm, 2.6 * cm, 2.2 * cm, 2 * cm], (7,)))
    else:
        hist.append(Paragraph("No hay donaciones en este período.", est["Normal"]))

    def pie(canvas, doc_):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#6F655C"))
        canvas.drawString(1.5 * cm, 0.9 * cm, f"{TITULO} · {PARROQUIA}")
        canvas.drawRightString(landscape(letter)[0] - 1.5 * cm, 0.9 * cm, f"Página {doc_.page}")
        canvas.restoreState()

    doc.build(hist, onFirstPage=pie, onLaterPages=pie)
    salida.seek(0)
    return salida
