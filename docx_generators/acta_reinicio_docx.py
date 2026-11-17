# docx_generators/acta_reinicio_docx.py
"""Generador del "Acta de Reinicio de Contrato" en formato Word (.docx) editable.

Emite un documento corporativo (logo de Ingeurbanismo, título centrado, bloque de
información del contrato, las tres cláusulas jurídicas exigidas y los espacios de firma)
a partir de los datos recolectados en el formulario web. El archivo se guarda en la
carpeta 'actas_word/' con el nombre 'Acta_Reinicio_<numero>.docx'.

Depende de 'python-docx' (paquete 'docx'). Si no está instalado, la función lanza un
ImportError que el llamador (Flask) informa sin generar un error 500.
"""

import os
import re
from datetime import datetime, date

from pdf_generators.numero_letras import formatear_moneda

# Carpeta de salida de las actas en Word.
ACTAS_DIR = os.path.join(os.getcwd(), "actas_word")
# Ruta del logo corporativo (reutiliza el mismo que usa la interfaz web).
LOGO_PATH = os.path.join(os.getcwd(), "static", "logo_ingeurbanismo.jpg")

MESES_ES = {
    1: "enero", 2: "febrero", 3: "marzo", 4: "abril", 5: "mayo", 6: "junio",
    7: "julio", 8: "agosto", 9: "septiembre", 10: "octubre", 11: "noviembre", 12: "diciembre",
}


def _fecha_larga(valor):
    """Convierte 'AAAA-MM-DD' (o texto) a '1 de diciembre de 2026'. Si no es fecha, lo deja igual."""
    if isinstance(valor, (datetime, date)):
        d = valor
        return f"{d.day} de {MESES_ES.get(d.month, '')} de {d.year}"
    s = str(valor or "").strip()
    if not s:
        return "____________________"
    m = re.match(r"(\d{4})-(\d{1,2})-(\d{1,2})", s)
    if m:
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        try:
            date(y, mo, d)
            return f"{d} de {MESES_ES.get(mo, '')} de {y}"
        except ValueError:
            return s
    return s


def _frase_valor(valor):
    """Devuelve el valor formateado en moneda + letras; si viene vacío, una línea para diligenciar."""
    s = formatear_moneda(valor)
    return s or "____________________"


def _norm_num(valor):
    """Normaliza el número de contrato para el nombre del archivo (8.0 -> '8')."""
    num = valor
    if isinstance(num, float) and num.is_integer():
        num = int(num)
    num = str(num).strip()
    if not num or num.lower() == "nan":
        return "SNC"
    return num


