# pdf_generators/orden_servicio_pdf.py
"""Generador de la Orden de Prestación de Servicios en PDF (ReportLab)."""

import os

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

from pdf_generators.pdf_theme import (
    PageCursor,
    activar_paleta_por_contratante,
    draw_document_header,
    draw_footer,
    draw_paragraph,
    draw_signatures,
    draw_table_flowing,
    fecha_larga_es,
    get_styles,
    section_table,
    section_title_bar,
)
from pdf_generators.numero_letras import formatear_moneda


def generar_pdf_orden_servicio(datos):
    """
    Genera el PDF de la Orden de Prestación de Servicios.

    Args:
        datos (dict): Variables de la orden de servicio recolectadas desde el formulario web.
    """
    output_dir = os.path.join(os.getcwd(), "pdfs")
    os.makedirs(output_dir, exist_ok=True)

    nombre_archivo = f"Orden_Servicio_{datos.get('contract_number', 'SNC')}.pdf"
    filepath = os.path.join(output_dir, nombre_archivo)

    c = canvas.Canvas(filepath, pagesize=letter)
    page_width, page_height = letter
    cursor = PageCursor(page_width, page_height)
    # Paleta y logo según el contratante (grafito INGEURBANISMO / carmín ROMBO / azul por defecto).
    logo_marca = activar_paleta_por_contratante(datos.get("employer_name", ""))
    styles = get_styles()
    doc_ref = f"Orden de Servicio No. {datos.get('contract_number', 'S/N')}"

    # Monto formateado a moneda + letras (p. ej. "$ 1.200.000 (UN MILLÓN DOSCIENTOS MIL PESOS M/CTE)")
    value_fmt = formatear_moneda(datos.get("value", ""))

    # Tipo de persona del contratista: 'natural' ajusta la redacción (sin representante legal).
    es_natural = str(datos.get("contractor_person_type", "")).strip().lower() == "natural"

    draw_document_header(c, cursor, "Orden de Prestación de Servicios", doc_ref, logo_path=logo_marca)

    # --- TABLA: DATOS DEL CONTRATANTE ---
    section_title_bar(c, cursor, "DATOS DEL CONTRATANTE")
    data_contratante = [
        [Paragraph("FECHA", styles["cell_label"]), Paragraph(datos.get("contract_date", ""), styles["cell_value"])],
        [Paragraph("RAZÓN SOCIAL", styles["cell_label"]), Paragraph(datos.get("employer_name", ""), styles["cell_value"])],
        [Paragraph("NIT", styles["cell_label"]), Paragraph(datos.get("employer_nit", ""), styles["cell_value"])],
        [Paragraph("REPRESENTANTE LEGAL", styles["cell_label"]), Paragraph(datos.get("legal_representative", ""), styles["cell_value"])],
        [Paragraph("C.C. REPRESENTANTE LEGAL", styles["cell_label"]), Paragraph(datos.get("legal_representative_id", ""), styles["cell_value"])],
        [Paragraph("DOMICILIO", styles["cell_label"]), Paragraph(datos.get("employer_address", ""), styles["cell_value"])],
    ]
    tabla_contratante = section_table(data_contratante, col_widths=[2.3 * inch, 4.7 * inch])
    draw_table_flowing(c, cursor, tabla_contratante, doc_ref)
    cursor.y -= 14

    # --- TABLA: DATOS DEL CONTRATISTA ---
    section_title_bar(c, cursor, "DATOS DEL CONTRATISTA")
    data_contratista = [
        [Paragraph("RAZÓN SOCIAL", styles["cell_label"]), Paragraph(datos.get("contractor_name", ""), styles["cell_value"])],
        [Paragraph("NIT", styles["cell_label"]), Paragraph(datos.get("contractor_id", ""), styles["cell_value"])],
        [Paragraph("REPRESENTANTE LEGAL", styles["cell_label"]), Paragraph(datos.get("legal_representative_contractor", ""), styles["cell_value"])],
        [Paragraph("C.C. REPRESENTANTE LEGAL", styles["cell_label"]), Paragraph(datos.get("legal_representative_contractor_id", ""), styles["cell_value"])],
        [Paragraph("DOMICILIO", styles["cell_label"]), Paragraph(datos.get("contractor_address", ""), styles["cell_value"])],
        [Paragraph("TELÉFONO", styles["cell_label"]), Paragraph(datos.get("contractor_phone", ""), styles["cell_value"])],
        [Paragraph("CORREO ELECTRÓNICO", styles["cell_label"]), Paragraph(datos.get("contractor_email", ""), styles["cell_value"])],
    ]
    if es_natural:
        # Persona natural: nombre + cédula, sin representante legal.
        data_contratista = [
            [Paragraph("NOMBRE", styles["cell_label"]), Paragraph(datos.get("contractor_name", ""), styles["cell_value"])],
            [Paragraph("CÉDULA", styles["cell_label"]), Paragraph(datos.get("contractor_id", ""), styles["cell_value"])],
            [Paragraph("DOMICILIO", styles["cell_label"]), Paragraph(datos.get("contractor_address", ""), styles["cell_value"])],
            [Paragraph("TELÉFONO", styles["cell_label"]), Paragraph(datos.get("contractor_phone", ""), styles["cell_value"])],
            [Paragraph("CORREO ELECTRÓNICO", styles["cell_label"]), Paragraph(datos.get("contractor_email", ""), styles["cell_value"])],
        ]
    tabla_contratista = section_table(data_contratista, col_widths=[2.3 * inch, 4.7 * inch])
    draw_table_flowing(c, cursor, tabla_contratista, doc_ref)
    cursor.y -= 14

    # --- TABLA: DATOS DEL CONTRATO ---
    section_title_bar(c, cursor, "DATOS DEL CONTRATO")
    texto_alcance = (
        "El Contratista realizará todas las actividades relacionadas con el objeto del contrato, de forma "
        "profesional, con la debida diligencia, ética, responsabilidad y empeño. Además, se tendrán en cuenta "
        "las actividades mencionadas en la preorden, que hace parte del presente documento."
    )
    texto_obligaciones_laborales = (
        "El Contratista deja expresa constancia de que asumirá los costos laborales y de honorarios del "
        "personal que disponga para el cabal cumplimiento del contrato. De igual forma, deja claro que no "
        "existe vínculo o relación laboral alguna entre EL CONTRATANTE y EL CONTRATISTA."
    )
    texto_seguridad_social = (
        "No existirá responsabilidad por parte de EL CONTRATANTE en materia de seguridad social o cubrimiento "
        "de riesgos por los servicios que preste EL CONTRATISTA, así como por el pago de los aportes a salud, "
        "pensiones, riesgos laborales, cajas de compensación, SENA e ICBF, que deberá realizar EL CONTRATISTA "
        "de acuerdo con su actividad."
    )
    texto_controversias = (
        "Cualquier controversia entre las partes será resuelta mediante arreglo directo; en caso de persistir "
        "la diferencia, se acudirá a la amigable composición y, posteriormente, a la justicia ordinaria."
    )
    texto_condicion_pago = (
        "Cuando la factura o cuenta de cobro cumpla con todos los requisitos exigidos previamente, EL "
        "CONTRATANTE cancelará el valor a EL CONTRATISTA máximo dentro de los 15 días hábiles siguientes a "
        "su presentación y aprobación a satisfacción."
    )
    data_contrato = [
        [Paragraph("OBJETO", styles["cell_label"]), Paragraph(datos.get("contract_object", ""), styles["cell_value"])],
        [Paragraph("NOMBRE DEL PROYECTO", styles["cell_label"]), Paragraph(datos.get("project_name", ""), styles["cell_value"])],
        [Paragraph("CIUDAD O LUGAR DEL PROYECTO", styles["cell_label"]), Paragraph(datos.get("project_city", ""), styles["cell_value"])],
        [Paragraph("ALCANCE", styles["cell_label"]), Paragraph(texto_alcance, styles["cell_value"])],
        [Paragraph("PLAZO", styles["cell_label"]), Paragraph(datos.get("contract_time", ""), styles["cell_value"])],
        [Paragraph("FECHA DE INICIO", styles["cell_label"]), Paragraph(datos.get("start_date", ""), styles["cell_value"])],
        [Paragraph("FECHA DE FINALIZACIÓN", styles["cell_label"]), Paragraph(datos.get("end_date", ""), styles["cell_value"])],
        [Paragraph("VALOR", styles["cell_label"]), Paragraph(value_fmt, styles["cell_value"])],
        [Paragraph("FORMA DE PAGO", styles["cell_label"]), Paragraph(datos.get("payment_frequency", ""), styles["cell_value"])],
        [Paragraph("CONDICIÓN DE PAGO", styles["cell_label"]), Paragraph(texto_condicion_pago, styles["cell_value"])],
        [Paragraph("OFERTA O COTIZACIÓN", styles["cell_label"]), Paragraph(datos.get("offer", ""), styles["cell_value"])],
        [Paragraph("OBSERVACIONES ESPECIALES", styles["cell_label"]), Paragraph(datos.get("special_observations", ""), styles["cell_value"])],
        [Paragraph("ASUNCIÓN DE OBLIGACIONES LABORALES", styles["cell_label"]), Paragraph(texto_obligaciones_laborales, styles["cell_value"])],
        [Paragraph("SEGURIDAD SOCIAL", styles["cell_label"]), Paragraph(texto_seguridad_social, styles["cell_value"])],
        [Paragraph("CONTROVERSIAS", styles["cell_label"]), Paragraph(texto_controversias, styles["cell_value"])],
    ]
    tabla_contrato = section_table(data_contrato, col_widths=[2.3 * inch, 4.7 * inch])
    draw_table_flowing(c, cursor, tabla_contrato, doc_ref)

    cursor.y -= 20
    signature_text = (
        f"Se firma en el municipio de Rionegro, Antioquia, el {fecha_larga_es()}, en dos (2) copias "
        "originales y de idéntico valor probatorio."
    )
    draw_paragraph(c, cursor, signature_text, styles["clause_body"], doc_ref)

    draw_signatures(
        c,
        cursor,
        [
            {
                "x_center": 2.15 * inch,
                "role": "CONTRATANTE",
                "lines": [
                    datos.get("employer_name", ""),
                    f"NIT: {datos.get('employer_nit', '')}",
                ],
            },
            {
                "x_center": page_width - 2.15 * inch,
                "role": "CONTRATISTA",
                "lines": [
                    datos.get("contractor_name", ""),
                    (f"C.C.: {datos.get('contractor_id', '')}" if es_natural
                     else f"NIT/C.C.: {datos.get('contractor_id', '')}"),
                ],
            },
        ],
        doc_ref,
    )

    draw_footer(c, cursor, doc_ref)
    c.save()
    print(f"Orden de Servicio generada exitosamente en: {filepath}")


