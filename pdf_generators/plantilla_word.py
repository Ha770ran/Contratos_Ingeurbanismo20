# pdf_generators/plantilla_word.py
"""Núcleo genérico del flujo "Pre-llenado Automático desde Plantilla Word".

Contiene la lógica reutilizable (independiente del tipo de contrato) para:
    - generar un .docx modelo con encabezado corporativo + tabla de 2 columnas.
    - extraer los datos diligenciados de ese .docx y devolverlos como dict.

Cada tipo de contrato (Obra Civil, Suministro e Instalación, ...) define su propia
lista de campos y subtítulo, y delega aquí la construcción y la extracción. Así los
distintos formularios comparten exactamente el mismo comportamiento sin duplicar código.

Depende de 'python-docx' (paquete 'docx'). Si no está instalado, 'generar_plantilla'
y 'extraer_datos' lanzan un ImportError controlado por el llamador (Flask lo informa
sin 500).
"""

import re
import unicodedata


def normalizar_etiqueta(texto):
    """Normaliza una etiqueta para emparejarla de forma robusta.

    Minúsculas, sin acentos, sin contenido entre paréntesis (las ayudas tipo
    '(AAAA-MM-DD)'), sin signos de puntuación y con espacios colapsados. Así la
    coincidencia funciona aunque el procesador de texto altere tildes o espacios.
    """
    s = str(texto or "")
    s = re.sub(r"\(.*?\)", " ", s)  # quita "(AAAA-MM-DD)", "(solo números)", etc.
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))  # elimina tildes
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)  # deja solo alfanumérico y espacios
    return s.strip()


def construir_label_map(campos):
    """Devuelve {etiqueta_normalizada: nombre_campo} a partir de la lista de campos."""
    return {normalizar_etiqueta(label): name for name, label, _ in campos}


def normalizar_fecha(valor):
    """Intenta llevar una fecha escrita por el usuario a 'AAAA-MM-DD'.

    Acepta los formatos habituales (AAAA-MM-DD, DD/MM/AAAA, DD-MM-AAAA). Si no se
    reconoce, devuelve el texto original limpio para no perder lo diligenciado.
    """
    s = str(valor or "").strip()
    if not s:
        return ""
    m = re.match(r"^(\d{4})[-/](\d{1,2})[-/](\d{1,2})$", s)  # AAAA-MM-DD
    if m:
        y, mo, d = m.group(1), int(m.group(2)), int(m.group(3))
        return f"{y}-{mo:02d}-{d:02d}"
    m = re.match(r"^(\d{1,2})[-/](\d{1,2})[-/](\d{4})$", s)  # DD/MM/AAAA
    if m:
        d, mo, y = int(m.group(1)), int(m.group(2)), m.group(3)
        return f"{y}-{mo:02d}-{d:02d}"
    return s


def normalizar_numero(valor):
    """Deja solo los dígitos de un monto (para los <input type='number'>)."""
    return re.sub(r"[^0-9]", "", str(valor or ""))


def normalizar_pago(valor):
    """Normaliza el período de pago a uno de los valores del <select>.

    Valores posibles según el formulario: Mensual / Quincenal / Acta / Contraentrega
    (esta última solo existe en Prestación de Servicios; los demás formularios la ignoran).
    """
    s = normalizar_etiqueta(valor)
    if not s:
        return ""
    if "quincenal" in s:
        return "Quincenal"
    if "contraentrega" in s:
        return "Contraentrega"
    if "acta" in s:
        return "Acta"
    if "mensual" in s:
        return "Mensual"
    return ""  # texto no reconocido: se deja sin preseleccionar


