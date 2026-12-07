# pdf_generators/pdf_theme.py
"""
Tema visual y utilidades de maquetación compartidas por todos los generadores
de PDF (ReportLab) del proyecto. Centraliza colores, tipografías, tablas,
pie de página y bloque de firmas para que los 5 documentos (Obra, Suministro,
Prestación de Servicios, Orden de Servicio y Otrosí) luzcan como una única
familia de documentos corporativos, ejecutivos y consistentes.
"""

import os
import re
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle

# --------------------------------------------------------------------------
# Paleta corporativa
# --------------------------------------------------------------------------
COLOR_PRIMARY = colors.HexColor("#0B3D63")        # Azul marino corporativo
COLOR_PRIMARY_LIGHT = colors.HexColor("#E8F0F7")  # Tinte azul claro (columna de etiquetas)
COLOR_TEXT = colors.HexColor("#1C1C1C")
COLOR_MUTED = colors.HexColor("#5A6B7A")
COLOR_GRID = colors.HexColor("#C3CDD6")
COLOR_ROW_ALT = colors.HexColor("#F5F8FA")
COLOR_ROW_BASE = colors.white
COLOR_RULE = colors.HexColor("#9FB3C4")

# --------------------------------------------------------------------------
# Paletas por contratante (marca). Sobrias y ejecutivas. La paleta por defecto
# reproduce EXACTAMENTE los valores de arriba (el documento no cambia si no hay
# marca). 'activar_paleta_por_contratante' reasigna las 8 globales de color.
# --------------------------------------------------------------------------
_CLAVES_PALETA = (
    "COLOR_PRIMARY", "COLOR_PRIMARY_LIGHT", "COLOR_TEXT", "COLOR_MUTED",
    "COLOR_GRID", "COLOR_ROW_ALT", "COLOR_ROW_BASE", "COLOR_RULE",
)

PALETAS = {
    # Azul marino actual (sin cambios).
    "default": {
        "COLOR_PRIMARY": "#0B3D63", "COLOR_PRIMARY_LIGHT": "#E8F0F7", "COLOR_TEXT": "#1C1C1C",
        "COLOR_MUTED": "#5A6B7A", "COLOR_GRID": "#C3CDD6", "COLOR_ROW_ALT": "#F5F8FA",
        "COLOR_ROW_BASE": "#FFFFFF", "COLOR_RULE": "#9FB3C4",
    },
    # Grafito / carbón (coherente con Ingeurbanismo.png); monocromo, serio.
    "ingeurbanismo": {
        "COLOR_PRIMARY": "#2D2C2A", "COLOR_PRIMARY_LIGHT": "#ECEBEA", "COLOR_TEXT": "#1C1C1C",
        "COLOR_MUTED": "#6B6764", "COLOR_GRID": "#C9C6C3", "COLOR_ROW_ALT": "#F6F5F4",
        "COLOR_ROW_BASE": "#FFFFFF", "COLOR_RULE": "#9A9693",
    },
    # Carmín/escarlata atenuado + crema (coherente con Rombo.jpg); sin saturación excesiva.
    "rombo": {
        "COLOR_PRIMARY": "#8E1A28", "COLOR_PRIMARY_LIGHT": "#F4ECEA", "COLOR_TEXT": "#1C1C1C",
        "COLOR_MUTED": "#7A5B5E", "COLOR_GRID": "#D8C7C5", "COLOR_ROW_ALT": "#FBF5F4",
        "COLOR_ROW_BASE": "#FFFFFF", "COLOR_RULE": "#B5938F",
    },
}

LOGOS = {
    "ingeurbanismo": os.path.join(os.getcwd(), "caja", "Ingeurbanismo.png"),
    "rombo": os.path.join(os.getcwd(), "caja", "Rombo.jpg"),
}


def _marca_de_contratante(employer_name):
    """Detecta la marca a partir del nombre del contratante (coincidencia flexible:
    ignora puntos, espacios y mayúsculas). Devuelve 'ingeurbanismo', 'rombo' o 'default'."""
    s = "".join(ch for ch in str(employer_name or "").lower() if ch.isalnum())
    if "ingeurbanismo" in s:
        return "ingeurbanismo"
    if "rombo" in s:  # ROMBO ESCARLATA SAS
        return "rombo"
    return "default"


