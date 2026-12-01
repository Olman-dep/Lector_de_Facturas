# 📦 Inventario por Foto de Factura

Sistema local en Python: tomas una foto de la factura con el celular, el sistema **lee los productos y cantidades**, tú **revisas y corriges** en pantalla, y al confirmar se **actualiza el inventario en Excel**.

- 💸 Costo $0, sin suscripciones ni APIs externas.
- 🔒 Funciona sin internet; tus facturas no salen de tu computador.
- ✅ **Nada se guarda sin tu confirmación.** El OCR propone, tú decides.

> **Expectativa realista:** esto es un *asistente de captura*, no una automatización total. En tirillas térmicas y abreviaturas raras, el OCR fallará en algunos renglones. Lo normal es ahorrarte entre el 70 y el 80 % de la digitación y corregir el resto en la pantalla de revisión. Con el uso mejora, porque aprende tus correcciones (ver [Alias](#-cómo-aprende-el-sistema)).

---

## 🔄 Cómo funciona

```text
📱 Foto  →  🖼️ Limpieza (OpenCV)  →  🔤 OCR (Tesseract)  →  🧮 Regex
                                                              │
        📊 Excel actualizado  ←  ✅ Confirmas  ←  ✏️ Revisas y corriges
```

1. **Captura:** foto desde el celular vía interfaz web local (Streamlit).
2. **Preprocesamiento:** escala de grises, aumento de tamaño, reducción de ruido y binarización adaptativa.
3. **OCR por coordenadas:** `pytesseract.image_to_data` devuelve cada palabra con su posición; se agrupan por renglón.
4. **Parseo con Regex:** se descartan encabezados y totales (TOTAL, IVA, NIT…) y se extrae `cantidad + producto`.
5. **Emparejamiento:** cada texto se cruza con tu catálogo, primero por alias aprendidos y luego por similitud de texto (`RapidFuzz`).
6. **Revisión humana:** tabla editable con similitud y confianza del OCR por fila.
7. **Actualización:** al confirmar, se suma el stock, se registra el historial y se guardan los alias nuevos.

---

## 📁 Estructura del proyecto

```text
inventario-ocr/
├── data/
│   └── inventario.xlsx          # Hojas: Inventario, Historial, Alias
├── src/
│   ├── __init__.py
│   ├── preprocesamiento.py      # Filtros OpenCV
│   ├── parser.py                # Líneas por coordenadas + Regex
│   └── excel_manager.py         # Catálogo, fuzzy matching, alias y escritura
├── app.py                       # Interfaz Streamlit (foto + revisión)
├── requirements.txt
└── README.md
```

---

## 🛠️ Instalación

### 1. Instalar Tesseract (motor del OCR)

| Sistema | Comando / pasos |
|---|---|
| **Windows** | Descarga el instalador de [UB-Mannheim](https://github.com/UB-Mannheim/tesseract/wiki), marca el idioma **Spanish** durante la instalación y agrega `C:\Program Files\Tesseract-OCR` al `PATH`. |
| **Ubuntu/Debian** | `sudo apt install tesseract-ocr tesseract-ocr-spa` |
| **macOS** | `brew install tesseract tesseract-lang` |

Verifica con:

```bash
tesseract --version
tesseract --list-langs   # debe aparecer 'spa'
```

### 2. Entorno de Python

```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Linux / macOS

pip install -r requirements.txt
```

---

## ▶️ Uso

```bash
streamlit run app.py --server.address 0.0.0.0
```

- **Desde el PC:** abre `http://localhost:8501`.
- **Desde el celular:** conéctate al mismo Wi-Fi y abre `http://IP-DE-TU-PC:8501`.
- Si la cámara no abre (muchos navegadores móviles la exigen por HTTPS), usa **"Subir imagen"** y elige *Tomar foto* en el celular.

**Flujo de uso:**

1. Toma o sube la foto.
2. Revisa la tabla: corrige cantidades, cambia el producto con el desplegable, desmarca **Incluir** para descartar filas o agrega las que el OCR omitió.
3. Presiona **✅ Confirmar y actualizar inventario**.

> ⚠️ Cierra `inventario.xlsx` en Excel antes de confirmar; si está abierto, no se puede guardar y la app te lo avisará.

---

## 📊 Estructura del Excel

Archivo `data/inventario.xlsx` con **tres hojas** (ya incluido con datos de ejemplo):

| Hoja | Columnas |
|---|---|
| **Inventario** | `Producto` · `Stock` · `Ultima_Actualizacion` |
| **Historial** | `Fecha` · `Texto_OCR` · `Producto_Asignado` · `Cantidad_Sumada` |
| **Alias** | `Texto_OCR` · `Producto` |

Reemplaza los productos de ejemplo por tu catálogo real (nombres estándar, por ejemplo `Arroz Diana 500g`).

---

## 🧠 Cómo aprende el sistema

Cada vez que confirmas, la corrección se guarda en la hoja **Alias**. Si hoy el OCR lee `ARR DIANA 500G` y lo asignas a `Arroz Diana 500g`, la próxima vez ese emparejamiento aparece solo, con 100 % de similitud. No usa IA: es una tabla de equivalencias que crece con tu uso.

Si el emparejamiento automático es incorrecto, corrígelo en la tabla: la corrección sobrescribe lo que se guarde como alias nuevo.

---

## ⚙️ Ajustes que probablemente necesitarás

| Archivo | Qué ajustar | Cuándo |
|---|---|---|
| `parser.py` → `PATRON_INICIO` / `PATRON_FINAL` | Expresiones regulares del formato de línea | Casi siempre: cada proveedor imprime distinto |
| `parser.py` → `IGNORAR` | Palabras que descartan un renglón | Si entran encabezados o totales como productos |
| `parser.py` → `--psm 6` | Prueba `--psm 4` (columnas) o `--psm 11` (texto disperso) | Si el OCR mezcla renglones |
| `preprocesamiento.py` → `adaptiveThreshold` | Bloque (`31`) y constante (`15`); o quitarlo y usar solo gris | Si las letras salen cortadas o con mucho ruido |
| `excel_manager.py` → `umbral=70` | Similitud mínima para sugerir un producto | Si sugiere demasiado o muy poco |

> 💡 Cuidado con productos casi idénticos (`Arroz Diana 500g` vs `Arroz Diana 1kg`): se parecen mucho en texto. Por eso la revisión humana no es opcional.

---

## 📸 Consejos para mejores fotos

- **Luz uniforme**, sin que tu celular proyecte sombra sobre el papel.
- **Fondo oscuro** (mesa o cuaderno negro) para que la factura resalte.
- **Papel estirado**, sobre todo en tirillas térmicas arrugadas.
- **De frente y sin inclinar**, con la factura llenando el encuadre y el texto nítido (toca la pantalla para enfocar).

---

## 🩺 Problemas frecuentes

| Síntoma | Causa probable / solución |
|---|---|
| `TesseractNotFoundError` | Tesseract no está instalado o no está en el `PATH`. En Windows, agrega a `pytesseract.pytesseract.tesseract_cmd` la ruta completa al `.exe`. |
| Texto en español con errores raros | Falta el idioma `spa`. Revisa con `tesseract --list-langs`. |
| `PermissionError` al confirmar | `inventario.xlsx` está abierto en Excel. Ciérralo. |
| La tabla sale vacía | Los patrones Regex no coinciden con tu formato. Ajusta `parser.py`. |
| La cámara no abre en el celular | El navegador exige HTTPS. Usa "Subir imagen" → *Tomar foto*. |

---

## ⚠️ Limitaciones conocidas

- **Excel como base de datos:** sirve para un negocio pequeño, pero no maneja bien varios usuarios a la vez. Si el sistema crece, migrar a SQLite es sencillo y sigue siendo local.
- **Facturas duplicadas:** hoy no se detectan. Si escaneas la misma factura dos veces, el stock se suma doble. Revisa el `Historial` antes de reprocesar.
- **Sin corrección de perspectiva:** las fotos muy inclinadas rinden peor.

---

## 🗺️ Hoja de ruta

- [x] Pipeline base: preprocesamiento → OCR → Regex → revisión → Excel
- [x] Tabla de alias que aprende de las correcciones
- [ ] Probar con 3 a 5 facturas reales de tus proveedores y afinar los patrones Regex
- [ ] Corrección de perspectiva (detectar bordes de la factura y enderezar)
- [ ] Detección de facturas duplicadas (hash de imagen o número de factura)
- [ ] Botón para deshacer la última operación usando el `Historial`
- [ ] Migración opcional a SQLite con exportación a Excel
- [ ] `.gitignore` (`venv/`, `data/`) y facturas de ejemplo para pruebas

---

## 🧰 Tecnologías

Python · OpenCV · Tesseract OCR (`pytesseract`) · RapidFuzz · OpenPyXL · Streamlit · Pandas

> **Sobre "sin IA":** el sistema no usa modelos de IA generativa ni servicios externos. Tesseract internamente usa una red neuronal (LSTM) para reconocer caracteres, pero corre 100 % local y de forma ligera.
