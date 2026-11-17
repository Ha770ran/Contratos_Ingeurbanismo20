# docx_generators/terminacion_docx.py
"""Generador del "Acta / Notificación de Terminación de Contrato" en Word (.docx).

Emite un documento corporativo (logo de Ingeurbanismo, título centrado, bloque de
información del contrato, tres cláusulas jurídicas —la primera condicional según el
motivo de terminación— y los espacios de firma) a partir de los datos del formulario
web. El archivo se guarda en 'actas_word/' como 'Terminacion_Contrato_<numero>.docx'.

Reutiliza los helpers de formato del módulo 'acta_reinicio_docx' (fechas, moneda,
normalización de número y rutas) para mantener una presentación uniforme.

Depende de 'python-docx' (paquete 'docx').
"""

import os

from docx_generators.acta_reinicio_docx import (
    ACTAS_DIR,
    LOGO_PATH,
    _fecha_larga,
    _frase_valor,
    _norm_num,
)

# Opciones EXACTAS del selector "Motivo de Terminación" (deben coincidir con el formulario).
MOTIVO_INCUMPLIMIENTO = "Terminar el contrato por incumplimiento del contratista"
MOTIVO_FINALIZACION = "Terminar el contrato por finalización del tiempo"
MOTIVO_OTRO = "Otro motivo"


def _clausula_primera(motivo, fecha_terminacion_larga, descripcion):
    """Devuelve el (título, texto) de la CLÁUSULA PRIMERA según el motivo elegido."""
    titulo = "CLÁUSULA PRIMERA – CAUSAL Y DECISIÓN DE TERMINACIÓN:"
    desc = str(descripcion or "").strip() or "____________________________________________"

    if motivo == MOTIVO_INCUMPLIMIENTO:
        texto = (
            f"El CONTRATANTE comunica y hace efectiva, a partir del día de hoy "
            f"{fecha_terminacion_larga}, la terminación unilateral del presente contrato al "
            f"CONTRATISTA debido al incumplimiento grave y reiterado de sus obligaciones "
            f"contractuales. Los hechos y motivos específicos que fundamentan esta decisión son "
            f"los siguientes: {desc}"
        )
    elif motivo == MOTIVO_FINALIZACION:
        texto = (
            f"Las partes dejan constancia de que, a la fecha {fecha_terminacion_larga}, el presente "
            f"contrato termina de manera normal y de común acuerdo por el vencimiento y cumplimiento "
            f"del plazo pactado, habiéndose ejecutado el objeto contractual a satisfacción del "
            f"CONTRATANTE, sin que medie incumplimiento imputable a ninguna de las partes."
        )
    else:  # MOTIVO_OTRO u cualquier otro valor
        texto = (
            f"El CONTRATANTE comunica y hace efectiva, a partir del día de hoy "
            f"{fecha_terminacion_larga}, la terminación del presente contrato celebrado con el "
            f"CONTRATISTA. Las razones y motivos que fundamentan esta decisión son los siguientes: "
            f"{desc}"
        )
    return titulo, texto


