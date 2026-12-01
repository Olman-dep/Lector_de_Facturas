# 📦 Escáner de Facturas e Inventario Automático (Costo $0)

Sistema local en Python que permite tomar fotos de facturas con el celular, extraer los productos y cantidades mediante **Tesseract OCR + OpenCV**, validar coincidencias de nombres y actualizar automáticamente un archivo de inventario en **Excel (`.xlsx`)**.

---

## 🏗️ Arquitectura del Sistema (Pipeline)

1. **Captura:** Envío de foto desde el celular mediante una interfaz web local (**Streamlit**) o un bot de **Telegram**.
2. **Preprocesamiento (`OpenCV`):** Limpieza de sombras, escala de grises y binarización adaptativa para maximizar la precisión del OCR.
3. **Extracción de Texto (`Tesseract`):** Lectura de caracteres configurada para bloques de recibos/facturas (`--psm 6`).
4. **Parseo de Datos (`Regex` / `Ollama`):** Estructuración del texto crudo en listas de ítems (`producto`, `cantidad`, `precio`).
5. **Validación (*Human-in-the-loop*):** Vista previa editable para corregir posibles errores de lectura antes de escribir en disco.
6. **Actualización de Excel (`RapidFuzz` + `OpenPyXL`):** Búsqueda difusa (*fuzzy matching*) contra el catálogo existente para sumar el stock y registrar el historial.

---

## 📁 Estructura Recomendada del Proyecto

```text
inventario-ocr/
│
├── data/
│   ├── inventario.xlsx         # Archivo principal con hojas: 'Inventario' e 'Historial'
│   └── facturas_procesadas/    # Respaldo de imágenes ya escaneadas
│
├── src/
│   ├── __init__.py
│   ├── preprocesamiento.py     # Filtros de OpenCV (escala de grises, threshold, deskew)
│   ├── ocr_engine.py           # Wrapper de pytesseract
│   ├── parser.py               # Extracción de ítems (Regex o conexión a Ollama local)
│   └── excel_manager.py        # Lógica de RapidFuzz y escritura con OpenPyXL
│
├── app.py                      # Interfaz web local (Streamlit) para subir fotos y confirmar datos
├── requirements.txt            # Dependencias de Python
└── README.md                   # Documentación del proyecto
```

---

## 🛠️ Requisitos Previos e Instalación

### 1. Instalar el motor binario de Tesseract OCR
Python necesita que el programa base esté instalado en tu sistema operativo:

* **Windows:**
  1. Descarga el instalador desde [UB-Mannheim Tesseract](https://github.com/UB-Mannheim/tesseract/wiki).
  2. Durante la instalación, marca la casilla de idiomas adicionales y selecciona **Spanish (`spa`)**.
  3. Agrega la ruta de instalación (por defecto `C:\Program Files\Tesseract-OCR`) a las **Variables de Entorno (PATH)** de Windows.

* **Linux (Ubuntu/Debian):**
  ```bash
  sudo apt update
  sudo apt install tesseract-ocr tesseract-ocr-spa
  ```

* **macOS:**
  ```bash
  brew install tesseract tesseract-lang
  ```

Verifica que quedó bien instalado ejecutando en tu terminal:
```bash
tesseract --version
```

---

### 2. Configurar el entorno de Python

Clona o crea tu carpeta de proyecto, abre una terminal dentro de ella y crea un entorno virtual:

```bash
# Crear entorno virtual
python -m venv venv

# Activar en Windows:
venv\Scripts\activate

# Activar en Linux/Mac:
source venv/bin/activate
```

Crea un archivo llamado `requirements.txt` con el siguiente contenido:
```text
opencv-python-headless==4.9.0.80
pytesseract==0.3.10
openpyxl==3.1.2
rapidfuzz==3.6.1
streamlit==1.32.0
pandas==2.2.1
Pillow==10.2.0
```

Instala todas las librerías:
```bash
pip install -r requirements.txt
```

---

## 📊 Estructura del Excel (`data/inventario.xlsx`)

Antes de correr el sistema, crea un archivo de Excel llamado `inventario.xlsx` dentro de la carpeta `data/` con dos pestañas exactas:

1. **Pestaña `Inventario`:**
   * **Columna A (`Producto`):** Nombre estándar del artículo (ej. `Arroz Diana 500g`).
   * **Columna B (`Stock`):** Cantidad numérica actual (ej. `15`).
   * **Columna C (`Ultima_Actualizacion`):** Fecha del último ingreso.

2. **Pestaña `Historial`:**
   * **Columna A (`Fecha`):** Timestamp de la operación.
   * **Columna B (`Texto_OCR`):** Nombre tal como lo leyó la factura.
   * **Columna C (`Producto_Asignado`):** Nombre con el que hizo match en el inventario.
   * **Columna D (`Cantidad_Sumada`):** Unidades agregadas.

---

## 🚀 Hoja de Ruta (Roadmap de Desarrollo)

- [ ] **Fase 1: Prueba de laboratorio OCR (`preprocesamiento.py` + `ocr_engine.py`)**
  - Tomar 3 a 5 fotos reales de tus facturas con distinta iluminación.
  - Ajustar los parámetros de `cv2.adaptiveThreshold` hasta lograr una lectura limpia de los nombres y cantidades.
- [ ] **Fase 2: Extractor de ítems (`parser.py`)**
  - Implementar expresiones regulares si tus proveedores tienen un formato fijo, o instalar [Ollama](https://ollama.com/) en local (ej. modelo `qwen2.5:3b`) para extraer el JSON automáticamente de cualquier formato de factura.
- [ ] **Fase 3: Conexión a Excel (`excel_manager.py`)**
  - Configurar `rapidfuzz` con un umbral de similitud del `80%` para asociar abreviaturas de factura con tu catálogo real.
- [ ] **Fase 4: Interfaz móvil local (`app.py`)**
  - Crear una vista rápida en Streamlit con `st.camera_input()` o `st.file_uploader()` y una tabla editable (`st.data_editor()`) para revisar y confirmar los datos desde el celular conectado al mismo Wi-Fi.

---

## 💡 Consejos para mejores resultados en las fotos
* **Iluminación uniforme:** Evita sombras proyectadas por el propio celular sobre el papel.
* **Contraste:** Coloca la factura (especialmente si es papel térmico blanco) sobre una superficie oscura (una mesa de madera oscura o un cuaderno negro) para facilitar el recorte automático de bordes.
* **Papel arrugado:** Estira bien la tirilla antes de tomar la foto; las ondas deforman las letras y confunden a Tesseract.
