#app.py
# Este es el archivo principal de la aplicación Flask para generar contratos comerciales.

from flask import Flask, render_template, request, redirect
import pandas as pd
import os

# funcion de cada archivo pdf:

from pdf_generators.obra_pdf import generar_pdf_obra
from pdf_generators.suministro_pdf import generar_pdf_suministro
from pdf_generators.prestacion_de_servicios_pdf import generar_pdf_prestacion
from pdf_generators.orden_servicio_pdf import generar_pdf_orden_servicio
from pdf_generators.otrosi_pdf import generar_pdf_otrosi

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

# --- Rutas para mostrar formularios ---
@app.route("/contrato/obra")
def contrato_obra_form(): # Renombrado para claridad (form)
    return render_template("form_obra.html")

@app.route("/contrato/suministro_instalacion")
def contrato_suministro_form(): # Renombrado para claridad (form)
    return render_template("form_suministro.html")

@app.route("/contrato/prestacion") # NUEVA RUTA PARA MOSTRAR FORMULARIO DE PRESTACIÓN
def contrato_prestacion_form():
    return render_template("form_prestacion.html")

@app.route("/contrato/orden_servicio")
def contrato_orden_servicio_form():    
    return render_template("form_orden_servicio.html")

@app.route("/contrato/otrosi")
def otrosi_form():
    # Leer el archivo Excel con los contratos
    excel_file = "contracts.xlsx"
    contratos = []
    if os.path.exists(excel_file):
        try:
            df = pd.read_excel(excel_file)
            contratos = df.to_dict(orient="records")
        except Exception as e:
            contratos = []
    # Renderiza el formulario y pasa la lista de contratos
    return render_template("form_otrosi.html", contratos=contratos)

# --- RUTA PARA LISTAR LOS CONTRATOS GENERADOS ---

@app.route('/tabla_contratos')
def tabla_contratos():
    excel_file = "contracts.xlsx"
    if os.path.exists(excel_file):
        try:
            df = pd.read_excel('contracts.xlsx')
            if df.empty:
                return "El archivo de contratos está vacío."
            # Convertir NaT a string vacío o un placeholder si es necesario para la plantilla
            df = df.fillna('') 
            return render_template("tabla_contratos.html", data=df.to_dict(orient="records"))
        except Exception as e:
            return f"Error al leer el archivo Excel: {e}"
    return "No hay contratos registrados o el archivo no existe."

# --- Rutas para crear contratos (procesar formularios) ---

#contrato de obra:

@app.route("/create_obra", methods=["POST"])
def create_obra():
    datos = request.form.to_dict()
    datos['tipo_contrato'] = 'Obra Civil' # Añadir tipo de contrato
    generar_pdf_obra(datos)

    # Guardar en Excel
    excel_file = "contracts.xlsx"
    try:
        df_excel = pd.read_excel(excel_file) if os.path.exists(excel_file) else pd.DataFrame()
    except Exception as e: # Manejo de error si el excel está corrupto o no es un excel válido
        print(f"Error leyendo el Excel: {e}. Se creará uno nuevo.")
        df_excel = pd.DataFrame()
        
    df_new_row = pd.DataFrame([datos])
    df_final = pd.concat([df_excel, df_new_row], ignore_index=True)
    df_final.to_excel(excel_file, index=False)

    return redirect("/")

#contrato de suministro:

@app.route("/create_suministro", methods=["POST"])
def create_suministro():
    datos = request.form.to_dict()
    datos['tipo_contrato'] = 'Suministro e Instalación' # Añadir tipo de contrato
    generar_pdf_suministro(datos) 

    # Lógica para guardar en Excel
    excel_file = "contracts.xlsx"
    try:
        df_excel = pd.read_excel(excel_file) if os.path.exists(excel_file) else pd.DataFrame()
    except Exception as e:
        print(f"Error leyendo el Excel: {e}. Se creará uno nuevo.")
        df_excel = pd.DataFrame()

    df_new_row = pd.DataFrame([datos])
    df_final = pd.concat([df_excel, df_new_row], ignore_index=True)
    df_final.to_excel(excel_file, index=False)

    return redirect("/")

