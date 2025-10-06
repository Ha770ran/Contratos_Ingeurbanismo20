#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para arreglar las columnas del Otrosí en el archivo contracts.xlsx
Convierte las columnas del Otrosí a tipo string para evitar errores de tipo
"""

import pandas as pd
import os

def arreglar_columnas_otrosi():
    """
    Arregla las columnas del Otrosí convirtiéndolas a tipo string
    """
    excel_file = "contracts.xlsx"
    
    print("Arreglando columnas del Otrosi...")
    
    if not os.path.exists(excel_file):
        print("ERROR: No se encontró el archivo contracts.xlsx")
        return False
    
    try:
        # Leer el archivo Excel
        df = pd.read_excel(excel_file)
        print(f"Archivo leído exitosamente. Contiene {len(df)} contratos.")
        
        # Columnas del Otrosí que necesitan ser convertidas a string
        columnas_otrosi = ['objeto_otrosi', 'valor_otrosi', 'duracion_otrosi', 'observaciones_otrosi']
        
        for col in columnas_otrosi:
            if col in df.columns:
                # Convertir a string y reemplazar 'nan' con string vacío
                df[col] = df[col].astype(str)
                df[col] = df[col].replace('nan', '')
                print(f"Columna '{col}' convertida a string")
            else:
                print(f"Columna '{col}' no encontrada")
        
        # Guardar el archivo corregido
        df.to_excel(excel_file, index=False)
        print("Archivo corregido y guardado exitosamente.")
        
        return True
        
    except Exception as e:
        print(f"ERROR al procesar el archivo: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("ARREGLANDO COLUMNAS DEL OTROSI")
    print("=" * 50)
    
    success = arreglar_columnas_otrosi()
    
    if success:
        print("\n¡Proceso completado exitosamente!")
        print("Las columnas del Otrosi han sido corregidas.")
    else:
        print("\nEl proceso falló. Revisa los errores anteriores.")
    
    print("=" * 50)