def generar_docx_terminacion(datos):
    """Genera el Acta/Notificación de Terminación en .docx y devuelve la ruta del archivo.

    Args:
        datos (dict): variables del formulario (partes, objeto, valor, plazo, fecha de
                      terminación, historiales, motivo y descripción).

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
    nombre_archivo = f"Terminacion_Contrato_{numero}.docx"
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
            pass

    marca = doc.add_paragraph()
    marca.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rm = marca.add_run("INGEURBANISMO S.A.S.")
    rm.bold = True
    rm.font.size = Pt(13)
    rm.font.color.rgb = AZUL

    # --- TÍTULO ---
    titulo = doc.add_paragraph()
    titulo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rt = titulo.add_run("ACTA / NOTIFICACIÓN DE TERMINACIÓN DE CONTRATO")
    rt.bold = True
    rt.font.size = Pt(15)
    rt.font.color.rgb = AZUL

    ref = doc.add_paragraph()
    ref.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rr = ref.add_run(f"Contrato No. {numero}")
    rr.bold = True
    rr.font.size = Pt(11)
    rr.font.color.rgb = GRIS

    doc.add_paragraph()

    # --- Variables ---
    employer_name = datos.get("employer_name", "____________________")
    employer_nit = datos.get("employer_nit", "____________")
    contractor_name = datos.get("contractor_name", "____________________")
    contractor_id = datos.get("contractor_id", "____________")
    ciudad = datos.get("project_city", "") or "____________________"
    fecha_term_larga = _fecha_larga(datos.get("fecha_terminacion", ""))
    motivo = datos.get("motivo_terminacion", "") or MOTIVO_OTRO

    # --- PÁRRAFO DE APERTURA ---
    apertura = doc.add_paragraph()
    apertura.add_run(
        f"En el municipio de {ciudad}, a la fecha de suscripción del presente documento "
        f"({fecha_term_larga}), se deja constancia de la terminación del contrato de la referencia, "
        f"celebrado entre "
    )
    apertura.add_run(employer_name).bold = True
    apertura.add_run(
        f", identificado con NIT/C.C. {employer_nit} (en adelante el CONTRATANTE), y "
    )
    apertura.add_run(contractor_name).bold = True
    apertura.add_run(
        f", identificado con NIT/C.C. {contractor_id} (en adelante el CONTRATISTA), con base en la "
        f"siguiente información y cláusulas:"
    )

    doc.add_paragraph()

    # --- BLOQUE DE INFORMACIÓN (tabla 2 columnas) ---
    filas_info = [
        ("Número del Contrato", numero),
        ("Contratante", f"{employer_name} — NIT/C.C. {employer_nit}"),
        ("Contratista", f"{contractor_name} — NIT/C.C. {contractor_id}"),
        ("Objeto del Contrato", datos.get("contract_object", "") or "____________________"),
        ("Valor del Contrato", _frase_valor(datos.get("value", ""))),
        ("Tiempo / Plazo Original", datos.get("contract_time", "") or "____________________"),
        ("Fecha de Terminación", fecha_term_larga),
        ("Motivo de Terminación", motivo),
        ("Historial de Suspensiones", datos.get("historial_suspensiones", "") or "No se reportan suspensiones."),
        ("Historial de Reinicios", datos.get("historial_reinicios", "") or "No se reportan reinicios."),
        ("Histórico de Otrosíes", datos.get("historico_otrosies", "") or "No se reportan otrosíes."),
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

    # --- CLÁUSULAS ---
    enc = doc.add_paragraph()
    rce = enc.add_run("CLÁUSULAS")
    rce.bold = True
    rce.font.size = Pt(12)
    rce.font.color.rgb = AZUL

    # CLÁUSULA PRIMERA (condicional)
    titulo_1, texto_1 = _clausula_primera(motivo, fecha_term_larga, datos.get("descripcion_motivo", ""))

    clausulas = [
        (titulo_1, texto_1),
        (
            "CLÁUSULA SEGUNDA – LIQUIDACIÓN, PAZ Y SALVO:",
            "Las partes acuerdan proceder a la liquidación del contrato conforme a lo efectivamente "
            "ejecutado hasta la fecha de terminación aquí indicada. El CONTRATISTA declara haber "
            "recibido o quedar pendiente de recibir, según el estado de cuenta correspondiente, los "
            "valores proporcionales a la obra o servicio realmente prestado, y las partes se "
            "comprometen a suscribir, cuando corresponda, el acta de liquidación definitiva en la que "
            "se consignará el paz y salvo recíproco por todo concepto derivado de la ejecución del "
            "contrato.",
        ),
        (
            "CLÁUSULA TERCERA – GARANTÍAS POSCONTRACTUALES Y ENTREGA:",
            "El CONTRATISTA se obliga a mantener vigentes las pólizas y garantías poscontractuales "
            "exigidas en el contrato (en especial las de estabilidad y calidad, cuando apliquen), por "
            "los términos y amparos allí previstos, y a hacer entrega formal de la documentación, "
            "informes, manuales, planos y bienes que correspondan al CONTRATANTE. Las obligaciones "
            "que por su naturaleza deban subsistir después de la terminación continuarán vigentes "
            "hasta su total cumplimiento.",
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
        "Para constancia de lo anterior, las partes firman el presente documento en dos (2) "
        "ejemplares del mismo tenor y valor legal, en la fecha y lugar indicados."
    )

    doc.add_paragraph()
    doc.add_paragraph()

    # --- FIRMAS (tabla 1x2) ---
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
    print(f"Acta de Terminación (Word) generada exitosamente en: {filepath}")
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
        "fecha_terminacion": "2026-11-16",
        "historial_suspensiones": "Suspensión 2026-09-01.",
        "historial_reinicios": "Reinicio 2026-10-01.",
        "historico_otrosies": "Otrosí No. 1 (2026-07-10).",
        "motivo_terminacion": MOTIVO_INCUMPLIMIENTO,
        "descripcion_motivo": "Retrasos reiterados superiores a 15 días y abandono parcial de la obra.",
    }
    generar_docx_terminacion(ejemplo)