def _sombrear_celda(cell, hex_color, qn, OxmlElement):
    """Aplica color de fondo a una celda de tabla (sombreado XML)."""
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def generar_plantilla(destino, subtitulo, campos):
    """Construye el .docx modelo con encabezado corporativo + tabla de campos.

    Args:
        destino:   ruta (str) u objeto binario (io.BytesIO) donde guardar el documento.
        subtitulo: texto bajo "INGEURBANISMO" (p. ej. "Solicitud de Contrato de Obra Civil").
        campos:    lista de tuplas (name, label, placeholder).
    """
    from docx import Document
    from docx.shared import Pt, RGBColor, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    AZUL = RGBColor(0x0B, 0x2E, 0x59)      # azul corporativo (encabezado)
    GRIS = RGBColor(0x6C, 0x75, 0x7D)      # gris para instrucciones/placeholder

    doc = Document()

    # --- ENCABEZADO CORPORATIVO ---
    h = doc.add_paragraph()
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = h.add_run("INGEURBANISMO")
    run.bold = True
    run.font.size = Pt(20)
    run.font.color.rgb = AZUL

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r2 = sub.add_run(subtitulo)
    r2.bold = True
    r2.font.size = Pt(13)
    r2.font.color.rgb = GRIS

    # --- INSTRUCCIONES ---
    doc.add_paragraph()
    intro = doc.add_paragraph()
    ri = intro.add_run("Instrucciones de diligenciamiento")
    ri.bold = True
    ri.font.size = Pt(11)

    for texto in [
        "Diligencie ÚNICAMENTE la columna derecha (\"Información a Diligenciar\").",
        "No modifique, elimine ni cambie el orden de la columna izquierda ni la estructura de la tabla.",
        "Las fechas deben escribirse en formato AAAA-MM-DD (por ejemplo, 2026-11-16).",
        "Los valores monetarios deben escribirse solo con números, sin puntos ni símbolos (por ejemplo, 250000000).",
        "En \"Período de Pago\" escriba una de estas opciones: Mensual, Quincenal o Acta.",
        "Guarde el archivo y cárguelo en la plataforma con el botón \"Cargar Datos desde Word\".",
    ]:
        p = doc.add_paragraph(texto, style="List Bullet")
        for run in p.runs:
            run.font.size = Pt(10)

    doc.add_paragraph()

    # --- TABLA DE CAMPOS (2 columnas) ---
    tabla = doc.add_table(rows=1, cols=2)
    tabla.alignment = WD_TABLE_ALIGNMENT.CENTER
    try:
        tabla.style = "Table Grid"
    except KeyError:
        pass  # algún entorno sin ese estilo: queda sin bordes, pero funcional

    # Encabezado de la tabla
    hdr = tabla.rows[0].cells
    hdr[0].text = "Campo / Dato Requerido"
    hdr[1].text = "Información a Diligenciar"
    for cell in hdr:
        _sombrear_celda(cell, "0B2E59", qn, OxmlElement)
        for p in cell.paragraphs:
            for run in p.runs:
                run.bold = True
                run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                run.font.size = Pt(10)

    # Una fila por campo
    for name, label, placeholder in campos:
        fila = tabla.add_row().cells
        # Columna izquierda: etiqueta (en negrita, NO editar)
        fila[0].text = ""
        pl = fila[0].paragraphs[0]
        rl = pl.add_run(label)
        rl.bold = True
        rl.font.size = Pt(10)
        # Columna derecha: vacía, con una guía en gris si existe
        fila[1].text = ""
        if placeholder:
            pr = fila[1].paragraphs[0]
            rr = pr.add_run(placeholder)
            rr.italic = True
            rr.font.size = Pt(9)
            rr.font.color.rgb = GRIS

    # Anchos de columna aproximados
    for row in tabla.rows:
        row.cells[0].width = Inches(3.2)
        row.cells[1].width = Inches(3.3)

    doc.add_paragraph()
    pie = doc.add_paragraph()
    pie.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rp = pie.add_run("Documento generado automáticamente por la plataforma de contratación de INGEURBANISMO.")
    rp.italic = True
    rp.font.size = Pt(8)
    rp.font.color.rgb = GRIS

    doc.save(destino)
    return destino


def extraer_datos(origen, campos, date_fields=None, numeric_fields=None, payment_field="payment_frequency",
                  multiline_fields=None, max_lineas=20):
    """Lee un .docx diligenciado y devuelve {nombre_input: valor} para pre-llenar el formulario.

    Recorre todas las tablas emparejando la 1ª celda (etiqueta) con el nombre de campo
    y toma la 2ª celda como valor. Limpia espacios y normaliza fechas, montos y período
    de pago. NO persiste nada.

    Args:
        origen:         ruta (str) o archivo binario (stream del archivo subido).
        campos:         lista de tuplas (name, label, placeholder) del tipo de contrato.
        date_fields:    conjunto de nombres a normalizar como fecha (AAAA-MM-DD).
        numeric_fields: conjunto de nombres a normalizar como número plano.
        payment_field:  nombre del campo de período de pago (se mapea a Mensual/Quincenal/Acta).

    Returns:
        dict con los campos reconocidos (solo los que traían valor).
    """
    from docx import Document

    date_fields = date_fields or set()
    numeric_fields = numeric_fields or set()
    multiline_fields = multiline_fields or set()
    label_a_name = construir_label_map(campos)

    doc = Document(origen)
    datos = {}

    for tabla in doc.tables:
        for fila in tabla.rows:
            if len(fila.cells) < 2:
                continue
            etiqueta = normalizar_etiqueta(fila.cells[0].text)
            if not etiqueta or etiqueta not in label_a_name:
                continue  # encabezado "campo/dato requerido" u otra fila ajena
            name = label_a_name[etiqueta]
            crudo = fila.cells[1].text or ""
            if name in multiline_fields:
                # Campo multilínea: preserva los saltos de línea. Normaliza espacios
                # dentro de cada renglón, descarta renglones vacíos y recorta al tope.
                lineas = [re.sub(r"[ \t]+", " ", ln).strip() for ln in crudo.splitlines()]
                lineas = [ln for ln in lineas if ln]
                valor = "\n".join(lineas[:max_lineas])
            else:
                valor = re.sub(r"\s+", " ", crudo).strip()  # colapsa espacios/saltos
                if name in date_fields:
                    valor = normalizar_fecha(valor)
                elif name in numeric_fields:
                    valor = normalizar_numero(valor)
                elif name == payment_field:
                    valor = normalizar_pago(valor)
            if valor != "":
                datos[name] = valor

    return datos
