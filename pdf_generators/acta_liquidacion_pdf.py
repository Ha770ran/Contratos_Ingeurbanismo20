# pdf_generators/acta_liquidacion_pdf.py
"""Generador del Acta de Liquidación Bilateral de Contrato en PDF (ReportLab).

Transcribe fielmente la minuta base 'Documentos/Acta_Liquidacion.docx' a ReportLab,
igual que hacen el resto de generadores del proyecto (obra_pdf, suspension_pdf,
acta_inicio_pdf, ...): las cláusulas y párrafos fijos de la minuta se conservan
intactos y SOLO se reemplazan los campos variables (los resaltados en amarillo en
el .docx) con los datos provenientes del formulario web.

Nota de arquitectura: como el resto de generadores, NO consume el .docx en tiempo de
ejecución; reproduce su contenido con el estilo corporativo compartido (pdf_theme).
El 'Valor inicial' y el 'Valor final' pasan por el motor de conversión a letras
(numero_letras) para aparecer en cifra y en texto.
"""

import os
import re
from datetime import datetime, date

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas

from pdf_generators.pdf_theme import (
    MESES_ES,
    PageCursor,
    usar_paleta_default,
    draw_document_header,
    draw_footer,
    draw_paragraph,
    draw_clause,
    draw_signatures,
    draw_table_flowing,
    fecha_larga_es,
    get_styles,
    section_title_bar,
    variable_table,
)
from pdf_generators.numero_letras import numero_a_letras, _apocope, _parse_monto


def _fecha_larga(valor, por_defecto="____________________"):
    """Convierte una fecha 'YYYY-MM-DD' (o texto libre) a formato largo en español.

    Si no puede interpretarse como fecha, devuelve el texto original tal cual; si
    está vacía, devuelve el marcador 'por_defecto' para diligenciar a mano.
    """
    if isinstance(valor, (datetime, date)):
        return fecha_larga_es(valor)
    s = str(valor or "").strip()
    if not s:
        return por_defecto
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        try:
            return fecha_larga_es(date(y, mo, d))
        except ValueError:
            return s
    return s


def _frase_valor(valor):
    """Construye la frase '$ 15.000.000 M/CTE (QUINCE MILLONES Pesos M/CTE)'.

    Si 'valor' no es un monto numérico puro, se devuelve el texto tal cual (sin cifra).
    """
    n = _parse_monto(valor)
    if n is None:
        s = str(valor or "").strip()
        return s or "____________________"
    cifra = f"{n:,}".replace(",", ".")
    letras = _apocope(numero_a_letras(n)).upper()
    return f"$ {cifra} M/CTE ({letras} Pesos M/CTE)"


def _si_no_detalle(valor):
    """Normaliza los campos de Otrosíes de la tabla: vacío -> 'No'; cualquier otro texto se respeta."""
    s = str(valor or "").strip()
    return s if s else "No"


