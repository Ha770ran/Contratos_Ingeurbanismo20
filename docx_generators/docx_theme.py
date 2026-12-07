# docx_generators/docx_theme.py
"""Tema visual corporativo para los documentos Word (.docx) generados por "replay".

Recibe una lista de EVENTOS semánticos (título, tablas, párrafos, cláusulas y
firmas) capturados de los generadores PDF existentes y los reproduce en un
documento Word con la misma identidad corporativa de INGEURBANISMO S.A.S.
(logo, azul marino #0B3D63, tabla etiqueta/valor sombreada, barras de sección,
cláusulas con negritas y bloques de firma), de modo que el texto legal NUNCA se
duplica: su única fuente sigue siendo el generador PDF.

Depende de 'python-docx' (paquete 'docx'). Si no está instalado, 'construir_docx'
lanza un ImportError que el llamador (Flask) informa sin generar un error 500.

Formato de los eventos (ver _captura.py):
    ("header",     titulo, referencia|None)
    ("section",    texto)
    ("table",      filas=[[celda, ...], ...])
    ("paragraph",  texto, style_name)
    ("clause",     titulo, texto)
    ("signatures", [{"role": str, "lines": [str, ...]}, ...])
"""

import os
import re

# Ruta del logo corporativo (el mismo que usan la web y las actas en Word).
LOGO_PATH = os.path.join(os.getcwd(), "static", "logo_ingeurbanismo.jpg")

# Paleta corporativa (equivalente a pdf_theme).
_AZUL_HEX = "0B3D63"
_LABEL_FILL = "E8F0F7"


def _parse_segmentos(texto):
    """Divide un texto con mini-markup (<b>..</b>) en segmentos (texto, negrita).

    Ignora cualquier otra etiqueta simple. No interpreta entidades: los textos del
    proyecto solo usan '<b>', '</b>' y '<br/>' (este último se maneja antes).
    """
    segmentos = []
    bold = False
    # Divide conservando los delimitadores <b> y </b>.
    for parte in re.split(r"(<b>|</b>)", texto):
        if parte == "<b>":
            bold = True
        elif parte == "</b>":
            bold = False
        elif parte:
            segmentos.append((parte, bold))
    return segmentos


def _lineas_markup(texto):
    """Convierte un cuerpo con '<br/>' en una lista de líneas (cada una lista de segmentos).

    '<br/><br/>' produce una línea vacía (separación). Limpia espacios sobrantes.
    """
    texto = re.sub(r"(?:\s|<br\s*/?>)+$", "", texto)  # quita saltos finales
    lineas = []
    for bruto in re.split(r"<br\s*/?>", texto):
        bruto = bruto.strip()
        if not bruto:
            lineas.append([])  # línea en blanco (separador visual)
            continue
        lineas.append(_parse_segmentos(bruto))
    return lineas