def _aplicar_paleta(nombre):
    """Reasigna las 8 variables globales de color a la paleta indicada."""
    pal = PALETAS.get(nombre, PALETAS["default"])
    g = globals()
    for clave in _CLAVES_PALETA:
        valor = pal.get(clave)
        if valor:
            g[clave] = colors.HexColor(valor)


def usar_paleta_default():
    """Fuerza la paleta azul por defecto (para documentos que NO llevan marca)."""
    _aplicar_paleta("default")


def activar_paleta_por_contratante(employer_name):
    """Activa la paleta de marca según el contratante y devuelve la ruta del logo (o None).

    INGEURBANISMO -> grafito + caja/Ingeurbanismo.png; ROMBO ESCARLATA -> carmín +
    caja/Rombo.jpg; cualquier otro -> paleta por defecto y sin logo. Nunca lanza excepción.
    """
    marca = _marca_de_contratante(employer_name)
    _aplicar_paleta(marca)
    ruta = LOGOS.get(marca)
    if ruta and os.path.exists(ruta):
        return ruta
    return None


def activar_paleta_marca(nombre):
    """Activa una paleta por nombre ('ingeurbanismo', 'rombo', 'default') y devuelve la ruta
    de su logo (o None si no tiene o no existe). Útil para documentos con marca fija,
    independiente del contratante (p. ej. el Contrato de Construcción). Nunca lanza excepción."""
    _aplicar_paleta(nombre)
    ruta = LOGOS.get(nombre)
    if ruta and os.path.exists(ruta):
        return ruta
    return None


MARGIN = 1 * inch
FOOTER_TEXT = "© HEBITECH. Todos los derechos reservados."

MESES_ES = {
    1: "enero", 2: "febrero", 3: "marzo", 4: "abril", 5: "mayo", 6: "junio",
    7: "julio", 8: "agosto", 9: "septiembre", 10: "octubre", 11: "noviembre", 12: "diciembre",
}


def fecha_larga_es(fecha=None):
    """Devuelve una fecha en formato largo en español (evita depender del locale del SO)."""
    fecha = fecha or datetime.now()
    return f"{fecha.day} de {MESES_ES[fecha.month]} de {fecha.year}"


_base_styles = getSampleStyleSheet()


def get_styles():
    """Diccionario de estilos de párrafo reutilizables por todos los generadores."""
    return {
        "doc_title": ParagraphStyle(
            "DocTitle", parent=_base_styles["Title"], fontName="Helvetica-Bold",
            fontSize=16, leading=19, textColor=COLOR_PRIMARY, alignment=TA_CENTER,
            spaceAfter=0,
        ),
        "doc_subtitle": ParagraphStyle(
            "DocSubtitle", parent=_base_styles["Normal"], fontName="Helvetica",
            fontSize=9.5, leading=12, textColor=COLOR_MUTED, alignment=TA_CENTER,
        ),
        "section_title": ParagraphStyle(
            "SectionTitle", parent=_base_styles["Heading2"], fontName="Helvetica-Bold",
            fontSize=11, leading=14, textColor=colors.white, alignment=TA_LEFT,
            spaceBefore=0, spaceAfter=0,
        ),
        "cell_label": ParagraphStyle(
            "CellLabel", parent=_base_styles["BodyText"], fontName="Helvetica-Bold",
            fontSize=8.5, leading=10.5, textColor=COLOR_PRIMARY,
        ),
        "cell_value": ParagraphStyle(
            "CellValue", parent=_base_styles["BodyText"], fontName="Helvetica",
            fontSize=8.5, leading=10.5, textColor=COLOR_TEXT, wordWrap="CJK",
        ),
        "clause_title": ParagraphStyle(
            "ClauseTitle", parent=_base_styles["BodyText"], fontName="Helvetica-Bold",
            fontSize=10.5, leading=13, textColor=COLOR_PRIMARY,
            spaceBefore=6, spaceAfter=4, keepWithNext=True,
        ),
        "clause_body": ParagraphStyle(
            "ClauseBody", parent=_base_styles["BodyText"], fontName="Helvetica",
            fontSize=9.5, leading=13.5, alignment=TA_JUSTIFY, textColor=COLOR_TEXT,
            spaceBefore=0, spaceAfter=6,
        ),
        "intro": ParagraphStyle(
            "Intro", parent=_base_styles["BodyText"], fontName="Helvetica-Oblique",
            fontSize=9.5, leading=13.5, alignment=TA_JUSTIFY, textColor=COLOR_MUTED,
            spaceBefore=4, spaceAfter=8,
        ),
        "signature_role": ParagraphStyle(
            "SignatureRole", parent=_base_styles["Normal"], fontName="Helvetica-Bold",
            fontSize=9.5, leading=12, textColor=COLOR_PRIMARY, alignment=TA_CENTER,
        ),
        "signature_line": ParagraphStyle(
            "SignatureLineText", parent=_base_styles["Normal"], fontName="Helvetica",
            fontSize=8.5, leading=11, textColor=COLOR_TEXT, alignment=TA_CENTER,
        ),
    }


