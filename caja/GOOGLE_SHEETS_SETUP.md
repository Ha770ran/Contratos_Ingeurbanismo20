# Sincronización con Google Sheets

Cada vez que se **crea**, **edita** o **cambia el estado** de un contrato, la app
guarda en `contracts.xlsx` y además refleja el cambio en una Hoja de Cálculo de
Google (compartida con `juridica@ingeurbanismo.com`).

La integración es **opcional y con degradación elegante**: si falta la librería o
las credenciales, la app sigue funcionando en local y solo omite la sincronización.

## 1. Instalar dependencias

```bash
pip install -r requirements.txt
```

(instala `gspread` y `google-auth`).

## 2. Crear la cuenta de servicio (una sola vez)

1. Ir a <https://console.cloud.google.com/> → crear/elegir un proyecto.
2. Habilitar **Google Sheets API** y **Google Drive API**.
3. **Credenciales → Crear credenciales → Cuenta de servicio**.
4. Dentro de la cuenta de servicio: **Claves → Agregar clave → JSON**.
5. Guardar el archivo descargado como `credentials.json` en la raíz del proyecto
   (ya está en `.gitignore`, no se sube al repositorio).

## 3. Compartir la hoja con la cuenta de servicio

1. Crear la Hoja de Cálculo en Google Sheets (o usar la existente).
2. Copiar el **correo de la cuenta de servicio** (algo como
   `...@...iam.gserviceaccount.com`, está dentro de `credentials.json`).
3. En la hoja → **Compartir** → agregar ese correo como **Editor**.
4. Compartirla también con `juridica@ingeurbanismo.com` (como Editor/Lector).

## 4. Configurar variables de entorno

| Variable | Descripción | Valor por defecto |
|---|---|---|
| `GOOGLE_SYNC_ENABLED` | `0` desactiva la sincronización | `1` (activa) |
| `GOOGLE_CREDENTIALS_FILE` | Ruta al JSON de la cuenta de servicio | `./credentials.json` |
| `GOOGLE_SHEET_ID` | ID de la hoja (recomendado; tiene prioridad) | *(vacío)* |
| `GOOGLE_SHEET_NAME` | Nombre del documento (si no se usa ID) | `Contratos Ingeurbanismo` |
| `GOOGLE_WORKSHEET` | Nombre de la pestaña/hoja | `Contratos` |

> El **ID** es la parte de la URL entre `/d/` y `/edit`:
> `https://docs.google.com/spreadsheets/d/`**`<ESTE_ES_EL_ID>`**`/edit`

Ejemplo (PowerShell):

```powershell
$env:GOOGLE_SHEET_ID = "1AbC...xyz"
python app.py
```

## 5. Orden de columnas (debe coincidir con Google Apps Script)

| Columna | Contenido | Clave interna |
|---|---|---|
| A | Número de Contrato | `contract_number` |
| B | Contratante | `employer_name` |
| C | Contratista | `contractor_name` |
| D | Objeto del Contrato | `contract_object` |
| E | Estado del Contrato | `contract_status` |
| F | Proyecto / Obra | `project_name` |
| G | *(reservada, vacía)* | — |
| H | Fecha de Finalización | `end_date` |

La primera fila de la hoja es el encabezado; los datos empiezan en la fila 2.
