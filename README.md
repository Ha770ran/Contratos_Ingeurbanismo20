# Contract_OC_Automation7

Aplicación web en Flask para automatizar la creación de contratos y órdenes de servicio en PDF a partir de formularios web y registrar los datos en Excel.

## Características
- Formularios web para generar:
  - Contrato de Obra Civil
  - Contrato de Suministro e Instalación
  - Contrato de Prestación de Servicios
  - Orden de Servicio
  - Otrosí (modificación de un contrato existente)
- Generación de PDFs con ReportLab (diseño con tablas, cláusulas y firmas)
- Registro de cada contrato en `contracts.xlsx`
- Tabla web para listar contratos guardados
- Copyright al pie de cada PDF

## Requisitos
- Python 3.10+
- pip

Paquetes principales (también en `requirements.txt`):
- Flask
- pandas
- reportlab
- openpyxl (lector/escritor de Excel)

## Instalación (Windows/PowerShell)
1) Ubicarse en la carpeta raíz del proyecto:
```powershell
cd "C:\Users\hebii\OneDrive\Desktop\Proyectos\contract_oc_automation7"
```

2) Crear y activar entorno virtual:
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

3) Instalar dependencias:
```powershell
pip install -r requirements.txt
```
Si no cuentas con `requirements.txt`, genera uno con:
```powershell
pip freeze > requirements.txt
```

## Ejecutar la aplicación
```powershell
python app.py
```
Abrir `http://127.0.0.1:5000` en el navegador.

## Uso
- Menú “Contratos Civiles” → elegir el tipo de contrato.
- Completar el formulario → se genera el PDF y se guarda/actualiza en `contracts.xlsx`.
- “Lista de Contratos” → muestra los registros guardados en el Excel.

### Otrosí
- Menú “Contratos Civiles” → “Otrosí”.
- Seleccionar el “Número de Contrato” existente.
- Completar 4 campos del Otrosí:
  - Objeto, Valor, Duración, Observaciones Especiales.
- Al enviar:
  - Se actualizan en Excel las columnas `objeto_otrosi`, `valor_otrosi`, `duracion_otrosi`, `observaciones_otrosi`.
  - Se genera `pdfs/Otrosi_[NUMERO].pdf` con:
    - 1ª página: tabla de datos del contrato original
    - 2ª página: cláusulas del Otrosí (incluye sexta y séptima) y 3 firmas (Contratante, Contratista, Director de Obra)

## Estructura del proyecto (resumen)
```
contract_oc_automation7/
  app.py                    # Rutas Flask y lógica principal
  templates/                # HTML (Jinja2)
  static/                   # CSS, imágenes (logo)
  pdf_generators/           # Generadores de PDF por tipo de contrato
  pdfs/                     # Salida de PDFs generados
  contracts.xlsx            # Registro de contratos
  requirements.txt          # Dependencias (opcional)
```

## Notas importantes
- Excel en Windows bloquea el archivo si está abierto. Si aparece “permission denied”:
  - Cierra `contracts.xlsx` y reintenta.
- Si el Excel tenía tipos numéricos en columnas del Otrosí, la app las convierte a texto antes de escribir.
- Asegura que el logo existe en `static/logo_ingeurbanismo.jpg`.

## Subir a GitHub (resumen)
```powershell
git init
git add .
git commit -m "Inicializa Contract_OC_Automation7"
git branch -M main
git remote add origin https://github.com/tu-usuario/Contract_OC_Automation7.git
git push -u origin main
```

## Licencia
© HEBITECH. All rights reserved.


