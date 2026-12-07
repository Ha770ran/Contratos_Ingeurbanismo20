# docx_generators/documento_word.py
"""Motor de exportación a Word (.docx) por "replay" de los generadores PDF.

Idea central (fuente única de verdad): NO se duplica el texto legal. Se ejecuta el
generador PDF existente (p. ej. 'generar_pdf_obra') con un backend de captura que
intercepta sus llamadas de dibujo del tema (pdf_theme) y registra el CONTENIDO
semántico en orden (título, tablas, párrafos, cláusulas, firmas). Luego ese
contenido se reproduce en un .docx con la identidad corporativa (docx_theme).

Ventajas:
    - Los generadores PDF quedan 100% intactos (no se editan).
    - El clausulado tiene una sola fuente: si cambia en el PDF, cambia en el Word.
    - Degradación elegante: si falta 'python-docx', se lanza ImportError controlado.

Función pública:
    generar_docx_desde_pdf(generar_pdf_func, datos, nombre_archivo) -> ruta del .docx
"""

import os
import sys
import types

# Carpeta de salida de los documentos en Word generados por replay.
DOCUMENTOS_WORD_DIR = os.path.join(os.getcwd(), "documentos_word")

# Nombres de las funciones de dibujo del tema que puede usar un generador PDF.
_DRAW_NAMES = (
    "draw_document_header", "draw_table_flowing", "draw_paragraph", "draw_clause",
    "draw_signatures", "section_title_bar", "new_page", "draw_footer",
)


class _DummyCanvas:
    """Lienzo falso: absorbe cualquier llamada de dibujo sin escribir archivos."""

    def save(self):
        pass

    def showPage(self):
        pass

    def __getattr__(self, _name):
        return lambda *a, **k: None


_DUMMY_CANVAS_MODULE = types.SimpleNamespace(Canvas=lambda *a, **k: _DummyCanvas())


def _celda_a_texto(cell):
    """Convierte una celda de tabla ReportLab (Paragraph o str) a su texto con markup."""
    if hasattr(cell, "text"):
        return cell.text
    if isinstance(cell, (list, tuple)):
        return " ".join(_celda_a_texto(c) for c in cell)
    return "" if cell is None else str(cell)


def _capturar_eventos(generar_pdf_func, datos):
    """Ejecuta el generador PDF con backend de captura y devuelve la lista de eventos."""
    modulo = sys.modules[generar_pdf_func.__module__]
    eventos = []

    def rec_header(c, cursor, titulo, referencia=None, logo_path=None):
        # 'logo_path' se acepta e ignora: el .docx dibuja su propio encabezado corporativo
        # (docx_theme). Mantener la firma compatible con draw_document_header del PDF.
        eventos.append(("header", titulo, referencia))

    def rec_table(c, cursor, table, doc_ref=None, min_y=None):
        filas = []
        for fila in getattr(table, "_cellvalues", []) or []:
            filas.append([_celda_a_texto(celda) for celda in fila])
        eventos.append(("table", filas))
        return 0

    def rec_paragraph(c, cursor, text, style, doc_ref=None, min_y=None):
        eventos.append(("paragraph", text, getattr(style, "name", "")))

    def rec_clause(c, cursor, titulo, texto, styles, doc_ref=None):
        eventos.append(("clause", titulo, texto))

    def rec_signatures(c, cursor, entries, doc_ref=None):
        limpio = [
            {"role": e.get("role", ""), "lines": list(e.get("lines", []) or [])}
            for e in entries
        ]
        eventos.append(("signatures", limpio))

    def rec_section(c, cursor, texto):
        eventos.append(("section", texto))

    def _noop(*a, **k):
        return None

    recorders = {
        "draw_document_header": rec_header,
        "draw_table_flowing": rec_table,
        "draw_paragraph": rec_paragraph,
        "draw_clause": rec_clause,
        "draw_signatures": rec_signatures,
        "section_title_bar": rec_section,
        "new_page": _noop,
        "draw_footer": _noop,
    }

    originales = {}
    tiene_canvas = hasattr(modulo, "canvas")
    canvas_original = getattr(modulo, "canvas", None)
    try:
        for nombre in _DRAW_NAMES:
            if hasattr(modulo, nombre):
                originales[nombre] = getattr(modulo, nombre)
                setattr(modulo, nombre, recorders[nombre])
        if tiene_canvas:
            setattr(modulo, "canvas", _DUMMY_CANVAS_MODULE)
        generar_pdf_func(datos)
    finally:
        for nombre, func in originales.items():
            setattr(modulo, nombre, func)
        if tiene_canvas:
            setattr(modulo, "canvas", canvas_original)

    return eventos


def generar_docx_desde_pdf(generar_pdf_func, datos, nombre_archivo,
                           incluir_encabezado_corporativo=True):
    """Genera un .docx reproduciendo el contenido del generador PDF indicado.

    Args:
        generar_pdf_func: función 'generar_pdf_*' del paquete pdf_generators.
        datos (dict): mismos datos que recibiría el generador PDF.
        nombre_archivo (str): nombre del archivo .docx de salida (sin ruta).

    Returns:
        str: ruta absoluta del .docx generado.
    """
    # Import perezoso de python-docx (si falta, el ImportError lo maneja el llamador).
    from docx import Document
    from docx.shared import Pt, RGBColor, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    from docx_generators.docx_theme import construir_docx

    eventos = _capturar_eventos(generar_pdf_func, datos)

    os.makedirs(DOCUMENTOS_WORD_DIR, exist_ok=True)
    filepath = os.path.join(DOCUMENTOS_WORD_DIR, nombre_archivo)
    construir_docx(
        eventos, filepath, Pt, RGBColor, Inches, WD_ALIGN_PARAGRAPH,
        WD_TABLE_ALIGNMENT, qn, OxmlElement, Document,
        incluir_encabezado_corporativo=incluir_encabezado_corporativo,
    )
    return filepath