#contrato de prestacion de servicios:

@app.route("/create_prestacion", methods=["POST"]) # NUEVA RUTA PARA CREAR CONTRATO DE PRESTACIÓN
def create_prestacion():
    datos = request.form.to_dict()
    datos['tipo_contrato'] = 'Prestación de Servicios' # Añadir tipo de contrato
    generar_pdf_prestacion(datos)

    # Lógica para guardar en Excel
    excel_file = "contracts.xlsx"
    try:
        df_excel = pd.read_excel(excel_file) if os.path.exists(excel_file) else pd.DataFrame()
    except Exception as e:
        print(f"Error leyendo el Excel: {e}. Se creará uno nuevo.")
        df_excel = pd.DataFrame()
        
    df_new_row = pd.DataFrame([datos])
    df_final = pd.concat([df_excel, df_new_row], ignore_index=True)
    df_final.to_excel(excel_file, index=False)

    return redirect("/")

# orden de servicios:

@app.route("/create_orden_servicio", methods=["POST"]) # NUEVA RUTA PARA CREAR CONTRATO DE ORDEN DE SERVICIO
def create_orden_servicio():
    datos = request.form.to_dict()
    datos['tipo_contrato'] = 'Orden de Servicio' # Añadir tipo de contrato
    generar_pdf_orden_servicio(datos)

    # Logica para guardar en Excel
    excel_file = "contracts.xlsx"
    try:
        df_excel = pd.read_excel(excel_file) if os.path.exists(excel_file) else pd.DataFrame()
    except Exception as e: # Manejo de error si el excel está corrupto o no es un excel válido
        print(f"Error leyendo el Excel: {e}. Se creará uno nuevo.")
        df_excel = pd.DataFrame()
        
    df_new_row = pd.DataFrame([datos])
    df_final = pd.concat([df_excel, df_new_row], ignore_index=True)
    df_final.to_excel(excel_file, index=False)

    return redirect("/")

# Otrosi: 

@app.route("/create_otrosi", methods=["POST"])
def create_otrosi():
    # Obtener datos del formulario
    datos = request.form.to_dict()
    
    # Extraer las 4 variables específicas del Otrosí
    numero_contrato = datos.get('contract_number')
    objeto_otrosi = datos.get('contract_object')
    valor_otrosi = datos.get('value')
    duracion_otrosi = datos.get('contract_time')
    observaciones_otrosi = datos.get('special_observations')
    
    # Leer el Excel actual
    excel_file = "contracts.xlsx"
    try:
        df = pd.read_excel(excel_file)
        
        # Convertir las columnas del Otrosí a tipo string para evitar errores de tipo
        columnas_otrosi = ['objeto_otrosi', 'valor_otrosi', 'duracion_otrosi', 'observaciones_otrosi']
        for col in columnas_otrosi:
            if col in df.columns:
                df[col] = df[col].astype(str)
        
        # Buscar la fila del contrato por número
        mask = df['contract_number'] == numero_contrato
        if mask.any():
            # Actualizar solo las 4 columnas del Otrosí
            df.loc[mask, 'objeto_otrosi'] = str(objeto_otrosi)
            df.loc[mask, 'valor_otrosi'] = str(valor_otrosi)
            df.loc[mask, 'duracion_otrosi'] = str(duracion_otrosi)
            df.loc[mask, 'observaciones_otrosi'] = str(observaciones_otrosi)
            
            # Guardar el Excel actualizado
            df.to_excel(excel_file, index=False)
            
            # Generar el PDF del Otrosí
            generar_pdf_otrosi(datos)
            
            return redirect("/")
        else:
            return "Error: No se encontró el contrato con ese número."
            
    except Exception as e:
        return f"Error al procesar el Otrosí: {e}"

#final del codigo
    
if __name__ == "__main__":
    app.run(debug=True)

