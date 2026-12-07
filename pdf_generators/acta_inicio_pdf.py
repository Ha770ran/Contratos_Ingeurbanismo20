# pdf_generators/acta_inicio_pdf.py
"""Generador del Acta de Inicio en PDF (ReportLab).

Reproduce el contenido de la plantilla Word 'Documentos/Acta inicio de obra.docx'
reemplazando dinámicamente las variables, manteniendo el mismo estilo corporativo
(pdf_theme) que el resto de documentos del sistema.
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
    draw_signatures,
    draw_table_flowing,
    fecha_larga_es,
    get_styles,
    variable_table,
)
from pdf_generators.numero_letras import numero_a_letras, _apocope, _parse_monto


def _fecha_larga(valor):
    """Convierte una fecha 'YYYY-MM-DD' (o texto libre) a formato largo en español.

    Si no puede interpretarse como fecha, devuelve el texto original tal cual.
    """
    if isinstance(valor, (datetime, date)):
        return fecha_larga_es(valor)
    s = str(valor or "").strip()
    if not s:
        return "____________________"
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        try:
            return fecha_larga_es(date(y, mo, d))
        except ValueError:
            return s
    return s


def _partes_fecha(valor):
    """Devuelve (dia, mes_en_letras, anio) de una fecha 'YYYY-MM-DD' para el texto de firma."""
    s = str(valor or "").strip()
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        return str(d), MESES_ES.get(mo, "____________"), str(y)
    return "____", "____________", "________"


def _valor_en_texto(valor):
    """Construye la frase del valor total: 'QUINCE MILLONES DE PESOS COLOMBIANOS ($ 15.000.000 COP)'.

    Si 'valor' no es un monto numérico puro, se usa tal cual como texto (letras) y se
    omite la cifra entre paréntesis.
    """
    n = _parse_monto(valor)
    if n is None:
        texto = str(valor or "").strip()
        return texto or "____________________________________", "______________"
    letras = _apocope(numero_a_letras(n)).upper()
    conector = "DE " if (n >= 1_000_000 and n % 1_000_000 == 0) else ""
    letras_frase = f"{letras} {conector}".strip()
    cifra = f"{n:,}".replace(",", ".")
    return letras_frase, cifra


def generar_pdf_acta_inicio(datos):
    """
    Genera el PDF del Acta de Inicio.

    Args:
        datos (dict): Variables recolectadas desde el formulario web (contrato
                      seleccionado + campos propios del acta).
    """
    output_dir = os.path.join(os.getcwd(), "pdfs")
    os.makedirs(output_dir, exist_ok=True)

    nombre_archivo = f"Acta_Inicio_{datos.get('contract_number', 'SNC')}.pdf"
    filepath = os.path.join(output_dir, nombre_archivo)

    c = canvas.Canvas(filepath, pagesize=letter)
    page_width, page_height = letter
    cursor = PageCursor(page_width, page_height)
    usar_paleta_default()  # el Acta de Inicio no lleva marca: siempre paleta por defecto
    styles = get_styles()
    doc_ref = f"Acta de Inicio · Contrato No. {datos.get('contract_number', 'S/N')}"

    # --- Datos derivados ---
    letras_valor, cifra_valor = _valor_en_texto(datos.get("value", ""))
    fecha_inicio = _fecha_larga(datos.get("fecha_iniciacion", ""))
    fecha_fin = _fecha_larga(datos.get("fecha_terminacion", ""))
    dia_f, mes_f, anio_f = _partes_fecha(datos.get("signature_date", ""))

    interventoria = datos.get("interventoria", "") or "No aplica"
    ciudad = datos.get("project_city", "") or "____________________"
    proyecto = datos.get("project_name", "") or "____________________"
    director = datos.get("director_obra", "") or "____________________"
    sociedad = datos.get("sociedad_constructora", "") or "____________________"

    # --- ENCABEZADO ---
    draw_document_header(c, cursor, "Acta de Inicio", doc_ref)

    # --- TABLA DE DATOS DEL ACTA ---
    data_for_table = [
        ("Contrato:", datos.get("contract_number", "")),
        ("Contratante:", datos.get("employer_name", "")),
        ("Contratista:", datos.get("contractor_name", "")),
        ("Interventoría:", interventoria),
        ("Objeto:", datos.get("contract_object", "")),
        ("Valor Total:", f"{letras_valor} PESOS COLOMBIANOS ($ {cifra_valor} COP) incluido IVA."),
        ("Fecha de Iniciación:", fecha_inicio),
        ("Fecha de Terminación:", fecha_fin),
        ("Localización — Ciudad:", ciudad),
        ("Localización — Proyecto:", proyecto),
    ]
    tabla = variable_table(data_for_table, col_widths=[2.4 * inch, 4.6 * inch])
    draw_table_flowing(c, cursor, tabla, doc_ref)

    cursor.y -= 8

    # --- CUERPO DEL ACTA ---
    parrafo_fundamento = (
        "Lo anterior con fundamento en la cláusula del contrato de la referencia que permite "
        "iniciar labores con el Acta de Inicio, indicando fecha de inicio y finalización."
    )
    draw_paragraph(c, cursor, parrafo_fundamento, styles["clause_body"], doc_ref)

    parrafo_orden = (
        f"El ingeniero <b>{director}</b>, Director de Obra del proyecto <b>{proyecto}</b>, de la "
        f"sociedad constructora <b>{sociedad}</b>, informa y da la orden al contratista para que "
        f"inicie labores en la fecha indicada."
    )
    draw_paragraph(c, cursor, parrafo_orden, styles["clause_body"], doc_ref)

    parrafo_firma = (
        f"Se firma el presente documento el día <b>{dia_f}</b> del mes de <b>{mes_f}</b> "
        f"del año <b>{anio_f}</b>."
    )
    draw_paragraph(c, cursor, parrafo_firma, styles["clause_body"], doc_ref)

    # --- FIRMA DEL DIRECTOR DE OBRA ---
    draw_signatures(
        c,
        cursor,
        [
            {
                "x_center": page_width / 2.0,
                "role": "DIRECTOR DE OBRA",
                "lines": [
                    f"Nombre: {director}",
                    f"C.C. No.: {datos.get('director_cc', '') or '____________________'}",
                    f"Proyecto: {proyecto}",
                    f"Sociedad Constructora: {sociedad}",
                ],
            },
        ],
        doc_ref,
    )

    draw_footer(c, cursor, doc_ref)
    c.save()
    print(f"PDF de Acta de Inicio generado exitosamente en: {filepath}")


# Ejemplo de uso (prueba manual del generador)
if __name__ == "__main__":
    datos_ejemplo = {
        "contract_number": "40 de 2025",
        "employer_name": "INGEURBANISMO S.A.S.",
        "contractor_name": "Construcciones ABC Ltda.",
        "interventoria": "Interventoría Técnica XYZ",
        "contract_object": "Construcción de urbanización según planos y especificaciones técnicas.",
        "value": "250000000",
        "fecha_iniciacion": "2025-06-01",
        "fecha_terminacion": "2025-08-30",
        "project_city": "Rionegro, Antioquia",
        "project_name": "Parcelación Los Robles",
        "director_obra": "Ing. Carlos Pérez",
        "director_cc": "12.345.678",
        "sociedad_constructora": "INGEURBANISMO S.A.S.",
        "signature_date": "2025-06-01",
    }
    generar_pdf_acta_inicio(datos_ejemplo)
