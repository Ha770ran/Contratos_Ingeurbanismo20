# pdf_generators/suspension_pdf.py
"""Generador del Acta de Suspensión Temporal de Contrato en PDF (ReportLab).

Reproduce la minuta del Acta de Suspensión parametrizando las variables dinámicas
(partes, objeto, lugar, valores, avance, fechas de suspensión y motivo) y aplicando
el mismo estilo corporativo (pdf_theme) que el resto de documentos del sistema.

El 'Valor Inicial' y el 'Valor Ejecutado a la Fecha' pasan por el motor de
conversión a letras (numero_letras) para que en el PDF aparezcan en cifra y en texto.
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
    """Devuelve (día, mes_en_letras, año) de una fecha 'YYYY-MM-DD' para el texto de encabezado.

    Si no hay fecha válida, devuelve guiones para diligenciar a mano.
    """
    s = str(valor or "").strip()
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        return str(d), MESES_ES.get(mo, "____________"), str(y)
    return "____", "____________", "________"


def _frase_valor(valor):
    """Construye la frase '$ 15.000.000 M/CTE (QUINCE MILLONES PESOS M/CTE)'.

    Si 'valor' no es un monto numérico puro, se devuelve el texto tal cual (sin cifra).
    """
    n = _parse_monto(valor)
    if n is None:
        s = str(valor or "").strip()
        return s or "____________________"
    cifra = f"{n:,}".replace(",", ".")
    letras = _apocope(numero_a_letras(n)).upper()
    return f"$ {cifra} M/CTE ({letras} Pesos M/CTE)"


def generar_pdf_suspension(datos):
    """
    Genera el PDF del Acta de Suspensión Temporal de Contrato.

    Args:
        datos (dict): Variables recolectadas desde el formulario web (contrato
                      seleccionado + campos propios de la suspensión).
    """
    output_dir = os.path.join(os.getcwd(), "pdfs")
    os.makedirs(output_dir, exist_ok=True)

    numero_contrato = datos.get("contract_number", "SNC")
    # Nomenclatura exacta solicitada: 'Suspensión_contrato_<numero>.pdf'
    nombre_archivo = f"Suspensión_contrato_{numero_contrato}.pdf"
    filepath = os.path.join(output_dir, nombre_archivo)

    c = canvas.Canvas(filepath, pagesize=letter)
    page_width, page_height = letter
    cursor = PageCursor(page_width, page_height)
    usar_paleta_default()  # el Acta de Suspensión no lleva marca: siempre paleta por defecto
    styles = get_styles()
    doc_ref = f"Acta de Suspensión · Contrato No. {numero_contrato or 'S/N'}"

    # --- Variables de las partes ---
    employer_name = datos.get("employer_name", "____________________")
    employer_nit = datos.get("employer_nit", "____________")
    legal_representative = datos.get("legal_representative", "____________________")
    legal_representative_id = datos.get("legal_representative_id", "____________")
    contractor_name = datos.get("contractor_name", "____________________")
    contractor_id = datos.get("contractor_id", "____________")
    legal_rep_contractor = datos.get("legal_representative_contractor", "____________________")
    legal_rep_contractor_id = datos.get("legal_representative_contractor_id", "____________")

    # --- Variables del contrato / suspensión ---
    contract_object = datos.get("contract_object", "[Objeto no especificado]")
    ciudad = datos.get("project_city", "") or "____________________"
    lugar = datos.get("project_city", "") or "____________________"
    start_date = _fecha_larga(datos.get("start_date", ""))
    end_date = _fecha_larga(datos.get("end_date", ""))
    valor_inicial = _frase_valor(datos.get("value", ""))
    valor_ejecutado = _frase_valor(datos.get("valor_ejecutado", ""))
    avance = str(datos.get("avance_obra", "") or "____").strip()
    susp_inicio = _fecha_larga(datos.get("suspension_inicio", ""))
    susp_fin = _fecha_larga(datos.get("suspension_fin", ""))
    motivo = str(datos.get("motivo_suspension", "") or "____________________").strip()

    # Fecha del acta (día/mes/año) tomada de la fecha de inicio de la suspensión.
    dia_f, mes_f, anio_f = _partes_fecha(datos.get("suspension_inicio", ""))

    # --- ENCABEZADO ---
    draw_document_header(c, cursor, "Acta de Suspensión Temporal de Contrato", doc_ref)

    # --- PÁRRAFOS DE APERTURA ---
    parrafo_apertura = (
        f"En el municipio de <b>{ciudad}</b>, a los <b>{dia_f}</b> días del mes de <b>{mes_f}</b> "
        f"de <b>{anio_f}</b>, se reúnen por una parte <b>{employer_name}</b>, identificado con "
        f"NIT/C.C. {employer_nit}, representado legalmente por {legal_representative} (quien en "
        f"adelante se denominará el CONTRATANTE); y por la otra parte, <b>{contractor_name}</b>, "
        f"identificado con NIT/C.C. {contractor_id}, representado legalmente por "
        f"{legal_rep_contractor} (quien en adelante se denominará el CONTRATISTA)."
    )
    draw_paragraph(c, cursor, parrafo_apertura, styles["clause_body"], doc_ref)

    parrafo_acuerdo = (
        "Las partes, de mutuo acuerdo y de conformidad con el régimen civil y contractual "
        "colombiano, han decidido suscribir la presente ACTA DE SUSPENSIÓN DE OBRA, con base en "
        "los siguientes datos y cláusulas:"
    )
    draw_paragraph(c, cursor, parrafo_acuerdo, styles["clause_body"], doc_ref)
    cursor.y -= 6

    # --- SECCIÓN I: INFORMACIÓN GENERAL Y ESTADO DEL CONTRATO ---
    section_title_bar(c, cursor, "I. INFORMACIÓN GENERAL Y ESTADO DEL CONTRATO")
    motivo_text = (
        f"Las partes acuerdan que la ejecución de la obra se suspende temporalmente debido a: "
        f"{motivo}. Esta situación impide el normal desarrollo de los trabajos sin que configure "
        f"un incumplimiento de las partes."
    )
    data_for_table = [
        ("Objeto del Contrato:", contract_object),
        ("Lugar de Ejecución:", lugar),
        ("Fecha de Inicio:", start_date),
        ("Fecha de Finalización Inicial:", end_date),
        ("Valor Inicial del Contrato:", valor_inicial),
        ("Valor Ejecutado a la Fecha:", valor_ejecutado),
        ("Porcentaje (%) de Avance de Obra:", f"{avance} %"),
        ("Fecha de Suspensión:", f"A partir del {susp_inicio}"),
        ("Fecha de Finalización de la Suspensión:", f"Hasta el {susp_fin}"),
        ("Motivo de la Suspensión:", motivo_text),
    ]
    tabla = variable_table(data_for_table, col_widths=[2.6 * inch, 4.4 * inch])
    draw_table_flowing(c, cursor, tabla, doc_ref)
    cursor.y -= 10

    # --- SECCIÓN II: CLÁUSULAS DEL ACTA DE SUSPENSIÓN ---
    section_title_bar(c, cursor, "II. CLÁUSULAS DEL ACTA DE SUSPENSIÓN")

    clausulas = [
        (
            "CLÁUSULA PRIMERA: Paz y Salvo en Obligaciones del Contratante.",
            "El CONTRATISTA manifiesta de manera libre, consciente y voluntaria que, a la fecha de "
            "firma de la presente acta, el CONTRATANTE se encuentra completamente al día en el "
            "cumplimiento de todas y cada una de sus obligaciones contractuales, en especial "
            "aquellas de índole económica, de soporte y logísticas pactadas para el correcto "
            "desarrollo de la obra.",
        ),
        (
            "CLÁUSULA SEGUNDA: Inexistencia de Reclamaciones.",
            "El CONTRATISTA declara expresamente que no tiene, ni presentará a futuro, "
            "reclamaciones, quejas, demandas, controversias, problemas o peticiones pendientes en "
            "contra del CONTRATANTE con ocasión de la ejecución del contrato hasta la fecha de la "
            "presente suspensión, otorgando un paz y salvo recíproco respecto a las actividades "
            "ejecutadas hasta el momento.",
        ),
        (
            "CLÁUSULA TERCERA: Obligación Legal de Actualización de Pólizas.",
            "De conformidad con la normatividad legal vigente y las exigencias del contrato "
            "principal, el CONTRATISTA asume el deber legal y contractual de prorrogar, modificar y "
            "actualizar de manera inmediata las pólizas de seguro y garantías constituidas para el "
            "amparo del contrato, notificando los nuevos plazos y condiciones derivados de esta "
            "suspensión a la respectiva compañía aseguradora. El incumplimiento de esta obligación "
            "se considerará un incumplimiento contractual grave y dará derecho al contratante a "
            "aplicar las sanciones previstas en el contrato.",
        ),
        (
            "CLÁUSULA CUARTA: Conformidad con la Suspensión.",
            "Ambas partes reiteran de manera expresa su plena conformidad, aceptación y acuerdo con "
            "la suspensión temporal del contrato bajo los términos, fechas, porcentajes y valores "
            "económicos descritos en la sección de información general de este documento.",
        ),
        (
            "CLÁUSULA QUINTA: Indemnidad del Contrato.",
            "Las partes aclaran que la presente acta solo modifica temporalmente el cronograma de "
            "ejecución del contrato debido a la suspensión aquí pactada. Por lo tanto, todas las "
            "demás cláusulas, obligaciones, derechos y condiciones del contrato original que no "
            "hayan sido expresamente modificadas en esta acta de suspensión permanecen intactas, "
            "vigentes y con plena validez jurídica.",
        ),
    ]
    for titulo, texto in clausulas:
        draw_clause(c, cursor, titulo, texto, styles, doc_ref)

    # --- PÁRRAFO DE CIERRE ---
    parrafo_cierre = (
        "Para constancia de lo anterior y en señal de asentimiento y buena fe, se firma en dos (2) "
        "ejemplares del mismo tenor y valor legal, en la fecha y lugar inicialmente indicados."
    )
    draw_paragraph(c, cursor, parrafo_cierre, styles["clause_body"], doc_ref)

    # --- FIRMAS (Contratante y Contratista) ---
    draw_signatures(
        c,
        cursor,
        [
            {
                "x_center": 2.15 * inch,
                "role": "EL CONTRATANTE",
                "lines": [
                    legal_representative,
                    f"C.C. No. {legal_representative_id}",
                    f"En representación de: {employer_name}",
                ],
            },
            {
                "x_center": page_width - 2.15 * inch,
                "role": "EL CONTRATISTA",
                "lines": [
                    legal_rep_contractor,
                    f"C.C. No. {legal_rep_contractor_id}",
                    f"En representación de: {contractor_name}",
                ],
            },
        ],
        doc_ref,
    )

    draw_footer(c, cursor, doc_ref)
    c.save()
    print(f"PDF del Acta de Suspensión generado exitosamente en: {filepath}")


# Ejemplo de uso (prueba manual del generador)
if __name__ == "__main__":
    datos_ejemplo = {
        "contract_number": "43",
        "employer_name": "INGEURBANISMO S.A.S.",
        "employer_nit": "900.474.198",
        "legal_representative": "Juan Pérez Gómez",
        "legal_representative_id": "71.234.567",
        "contractor_name": "Construcciones ABC Ltda.",
        "contractor_id": "901.709.804-8",
        "legal_representative_contractor": "María López Ruiz",
        "legal_representative_contractor_id": "43.210.987",
        "contract_object": "Construcción de redes eléctricas del proyecto Hato Verde.",
        "project_city": "Rionegro, Antioquia",
        "start_date": "2025-06-01",
        "end_date": "2025-12-01",
        "value": "250000000",
        "valor_ejecutado": "120000000",
        "avance_obra": "48",
        "suspension_inicio": "2025-09-01",
        "suspension_fin": "2025-10-15",
        "motivo_suspension": "Ola invernal que impide el ingreso de maquinaria y la fundición de concreto.",
    }
    generar_pdf_suspension(datos_ejemplo)