def generar_pdf_acta_liquidacion(datos):
    """
    Genera el PDF del Acta de Liquidación Bilateral de Contrato.

    Args:
        datos (dict): Variables recolectadas desde el formulario web (datos del
                      contrato seleccionado + campos propios de la liquidación).
    """
    output_dir = os.path.join(os.getcwd(), "pdfs")
    os.makedirs(output_dir, exist_ok=True)

    numero_contrato = datos.get("contract_number", "SNC")
    # Nomenclatura consistente con las demás actas: 'Acta_Liquidacion_<numero>.pdf'
    nombre_archivo = f"Acta_Liquidacion_{numero_contrato}.pdf"
    filepath = os.path.join(output_dir, nombre_archivo)

    c = canvas.Canvas(filepath, pagesize=letter)
    page_width, page_height = letter
    cursor = PageCursor(page_width, page_height)
    usar_paleta_default()  # el Acta de Liquidación no lleva marca: siempre paleta por defecto
    styles = get_styles()
    doc_ref = f"Acta de Liquidación · Contrato No. {numero_contrato or 'S/N'}"

    # --- Variables de las partes (campos amarillos del párrafo de comparecencia) ---
    employer_name = datos.get("employer_name", "____________________")
    employer_nit = datos.get("employer_nit", "____________")
    legal_representative = datos.get("legal_representative", "____________________")
    legal_representative_id = datos.get("legal_representative_id", "____________")
    contractor_name = datos.get("contractor_name", "____________________")
    contractor_id = datos.get("contractor_id", "____________")
    legal_rep_contractor = datos.get("legal_representative_contractor", "____________________")
    legal_rep_contractor_id = datos.get("legal_representative_contractor_id", "____________")

    # --- Variables del contrato / liquidación ---
    contract_object = datos.get("contract_object", "[Objeto no especificado]")
    contract_date = _fecha_larga(datos.get("contract_date", ""))
    start_date = _fecha_larga(datos.get("start_date", ""))
    end_date = _fecha_larga(datos.get("end_date", ""))
    valor_inicial = _frase_valor(datos.get("value", ""))
    valor_final = _frase_valor(datos.get("valor_final", ""))
    otrosi_tiempo = _si_no_detalle(datos.get("otrosi_tiempo", ""))
    otrosi_valor = _si_no_detalle(datos.get("otrosi_valor", ""))
    otrosi_modificacion = _si_no_detalle(datos.get("otrosi_modificacion", ""))

    # Fecha del documento (acta): la indicada en el formulario o, en su defecto, la de hoy.
    fecha_doc = _fecha_larga(datos.get("fecha_liquidacion", "") or date.today().isoformat())

    # --- ENCABEZADO ---
    draw_document_header(c, cursor, "Acta de Liquidación de Contrato", doc_ref)

    # Título literal de la minuta (con número y fecha de creación del contrato).
    titulo_minuta = (
        f"<b>ACTA DE LIQUIDACIÓN DEL CONTRATO NÚMERO {numero_contrato or '(__)'} DE "
        f"{contract_date}</b>"
    )
    draw_paragraph(c, cursor, titulo_minuta, styles["clause_body"], doc_ref)
    cursor.y -= 2

    # --- PÁRRAFO DE COMPARECENCIA (campos amarillos reemplazados) ---
    parrafo_apertura = (
        f"A los {fecha_doc}, de una parte, <b>{employer_name}</b> con NIT: {employer_nit}, "
        f"representada legalmente por {legal_representative} identificado con C.C. "
        f"{legal_representative_id}, actuando como CONTRATANTE; de otra parte, la empresa "
        f"<b>{contractor_name}</b> identificada con NIT: {contractor_id}, representada legalmente "
        f"por el señor {legal_rep_contractor}, identificado con cédula de ciudadanía "
        f"{legal_rep_contractor_id}, actuando como CONTRATISTA. Las partes, de mutuo acuerdo, "
        f"proceden libre y voluntariamente a liquidar."
    )
    draw_paragraph(c, cursor, parrafo_apertura, styles["clause_body"], doc_ref)
    cursor.y -= 6

    # --- SECCIÓN: INFORMACIÓN GENERAL DEL CONTRATO (tabla de la minuta) ---
    section_title_bar(c, cursor, f"INFORMACIÓN GENERAL DEL CONTRATO No. {numero_contrato or '____'}")
    data_for_table = [
        ("Objeto del Contrato:", contract_object),
        ("Fecha Inicio Contrato:", start_date),
        ("Fecha terminación real contrato:", end_date),
        ("Valor inicial del Contrato:", valor_inicial),
        ("Valor final del Contrato:", valor_final),
        ("Se presentaron Otrosíes de adición tiempo:", otrosi_tiempo),
        ("Se presentaron Otrosíes de adición valor:", otrosi_valor),
        ("Se presentaron Otrosíes de Modificación:", otrosi_modificacion),
    ]
    tabla = variable_table(data_for_table, col_widths=[3.1 * inch, 3.9 * inch])
    draw_table_flowing(c, cursor, tabla, doc_ref)
    cursor.y -= 10

    # --- CLÁUSULAS DE LA LIQUIDACIÓN (texto fijo de la minuta, preservado íntegro) ---
    intro_clausulas = (
        "Las partes antes mencionadas proceden a liquidar el contrato de mutuo acuerdo; por ello "
        "pactan las siguientes cláusulas en la presente liquidación:"
    )
    draw_paragraph(c, cursor, intro_clausulas, styles["clause_body"], doc_ref)
    cursor.y -= 4

    clausulas = [
        (
            "PRIMERO:",
            "El CONTRATISTA manifiesta libre y voluntariamente que se encuentra al día y no presenta "
            "problemas con los siguientes documentos:<br/><br/>"
            "1. Relación del personal que laboró en el contrato, con planillas de afiliación y pago "
            "por todo concepto al Sistema Integral de Seguridad Social en salud, pensiones y riesgos "
            "profesionales, el pago de los aportes parafiscales y los salarios.<br/>"
            "2. Actualización de pólizas del contrato.<br/>"
            "3. Documentos contractuales debidamente diligenciados y firmados.<br/><br/>"
            "<b>Parágrafo Primero:</b> En caso de faltar algún documento, o que se encuentre "
            "incorrecto o incompleto, la responsabilidad es únicamente del CONTRATISTA y deberá "
            "responder por los daños y perjuicios generados.",
        ),
        (
            "SEGUNDO:",
            f"EL CONTRATISTA manifiesta que EL CONTRATANTE se encuentra a paz y salvo por todo "
            f"concepto respecto a las obligaciones derivadas de la ejecución y terminación del "
            f"contrato No. {numero_contrato or '(____)'} de fecha {contract_date}.",
        ),
        (
            "TERCERA:",
            "EL CONTRATISTA declara que no existen motivos de reclamación alguna contra EL "
            "CONTRATANTE y que, en consecuencia, renuncia a reclamar al CONTRATANTE por cualquier "
            "sobrecosto, perjuicio, compensación económica, indemnización, etc.",
        ),
        (
            "CUARTA:",
            "EL CONTRATISTA, en todo caso, se obliga a mantener indemne e indemnizar al CONTRATANTE "
            "en todos los casos antes señalados, en los términos y condiciones pactados en el "
            "contrato.",
        ),
    ]
    for titulo, texto in clausulas:
        draw_clause(c, cursor, titulo, texto, styles, doc_ref)

    # --- PÁRRAFO DE CIERRE Y FIRMAS ---
    draw_paragraph(c, cursor, "Las partes presentan sus respectivas firmas.", styles["clause_body"], doc_ref)

    # El orden de firmas respeta la minuta: CONTRATISTA (izquierda) · CONTRATANTE (derecha).
    draw_signatures(
        c,
        cursor,
        [
            {
                "x_center": 2.15 * inch,
                "role": "POR EL CONTRATISTA",
                "lines": [
                    legal_rep_contractor,
                    f"C.C. No. {legal_rep_contractor_id}",
                    f"En representación de: {contractor_name}",
                ],
            },
            {
                "x_center": page_width - 2.15 * inch,
                "role": "POR EL CONTRATANTE",
                "lines": [
                    legal_representative,
                    f"C.C. No. {legal_representative_id}",
                    f"En representación de: {employer_name}",
                ],
            },
        ],
        doc_ref,
    )

    draw_footer(c, cursor, doc_ref)
    c.save()
    print(f"PDF del Acta de Liquidación generado exitosamente en: {filepath}")


# Ejemplo de uso (prueba manual del generador)
if __name__ == "__main__":
    datos_ejemplo = {
        "contract_number": "43",
        "contract_date": "2025-05-20",
        "employer_name": "INGEURBANISMO S.A.S.",
        "employer_nit": "900.474.198",
        "legal_representative": "Juan Pérez Gómez",
        "legal_representative_id": "71.234.567",
        "contractor_name": "Construcciones ABC Ltda.",
        "contractor_id": "901.709.804-8",
        "legal_representative_contractor": "María López Ruiz",
        "legal_representative_contractor_id": "43.210.987",
        "contract_object": "Construcción de redes eléctricas del proyecto Hato Verde.",
        "start_date": "2025-06-01",
        "end_date": "2025-12-01",
        "value": "250000000",
        "valor_final": "248000000",
        "otrosi_tiempo": "Sí, 30 días calendario.",
        "otrosi_valor": "No",
        "otrosi_modificacion": "No",
        "fecha_liquidacion": "2025-12-10",
    }
    generar_pdf_acta_liquidacion(datos_ejemplo)