class PageCursor:
    """Mantiene el estado de paginación (posición vertical y número de página)."""

    def __init__(self, page_width, page_height, page_number=1):
        self.page_width = page_width
        self.page_height = page_height
        self.page_number = page_number
        self.y = page_height - MARGIN


def draw_document_header(c, cursor, titulo, referencia=None, logo_path=None):
    """Dibuja el título principal del documento y una barra de acento superior.

    Si 'logo_path' apunta a una imagen válida, dibuja un logo pequeño en la esquina
    superior derecha, dentro del margen y por encima de la banda del título (sin
    solaparse). Si la imagen falta o falla su carga, se omite sin interrumpir (nunca 500).
    """
    styles = get_styles()
    top = cursor.page_height - 0.85 * inch

    c.setFillColor(COLOR_PRIMARY)
    c.rect(MARGIN, top + 8, cursor.page_width - 2 * MARGIN, 3, stroke=0, fill=1)
    c.setFillColor(colors.black)

    if logo_path:
        try:
            from reportlab.lib.utils import ImageReader
            _img = ImageReader(logo_path)
            _iw, _ih = _img.getSize()
            _max_w, _max_h = 0.95 * inch, 0.42 * inch
            _ratio = min(_max_w / _iw, _max_h / _ih)
            _lw, _lh = _iw * _ratio, _ih * _ratio
            _lx = cursor.page_width - MARGIN - _lw
            _ly = cursor.page_height - 0.22 * inch - _lh  # banda superior derecha, sobre el título
            c.drawImage(_img, _lx, _ly, width=_lw, height=_lh, mask="auto", preserveAspectRatio=True)
        except Exception:
            pass  # logo opcional: ante cualquier fallo se omite sin romper el documento

    p_title = Paragraph(titulo.upper(), styles["doc_title"])
    w, h = p_title.wrapOn(c, cursor.page_width - 2 * MARGIN, 60)
    p_title.drawOn(c, (cursor.page_width - w) / 2.0, top - h + 6)
    y = top - h + 2

    if referencia:
        p_sub = Paragraph(referencia, styles["doc_subtitle"])
        w2, h2 = p_sub.wrapOn(c, cursor.page_width - 2 * MARGIN, 40)
        p_sub.drawOn(c, (cursor.page_width - w2) / 2.0, y - h2)
        y -= h2 + 4

    c.setStrokeColor(COLOR_RULE)
    c.setLineWidth(0.6)
    c.line(MARGIN, y - 6, cursor.page_width - MARGIN, y - 6)

    cursor.y = y - 20
    return cursor.y


def draw_footer(c, cursor, doc_ref=None):
    """Pie de página uniforme: línea separadora, copyright centrado y numeración."""
    footer_y = 0.6 * inch
    c.setStrokeColor(COLOR_RULE)
    c.setLineWidth(0.5)
    c.line(MARGIN, footer_y + 14, cursor.page_width - MARGIN, footer_y + 14)

    c.setFont("Helvetica", 7.5)
    c.setFillColor(COLOR_MUTED)
    c.drawString(MARGIN, footer_y, FOOTER_TEXT)
    if doc_ref:
        c.drawCentredString(cursor.page_width / 2.0, footer_y, doc_ref)
    c.drawRightString(cursor.page_width - MARGIN, footer_y, f"Página {cursor.page_number}")
    c.setFillColor(colors.black)


def new_page(c, cursor, doc_ref=None):
    """Cierra la página actual (dibujando su pie) y abre una nueva."""
    draw_footer(c, cursor, doc_ref)
    c.showPage()
    cursor.page_number += 1
    cursor.y = cursor.page_height - MARGIN