# Ejemplo de uso (prueba manual del generador)
if __name__ == "__main__":
    datos_ejemplo_orden = {
        "contract_number": "OS-2025-001",
        "employer_name": "CONJUNTO HABITACIONAL LOTUS CASAS PROPIEDAD HORIZONTAL",
        "legal_representative": "WBEIMAR AURELIO GUZMÁN VALENCIA",
        "employer_nit": "901.195.881",
        "employer_address": "Calle 42A #79-85, Rionegro, Antioquia",
        "contractor_name": "ALCORES DEL RIO PH",
        "legal_representative_contractor": "WBEIMAR GUZMAN VALENCIA",
        "contractor_id": "901709804-8",
        "contractor_address": "Rionegro, Antioquia",
        "contract_date": "25/07/2026",
        "contract_object": (
            "Prestación de servicio para asesoría y elaboración de documento anexo al reglamento de propiedad "
            "horizontal respecto al manual de convivencia, manual de mantenimiento de fachadas, modificaciones "
            "al régimen sancionatorio del reglamento y otras consideraciones informadas por EL CONTRATANTE. EL "
            "CONTRATISTA también participará en la reunión de asamblea general ordinaria de propietarios que "
            "celebre EL CONTRATANTE en la fecha que este estipule, actuando como vocero consejero del conjunto "
            "residencial."
        ),
        "contract_time": "Dos (2) meses",
        "start_date": "01/08/2026",
        "end_date": "30/09/2026",
        "value": "1200000",
        "payment_frequency": "Anticipo del 50% ($600.000) a la firma. Saldo del 50% ($600.000) a los 5 días de presentado el servicio a satisfacción.",
    }
    generar_pdf_orden_servicio(datos_ejemplo_orden)