def construir_docx(eventos, destino, Pt, RGBColor, Inches, WD_ALIGN_PARAGRAPH,
                   WD_TABLE_ALIGNMENT, qn, OxmlElement, Document,
                   incluir_encabezado_corporativo=True):
    """Construye el .docx a partir de los eventos y lo guarda en 'destino'.

    Los símbolos de python-docx se pasan como argumentos para centralizar aquí
    el import perezoso (y que el llamador controle el ImportError).

    Si 'incluir_encabezado_corporativo' es False, se omite el bloque inicial (logo
    + "INGEURBANISMO S.A.S."), de modo que el documento arranca directo con el
    título, como el PDF (mayor fidelidad para los contratos que no llevan marca).
    """
    AZUL = RGBColor(0x0B, 0x3D, 0x63)
    GRIS = RGBColor(0x5A, 0x6B, 0x7A)
    BLANCO = RGBColor(0xFF, 0xFF, 0xFF)

    doc = Document()

    # Márgenes de 1" en todos los lados, iguales al MARGIN del PDF (pdf_theme).
    _sec = doc.sections[0]
    _sec.top_margin = _sec.bottom_margin = Inches(1)
    _sec.left_margin = _sec.right_margin = Inches(1)

    def _sombrear(cell, hex_color):
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), hex_color)
        tcPr.append(shd)

    def _runs_en_parrafo(parrafo, segmentos, size=10, color=None):
        for txt, bold in segmentos:
            run = parrafo.add_run(txt)
            run.bold = bold
            run.font.size = Pt(size)
            if color is not None:
                run.font.color.rgb = color

    def _cuerpo(texto, size=9.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
        """Agrega un cuerpo de texto con mini-markup y saltos de línea (9.5pt, justificado)."""
        for linea in _lineas_markup(texto):
            p = doc.add_paragraph()
            if align is not None:
                p.alignment = align
            p.paragraph_format.space_after = Pt(2)
            if linea:
                _runs_en_parrafo(p, linea, size=size)

    # --- ENCABEZADO CORPORATIVO (logo + marca), una sola vez (opcional) ---
    if incluir_encabezado_corporativo:
        if os.path.exists(LOGO_PATH):
            p_logo = doc.add_paragraph()
            p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
            try:
                p_logo.add_run().add_picture(LOGO_PATH, width=Inches(1.6))
            except Exception:
                pass
        marca = doc.add_paragraph()
        marca.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rm = marca.add_run("INGEURBANISMO S.A.S.")
        rm.bold = True
        rm.font.size = Pt(13)
        rm.font.color.rgb = AZUL

    for evento in eventos:
        tipo = evento[0]

        if tipo == "header":
            _titulo, referencia = evento[1], evento[2]
            t = doc.add_paragraph()
            t.alignment = WD_ALIGN_PARAGRAPH.CENTER
            rt = t.add_run(str(_titulo).upper())
            rt.bold = True
            rt.font.size = Pt(16)
            rt.font.color.rgb = AZUL
            if referencia:
                r = doc.add_paragraph()
                r.alignment = WD_ALIGN_PARAGRAPH.CENTER
                rr = r.add_run(referencia)
                rr.font.size = Pt(9.5)
                rr.font.color.rgb = GRIS
            doc.add_paragraph()

        elif tipo == "section":
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(4)
            rs = p.add_run(str(evento[1]))
            rs.bold = True
            rs.font.size = Pt(11)
            rs.font.color.rgb = BLANCO
            _sombrear_parrafo = p._p.get_or_add_pPr()
            shd = OxmlElement("w:shd")
            shd.set(qn("w:val"), "clear")
            shd.set(qn("w:color"), "auto")
            shd.set(qn("w:fill"), _AZUL_HEX)
            _sombrear_parrafo.append(shd)

        elif tipo == "table":
            filas = evento[1]
            if not filas:
                continue
            ncols = max(len(f) for f in filas)
            tabla = doc.add_table(rows=0, cols=ncols)
            tabla.alignment = WD_TABLE_ALIGNMENT.CENTER
            try:
                tabla.style = "Table Grid"
            except KeyError:
                pass
            es_etiqueta_valor = ncols == 2
            for fila in filas:
                celdas = tabla.add_row().cells
                for j in range(ncols):
                    texto_celda = fila[j] if j < len(fila) else ""
                    celda = celdas[j]
                    celda.text = ""
                    p0 = celda.paragraphs[0]
                    segs = _parse_segmentos(str(texto_celda))
                    # En tablas etiqueta/valor, la 1.ª columna va en negrita azul y sombreada.
                    if es_etiqueta_valor and j == 0:
                        _sombrear(celda, _LABEL_FILL)
                        for txt, _b in segs:
                            run = p0.add_run(txt)
                            run.bold = True
                            run.font.size = Pt(8.5)
                            run.font.color.rgb = AZUL
                    else:
                        _runs_en_parrafo(p0, segs, size=8.5)
            if es_etiqueta_valor:
                for row in tabla.rows:
                    row.cells[0].width = Inches(2.7)
                    row.cells[1].width = Inches(3.8)
            doc.add_paragraph()

        elif tipo == "paragraph":
            texto, style_name = evento[1], evento[2]
            if (style_name or "").lower().startswith("intro"):
                for linea in _lineas_markup(texto):
                    p = doc.add_paragraph()
                    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                    p.paragraph_format.space_after = Pt(4)
                    for txt, bold in linea:
                        run = p.add_run(txt)
                        run.bold = bold
                        run.italic = True
                        run.font.size = Pt(9.5)
                        run.font.color.rgb = GRIS
            else:
                _cuerpo(texto)

        elif tipo == "clause":
            titulo, texto = evento[1], evento[2]
            pt = doc.add_paragraph()
            pt.paragraph_format.space_before = Pt(6)
            pt.paragraph_format.space_after = Pt(4)
            rtc = pt.add_run(titulo)
            rtc.bold = True
            rtc.font.size = Pt(10.5)
            rtc.font.color.rgb = AZUL
            _cuerpo(texto)

        elif tipo == "signatures":
            entries = evento[1]
            doc.add_paragraph()
            doc.add_paragraph()
            n = max(1, len(entries))
            tabla = doc.add_table(rows=1, cols=n)
            tabla.alignment = WD_TABLE_ALIGNMENT.CENTER
            for i, entry in enumerate(entries):
                celda = tabla.rows[0].cells[i]
                celda.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
                celda.paragraphs[0].add_run("_______________________________")
                rol = doc_run = celda.add_paragraph()
                rol.alignment = WD_ALIGN_PARAGRAPH.CENTER
                rr = rol.add_run(entry.get("role", ""))
                rr.bold = True
                rr.font.size = Pt(9.5)
                rr.font.color.rgb = AZUL
                for linea in entry.get("lines", []):
                    if not linea:
                        continue
                    pl = celda.add_paragraph()
                    pl.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    rl = pl.add_run(str(linea))
                    rl.font.size = Pt(8.5)

    # --- PIE CORPORATIVO ---
    doc.add_paragraph()
    pie = doc.add_paragraph()
    pie.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rp = pie.add_run("© HEBITECH. Todos los derechos reservados.")
    rp.italic = True
    rp.font.size = Pt(7.5)
    rp.font.color.rgb = GRIS

    doc.save(destino)
    return destino