def generar_docx_acta_reinicio(datos):
    """Genera el Acta de Reinicio en .docx y devuelve la ruta del archivo creado.

    Args:
        datos (dict): variables del formulario (partes, objeto, valor, plazo, fechas,
                      históricos de suspensiones y otrosíes).

    Returns:
        str: ruta absoluta del archivo .docx generado.
    """
    from docx import Document
    from docx.shared import Pt, RGBColor, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    os.makedirs(ACTAS_DIR, exist_ok=True)

    numero = _norm_num(datos.get("contract_number", "SNC"))
    nombre_archivo = f"Acta_Reinicio_{numero}.docx"
    filepath = os.path.join(ACTAS_DIR, nombre_archivo)

    AZUL = RGBColor(0x0B, 0x2E, 0x59)
    GRIS = RGBColor(0x6C, 0x75, 0x7D)

    doc = Document()

    # --- ENCABEZADO: LOGO + MARCA ---
    if os.path.exists(LOGO_PATH):
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        try:
            p_logo.add_run().add_picture(LOGO_PATH, width=Inches(1.6))
        except Exception:
            pass  # si el logo no se puede incrustar, continúa sin él

    marca = doc.add_paragraph()
    marca.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rm = marca.add_run("INGEURBANISMO S.A.S.")
    rm.bold = True
    rm.font.size = Pt(13)
    rm.font.color.rgb = AZUL

    # --- TÍTULO ---
    titulo = doc.add_paragraph()
    titulo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rt = titulo.add_run("ACTA DE REINICIO DE CONTRATO")
    rt.bold = True
    rt.font.size = Pt(16)
    rt.font.color.rgb = AZUL

    ref = doc.add_paragraph()
    ref.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rr = ref.add_run(f"Contrato No. {numero}")
    rr.bold = True
    rr.font.size = Pt(11)
    rr.font.color.rgb = GRIS

    doc.add_paragraph()

    # --- PÁRRAFO DE APERTURA ---
    employer_name = datos.get("employer_name", "____________________")
    employer_nit = datos.get("employer_nit", "____________")
    contractor_name = datos.get("contractor_name", "____________________")
    contractor_id = datos.get("contractor_id", "____________")
    ciudad = datos.get("project_city", "") or "____________________"
    fecha_reinicio_larga = _fecha_larga(datos.get("fecha_reinicio", ""))

    apertura = doc.add_paragraph()
    apertura.add_run(
        f"En el municipio de {ciudad}, a la fecha de suscripción del presente documento "
        f"({fecha_reinicio_larga}), se reúnen por una parte "
    )
    apertura.add_run(employer_name).bold = True
    apertura.add_run(
        f", identificado con NIT/C.C. {employer_nit} (en adelante el CONTRATANTE); y por la "
        f"otra parte "
    )
    apertura.add_run(contractor_name).bold = True
    apertura.add_run(
        f", identificado con NIT/C.C. {contractor_id} (en adelante el CONTRATISTA), quienes de "
        f"común acuerdo suscriben la presente ACTA DE REINICIO del contrato de la referencia, "
        f"previamente suspendido, con base en la siguiente información y cláusulas:"
    )

    doc.add_paragraph()

    # --- BLOQUE DE INFORMACIÓN DEL CONTRATO (tabla 2 columnas) ---
    filas_info = [
        ("Número del Contrato", numero),
        ("Contratante", f"{employer_name} — NIT/C.C. {employer_nit}"),
        ("Contratista", f"{contractor_name} — NIT/C.C. {contractor_id}"),
        ("Objeto del Contrato", datos.get("contract_object", "") or "____________________"),
        ("Valor del Contrato", _frase_valor(datos.get("value", ""))),
        ("Tiempo / Plazo Original", datos.get("contract_time", "") or "____________________"),
        ("Fecha de Última Suspensión", _fecha_larga(datos.get("fecha_ultima_suspension", ""))),
        ("Fecha de Reinicio", fecha_reinicio_larga),
        ("Nueva Fecha de Finalización", _fecha_larga(datos.get("nueva_fecha_fin", ""))),
        ("Histórico de Suspensiones", datos.get("historico_suspensiones", "") or "No se reportan suspensiones previas."),
        ("Histórico de Otrosíes", datos.get("historico_otrosies", "") or "No se reportan otrosíes previos."),
    ]
    tabla = doc.add_table(rows=0, cols=2)
    tabla.alignment = WD_TABLE_ALIGNMENT.CENTER
    try:
        tabla.style = "Table Grid"
    except KeyError:
        pass
    for etiqueta, valor in filas_info:
        celdas = tabla.add_row().cells
        celdas[0].text = ""
        rce = celdas[0].paragraphs[0].add_run(etiqueta)
        rce.bold = True
        rce.font.size = Pt(10)
        # sombreado suave de la etiqueta
        tcPr = celdas[0]._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), "E8F0F7")
        tcPr.append(shd)
        celdas[1].text = ""
        rcv = celdas[1].paragraphs[0].add_run(str(valor))
        rcv.font.size = Pt(10)
    for row in tabla.rows:
        row.cells[0].width = Inches(2.4)
        row.cells[1].width = Inches(4.1)

    doc.add_paragraph()

    # --- CLÁUSULAS JURÍDICAS (texto exacto exigido) ---
    enc = doc.add_paragraph()
    rce = enc.add_run("CLÁUSULAS")
    rce.bold = True
    rce.font.size = Pt(12)
    rce.font.color.rgb = AZUL

    clausulas = [
        (
            "CLÁUSULA PRIMERA – INEXISTENCIA DE RECLAMACIONES:",
            "El CONTRATISTA manifiesta de manera libre, expresa y voluntaria que, a la fecha de "
            "suscripción de la presente Acta de Reinicio, se encuentra a paz y salvo por todo "
            "concepto derivado de la suspensión y no tiene reclamación judicial o extrajudicial, "
            "demanda, queja, controversia, sobrecosto o novedad alguna que formular en contra del "
            "CONTRATANTE con ocasión de la suspensión del contrato.",
        ),
        (
            "CLÁUSULA SEGUNDA – REINICIO DE ACTIVIDADES Y DISPONIBILIDAD DE RECURSOS:",
            "Las partes acuerdan que la ejecución de las obras y/o actividades objeto del contrato "
            "se reiniciará formalmente a partir del día hábil/calendario siguiente a la firma de la "
            "presente acta. Para tal efecto, el CONTRATISTA se obliga y compromete a disponer y "
            "mantener al día la totalidad del personal técnico y operativo, herramientas, maquinaria, "
            "equipos, permisos, documentos, información y demás bienes e insumos necesarios para "
            "garantizar la continuidad ininterrumpida de la obra.",
        ),
        (
            "CLÁUSULA TERCERA – ACTUALIZACIÓN DE GARANTÍAS Y PÓLIZAS:",
            "El CONTRATISTA asume la obligación perentoria de tramitar y presentar ante el "
            "CONTRATANTE, dentro de los tres (3) días hábiles siguientes a la firma de esta acta, los "
            "certificados de modificación y actualización de vigencia de todas las pólizas y garantías "
            "constituidas en el marco del contrato, ajustándolas a la nueva fecha de finalización aquí "
            "establecida.",
        ),
    ]
    for titulo_c, texto_c in clausulas:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(6)
        p.add_run(titulo_c + " ").bold = True
        p.add_run(texto_c)

    # --- PÁRRAFO DE CIERRE ---
    doc.add_paragraph()
    cierre = doc.add_paragraph()
    cierre.add_run(
        "Para constancia de lo anterior, y en señal de conformidad y buena fe, las partes firman la "
        "presente Acta de Reinicio en dos (2) ejemplares del mismo tenor y valor legal, en la fecha y "
        "lugar indicados."
    )

    doc.add_paragraph()
    doc.add_paragraph()

    # --- FIRMAS (tabla 1x2 sin bordes) ---
    legal_rep = datos.get("legal_representative", "") or "____________________"
    legal_rep_id = datos.get("legal_representative_id", "") or "____________"
    legal_rep_contr = datos.get("legal_representative_contractor", "") or "____________________"
    legal_rep_contr_id = datos.get("legal_representative_contractor_id", "") or "____________"

    firmas = doc.add_table(rows=1, cols=2)
    firmas.alignment = WD_TABLE_ALIGNMENT.CENTER
    cel = firmas.rows[0].cells

    def _bloque_firma(celda, role, nombre, cc, representa):
        celda.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        celda.paragraphs[0].add_run("_______________________________")
        for linea, negrita in [(role, True), (nombre, False), (f"C.C. No. {cc}", False), (f"En representación de: {representa}", False)]:
            pp = celda.add_paragraph()
            pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = pp.add_run(linea)
            run.bold = negrita
            run.font.size = Pt(10)

    _bloque_firma(cel[0], "EL CONTRATANTE", legal_rep, legal_rep_id, employer_name)
    _bloque_firma(cel[1], "EL CONTRATISTA", legal_rep_contr, legal_rep_contr_id, contractor_name)

    doc.save(filepath)
    print(f"Acta de Reinicio (Word) generada exitosamente en: {filepath}")
    return filepath


# Prueba manual del generador
if __name__ == "__main__":
    ejemplo = {
        "contract_number": "99",
        "employer_name": "TRES ESPIGAS SAS", "employer_nit": "900.474.198-1",
        "contractor_name": "INGEURBANISMO S.A.S.", "contractor_id": "901.709.804-8",
        "legal_representative": "Juan Pérez", "legal_representative_id": "71.234.567",
        "legal_representative_contractor": "María López", "legal_representative_contractor_id": "43.210.987",
        "contract_object": "Construcción de vivienda unifamiliar.",
        "project_city": "Rionegro, Antioquia",
        "value": "250000000", "contract_time": "Ocho (8) meses",
        "fecha_ultima_suspension": "2026-09-01", "fecha_reinicio": "2026-11-16",
        "nueva_fecha_fin": "2027-03-16",
        "historico_suspensiones": "Suspensión del 2026-09-01 por ola invernal.",
        "historico_otrosies": "Otrosí No. 1 (2026-07-10): adición de valor.",
    }
    generar_docx_acta_reinicio(ejemplo)