def ensure_space(c, cursor, needed_height, doc_ref=None, min_y=None):
    """Salta de página si el contenido no cabe, manteniendo el pie de página uniforme."""
    min_y = MARGIN if min_y is None else min_y
    if cursor.y - needed_height < min_y:
        new_page(c, cursor, doc_ref)


def _at_page_top(cursor):
    """Indica si el cursor está al inicio del área útil de una página (recién abierta)."""
    return cursor.y >= cursor.page_height - MARGIN - 0.5


def _draw_flowable(c, cursor, flow, doc_ref=None, min_y=None):
    """Dibuja un flowable (Paragraph) dividiéndolo de forma natural entre páginas.

    Aprovecha el espacio restante de la página actual: si el párrafo no cabe
    entero, se parte por líneas (Paragraph.split) y la porción sobrante continúa
    en la parte superior de la página siguiente, sin dejar huecos en blanco.
    """
    min_y = MARGIN if min_y is None else min_y
    avail_w = cursor.page_width - 2 * MARGIN

    while True:
        avail_h = cursor.y - min_y
        w, h = flow.wrapOn(c, avail_w, max(avail_h, 0))
        if h <= avail_h:
            cursor.y -= h
            flow.drawOn(c, MARGIN, cursor.y)
            return

        # No cabe completo: intentar dividir en (cabe ahora) + (resto).
        parts = flow.split(avail_w, max(avail_h, 0))
        if len(parts) >= 2:
            first, rest = parts[0], parts[1]
            _, h1 = first.wrapOn(c, avail_w, avail_h)
            cursor.y -= h1
            first.drawOn(c, MARGIN, cursor.y)
            new_page(c, cursor, doc_ref)
            flow = rest
            continue

        # No se pudo dividir (p. ej. no cabe ni una línea).
        if _at_page_top(cursor):
            # Página en blanco y aún no cabe: se dibuja igualmente para no bloquear el flujo.
            cursor.y -= h
            flow.drawOn(c, MARGIN, cursor.y)
            return
        new_page(c, cursor, doc_ref)


def draw_paragraph(c, cursor, text, style, doc_ref=None, min_y=None):
    """Dibuja un párrafo aplicando spaceBefore/spaceAfter y con división natural entre páginas."""
    space_before = getattr(style, "spaceBefore", 0) or 0
    # Se omite el spaceBefore al inicio de una página para no dejar un hueco superior.
    if space_before and not _at_page_top(cursor):
        cursor.y -= space_before

    _draw_flowable(c, cursor, Paragraph(text, style), doc_ref, min_y)

    space_after = getattr(style, "spaceAfter", 0) or 0
    if space_after:
        cursor.y -= space_after


def draw_clause(c, cursor, titulo, texto, styles, doc_ref=None):
    """Dibuja el título y el cuerpo de una cláusula evitando encabezados huérfanos.

    Implementa manualmente el comportamiento 'keepWithNext' del título: garantiza
    que el título y, al menos, las primeras líneas del cuerpo quepan juntos; de lo
    contrario, salta de página ANTES del título. El cuerpo, en cambio, fluye y se
    divide libremente entre páginas (no se usa KeepTogether sobre la cláusula
    completa, para no generar huecos en blanco).
    """
    # Elimina saltos de línea (<br/>) y espacios sobrantes al final del cuerpo.
    texto = re.sub(r"(?:\s|<br\s*/?>)+$", "", texto)

    title_style = styles["clause_title"]
    body_style = styles["clause_body"]
    avail_w = cursor.page_width - 2 * MARGIN

    # Altura del título + espacio para las primeras líneas del cuerpo (anti-huérfano).
    _, h_title = Paragraph(titulo, title_style).wrapOn(c, avail_w, cursor.page_height)
    lineas_ancla = 2
    space_before = 0 if _at_page_top(cursor) else (getattr(title_style, "spaceBefore", 0) or 0)
    needed = (
        space_before
        + h_title
        + (getattr(title_style, "spaceAfter", 0) or 0)
        + (getattr(body_style, "spaceBefore", 0) or 0)
        + lineas_ancla * body_style.leading
    )
    ensure_space(c, cursor, needed, doc_ref)

    draw_paragraph(c, cursor, titulo, title_style, doc_ref)
    draw_paragraph(c, cursor, texto, body_style, doc_ref)


