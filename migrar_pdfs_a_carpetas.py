# migrar_pdfs_a_carpetas.py
"""Migración idempotente de los PDF planos de 'pdfs/' a subcarpetas de expediente
'pdfs/<numero>_<anio>/', a partir de 'contracts.xlsx'.

- Por defecto corre en modo SIMULACIÓN (--dry-run): solo muestra lo que haría.
- Con --execute aplica los movimientos (os.replace), SIN borrar ni sobrescribir
  destinos existentes (si el destino ya existe, se omite y se reporta).
- No toca 'contracts.xlsx' ni la carpeta 'documentos_word/'.

Uso:
    python migrar_pdfs_a_carpetas.py            # simulación
    python migrar_pdfs_a_carpetas.py --execute  # aplicar
"""

import os
import re
import sys
import glob
import datetime

import pandas as pd

PDF_DIR = os.path.join(os.getcwd(), "pdfs")
EXCEL = "contracts.xlsx"

# Prefijos de los PDF por tipo de documento (deben coincidir con los generadores).
PREFIJOS_CONTRATO = [
    "Contrato_Obra_", "Contrato_Construccion_", "Contrato_Suministro_",
    "Contrato_Prestacion_Servicios_", "Orden_Servicio_", "Contrato_Transporte_",
]
PREFIJOS_DERIVADOS = ["Acta_Inicio_", "Suspensión_contrato_", "Acta_Liquidacion_"]


def _normalizar_numero(valor):
    """8.0 -> '8'; vacío/nan -> ''."""
    num = valor
    if isinstance(num, float) and num.is_integer():
        num = int(num)
    num = str(num).strip()
    if not num or num.lower() == "nan":
        return ""
    return num


def _anio(row):
    """Año desde contract_date -> start_date -> acta_inicio_date -> año actual."""
    for campo in ("contract_date", "start_date", "acta_inicio_date"):
        v = row.get(campo, "")
        if pd.isna(v):
            continue
        m = re.match(r"(\d{4})", str(v).strip())
        if m:
            return m.group(1)
    return str(datetime.date.today().year)


def _pdfs_en_raiz_de(num):
    """Nombres de PDF (en la RAÍZ de pdfs/) asociados a un número de contrato."""
    nombres = []
    for pref in PREFIJOS_CONTRATO + PREFIJOS_DERIVADOS:
        f = f"{pref}{num}.pdf"
        if os.path.isfile(os.path.join(PDF_DIR, f)):
            nombres.append(f)
    # Otrosíes: Otrosi_<num>_<k>.pdf y Otrosi_<num>.pdf (solo en la raíz).
    for ruta in glob.glob(os.path.join(PDF_DIR, f"Otrosi_{num}_*.pdf")):
        nombres.append(os.path.basename(ruta))
    f = f"Otrosi_{num}.pdf"
    if os.path.isfile(os.path.join(PDF_DIR, f)):
        nombres.append(f)
    # Únicos preservando orden.
    vistos, out = set(), []
    for n in nombres:
        if n not in vistos:
            vistos.add(n)
            out.append(n)
    return out


def main():
    ejecutar = "--execute" in sys.argv[1:]
    modo = "EJECUCIÓN" if ejecutar else "SIMULACIÓN (--dry-run)"
    print(f"=== Migración de PDFs a pdfs/<numero>_<anio>/  [{modo}] ===")

    if not os.path.isdir(PDF_DIR):
        print(f"No existe la carpeta de PDFs: {PDF_DIR}")
        return
    if not os.path.isfile(EXCEL):
        print(f"No existe el Excel: {EXCEL}")
        return

    df = pd.read_excel(EXCEL).fillna("")
    movidos = omitidos = 0
    procesados = set()

    for _, row in df.iterrows():
        num = _normalizar_numero(row.get("contract_number", ""))
        if not num:
            continue
        carpeta_nombre = f"{num}_{_anio(row)}"
        carpeta = os.path.join(PDF_DIR, carpeta_nombre)
        archivos = _pdfs_en_raiz_de(num)
        if not archivos:
            continue

        print(f"\n[Contrato {num}] -> {carpeta_nombre}/")
        for fn in archivos:
            if fn in procesados:
                continue
            procesados.add(fn)
            origen = os.path.join(PDF_DIR, fn)
            destino = os.path.join(carpeta, fn)
            if os.path.exists(destino):
                print(f"   OMITIR (ya existe en destino): {fn}")
                omitidos += 1
                continue
            print(f"   MOVER: pdfs/{fn}  ->  pdfs/{carpeta_nombre}/{fn}")
            if ejecutar:
                os.makedirs(carpeta, exist_ok=True)
                os.replace(origen, destino)
            movidos += 1

    print("\n=== Resumen ===")
    print(f"  PDFs {'movidos' if ejecutar else 'a mover'}: {movidos}")
    print(f"  Omitidos (destino ya existía): {omitidos}")
    if not ejecutar:
        print("\n  Nada se movió (simulación). Ejecuta con --execute para aplicar.")


if __name__ == "__main__":
    main()