def draw_table_flowing(c, cursor, table, doc_ref=None, min_y=None):
    """Dibuja una tabla respetando el salto de página si no cabe en el espacio restante."""
    w, h = table.wrapOn(c, cursor.page_width - 2 * MARGIN, cursor.page_height)
    ensure_space(c, cursor, h, doc_ref, min_y)
    cursor.y -= h
    table.drawOn(c, MARGIN, cursor.y)
    return h


def variable_table(data_pairs, col_widths):
    """
    Construye una tabla de variables (etiqueta/valor) con estilo ejecutivo:
    columna de etiquetas resaltada, filas alternadas y bordes definidos.
    """
    styles = get_styles()
    rows = [
        [
            Paragraph(label, styles["cell_label"]),
            Paragraph(str(value) if value not in (None, "", "nan") else "—", styles["cell_value"]),
        ]
        for label, value in data_pairs
    ]
    table = Table(rows, colWidths=col_widths)
    style_cmds = [
        ("BOX", (0, 0), (-1, -1), 0.75, COLOR_PRIMARY),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, COLOR_GRID),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
        ("BACKGROUND", (0, 0), (0, -1), COLOR_PRIMARY_LIGHT),
    ]
    for i in range(len(rows)):
        bg = COLOR_ROW_ALT if i % 2 == 1 else COLOR_ROW_BASE
        style_cmds.append(("BACKGROUND", (1, i), (1, i), bg))
    table.setStyle(TableStyle(style_cmds))
    return table


def section_table(rows, col_widths):
    """Tabla de dos columnas con estilo ejecutivo para bloques informativos (p. ej. Orden de Servicio)."""
    table = Table(rows, colWidths=col_widths)
    style_cmds = [
        ("BOX", (0, 0), (-1, -1), 0.75, COLOR_PRIMARY),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, COLOR_GRID),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("BACKGROUND", (0, 0), (0, -1), COLOR_PRIMARY_LIGHT),
    ]
    for i in range(len(rows)):
        bg = COLOR_ROW_ALT if i % 2 == 1 else COLOR_ROW_BASE
        style_cmds.append(("BACKGROUND", (1, i), (1, i), bg))
    table.setStyle(TableStyle(style_cmds))
    return table


def section_title_bar(c, cursor, texto):
    """Dibuja una barra de título de sección (fondo azul marino, texto blanco)."""
    styles = get_styles()
    p = Paragraph(f"<b>{texto}</b>", styles["section_title"])
    w, h = p.wrapOn(c, cursor.page_width - 2 * MARGIN, 30)
    bar_height = h + 10
    c.setFillColor(COLOR_PRIMARY)
    c.rect(MARGIN, cursor.y - bar_height, cursor.page_width - 2 * MARGIN, bar_height, stroke=0, fill=1)
    p.drawOn(c, MARGIN + 8, cursor.y - bar_height + 5)
    cursor.y -= bar_height + 10
    return cursor.y


def draw_signatures(c, cursor, entries, doc_ref=None):
    """
    Dibuja un bloque de firmas alineadas uniformemente, sin cortes desordenados
    entre páginas.

    entries: lista de dicts {"x_center": float, "role": str, "lines": [str, ...]}
    """
    styles = get_styles()
    needed = 2.1 * inch
    ensure_space(c, cursor, needed, doc_ref)
    cursor.y -= 0.45 * inch
    line_y = cursor.y
    lowest_y = line_y

    for entry in entries:
        c.setStrokeColor(COLOR_TEXT)
        c.setLineWidth(0.8)
        half_w = 1.7 * inch
        c.line(entry["x_center"] - half_w, line_y, entry["x_center"] + half_w, line_y)

        cursor_line = line_y
        role_p = Paragraph(f"<b>{entry['role']}</b>", styles["signature_role"])
        rw, rh = role_p.wrapOn(c, 3.6 * inch, 40)
        cursor_line -= rh + 4
        role_p.drawOn(c, entry["x_center"] - rw / 2.0, cursor_line)

        for line_text in entry.get("lines", []):
            if not line_text:
                continue
            lp = Paragraph(line_text, styles["signature_line"])
            lw, lh = lp.wrapOn(c, 3.6 * inch, 40)
            cursor_line -= lh + 1
            lp.drawOn(c, entry["x_center"] - lw / 2.0, cursor_line)

        lowest_y = min(lowest_y, cursor_line)

    cursor.y = lowest_y - 10
    return cursor.y
