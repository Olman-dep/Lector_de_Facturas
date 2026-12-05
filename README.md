# 📦 Inventario por Foto de Factura

Sistema local en Python: tomas una foto de la factura con el celular, el sistema **lee los productos y cantidades**, tú **revisas y corriges** en pantalla, y al confirmar se **actualiza el inventario en Excel**.

- 💸 Costo $0, sin suscripciones ni APIs externas.
- 🔒 Funciona sin internet; tus facturas no salen de tu computador.
- ✅ **Nada se guarda sin tu confirmación.** El OCR propone, tú decides.

> **Expectativa realista:** es un *asistente de captura*, no una automatización total. En tirillas térmicas y abreviaturas raras el OCR fallará en algunos renglones. Lo normal es ahorrarte entre el 70 y el 80 % de la digitación y corregir el resto en la pantalla de revisión. Con el uso mejora, porque aprende tus correcciones (hoja **Alias**).

---

## 🏛️ Arquitectura (hexagonal)

El núcleo (dominio + aplicación) no conoce OpenCV, Tesseract, Excel ni Streamlit. Todo lo externo entra por **puertos** (`Protocol`) y se implementa en **adaptadores**.

```text
                 ┌──────────────── ui (adaptador primario) ────────────────┐
                 │  Streamlit  ──►  casos de uso (ProcesarFactura, ...)     │
                 └──────────────────────────┬───────────────────────────────┘
                                            │
        ┌───────────────────────────────────▼───────────────────────────────┐
        │ application:  casos de uso + EmparejadorCatalogo + PUERTOS        │
        │ domain:       modelos, errores, normalizar, agrupar_en_lineas     │
        └───────▲──────────▲───────────▲──────────▲──────────▲──────────────┘
                │          │           │          │          │   (implementan puertos)
         OpenCV        Tesseract     Regex     RapidFuzz   Excel (repos + UoW)
              infrastructure (adaptadores secundarios)
```

**Regla de dependencias:** `ui → application → domain` y `infrastructure → application/domain`. Nada del núcleo importa de `infrastructure` ni de `ui`. `composicion.py` es el único lugar que ensambla las piezas concretas.

### Principios SOLID aplicados

| Principio | Dónde se ve |
|---|---|
| **S**RP | Cada clase tiene un motivo de cambio: `PreprocesadorOpenCV` (imagen), `MotorTesseract` (OCR), `ParserRegex` (interpretar renglones), `EmparejadorCatalogo` (cruce con catálogo), cada repositorio (una hoja). |
| **O**CP | Nuevos formatos de factura = nuevos patrones en `ConfigParser.patrones` sin tocar el parser. Cambiar de Excel a SQLite = nuevo adaptador, sin tocar casos de uso. |
| **L**SP | Cualquier objeto que cumpla el `Protocol` es intercambiable; las pruebas usan dobles en memoria en lugar del Excel real. |
| **I**SP | Puertos pequeños y separados: lectura (`LectorCatalogo`, `LectorInventario`) vs. escritura (`RepositorioInventario`, `RepositorioHistorial`, `RepositorioAlias`). |
| **D**IP | Los casos de uso reciben puertos por constructor; no instancian nada concreto. |

**Unidad de trabajo:** `ConfirmarEntrada` abre una `UnidadDeTrabajo`, aplica todas las líneas y hace `commit()` una sola vez. Si algo falla (producto inexistente, archivo bloqueado), **no se escribe nada**. El guardado de Excel es atómico (archivo temporal + reemplazo).

---

## 📁 Estructura del proyecto

```text
inventario-ocr/
├── app.py                          # Entrada: streamlit run app.py
├── data/inventario.xlsx            # Hojas: Inventario, Historial, Alias
├── scripts/crear_excel_ejemplo.py  # Regenera el Excel de ejemplo
├── src/inventario_ocr/
│   ├── domain/                     # Núcleo puro (sin librerías externas)
│   │   ├── models.py               # Entidades y objetos de valor
│   │   ├── errors.py               # Errores de negocio
│   │   ├── texto.py                # normalizar()
│   │   └── lineas.py               # agrupar_en_lineas() por coordenadas
│   ├── application/
│   │   ├── ports/                  # Interfaces (Protocol): imagen, ocr, parser,
│   │   │                           #   similitud, catalogo, persistencia, reloj
│   │   ├── services/emparejador.py # alias primero, luego similitud
│   │   └── use_cases/              # procesar_factura, confirmar_entrada,
│   │                               #   consultar_inventario
│   ├── infrastructure/             # Adaptadores secundarios
│   │   ├── imagen/opencv_preprocesador.py
│   │   ├── ocr/tesseract_motor.py
│   │   ├── parsing/parser_regex.py
│   │   ├── similitud/rapidfuzz_buscador.py
│   │   ├── persistencia/           # libro_excel.py, repositorios_excel.py
│   │   ├── config.py               # Configuración por variables de entorno
│   │   └── reloj.py
│   ├── ui/                         # Adaptador primario
│   │   ├── streamlit_app.py
│   │   └── conversion.py           # filas de tabla -> objetos del dominio
│   └── composicion.py              # Raíz de composición (inyección de dependencias)
├── tests/
│   ├── unit/                       # Dominio, parser, casos de uso (con dobles)
│   └── integration/                # Excel real y pipeline OCR completo
├── pyproject.toml · requirements.txt · requirements-dev.txt · .gitignore
└── README.md
```

---

## 🔄 Cómo funciona

```text
📱 Foto → 🖼️ Limpieza (OpenCV) → 🔤 OCR (Tesseract) → 📏 Renglones por coordenadas → 🧮 Regex
                                                                                      │
      📊 Excel actualizado ← ✅ Confirmas ← ✏️ Revisas y corriges ← 🔗 Cruce con catálogo
```

1. **Preprocesamiento:** escala de grises, aumento de tamaño (con tope), reducción de ruido y binarización adaptativa.
2. **OCR por coordenadas:** `image_to_data` devuelve cada palabra con su posición; se agrupan por renglón.
3. **Parseo con Regex:** se descartan encabezados y totales (TOTAL, IVA, NIT…) y se extrae `cantidad + producto`.
4. **Emparejamiento:** primero alias aprendidos, luego similitud de texto (`RapidFuzz`) con umbral.
5. **Revisión humana:** tabla editable con similitud y confianza del OCR por fila.
6. **Actualización:** al confirmar se suma el stock, se registra el historial y se guardan alias nuevos.

---

## 🛠️ Instalación

Requiere **Python 3.10+**.

### 1. Instalar Tesseract (motor del OCR)

| Sistema | Comando / pasos |
|---|---|
| **Windows** | Instalador de [UB-Mannheim](https://github.com/UB-Mannheim/tesseract/wiki), marca el idioma **Spanish** y agrega `C:\Program Files\Tesseract-OCR` al `PATH` (o define `TESSERACT_CMD`). |
| **Ubuntu/Debian** | `sudo apt install tesseract-ocr tesseract-ocr-spa` |
| **macOS** | `brew install tesseract tesseract-lang` |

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

- **Desde el PC:** `http://localhost:8501`.
- **Desde el celular:** mismo Wi-Fi y `http://IP-DE-TU-PC:8501`.
- Si la cámara no abre (muchos navegadores móviles exigen HTTPS), usa **"Subir imagen"** y elige *Tomar foto*.

**Flujo:** sube o toma la foto → revisa la tabla (corrige cantidades, cambia el producto con el desplegable, desmarca **Incluir** o agrega filas con `+`) → **✅ Confirmar y actualizar inventario**. La pestaña **Inventario actual** muestra el stock.

> ⚠️ Cierra `inventario.xlsx` en Excel antes de confirmar; si está abierto, la app te avisará y no guardará nada.

### Variables de entorno (opcionales)

| Variable | Por defecto | Uso |
|---|---|---|
| `INVENTARIO_EXCEL` | `data/inventario.xlsx` | Ruta del Excel |
| `OCR_IDIOMA` | `spa` | Idioma de Tesseract |
| `OCR_PSM` | `6` | Modo de segmentación (`4` columnas, `11` texto disperso) |
| `TESSERACT_CMD` | — | Ruta completa al ejecutable (Windows) |
| `UMBRAL_SIMILITUD` | `70` | Similitud mínima para sugerir un producto |

---

## 🧪 Pruebas

```bash
pip install -r requirements-dev.txt
pytest
```

Las pruebas unitarias usan dobles en memoria (sin Excel ni Tesseract). La de extremo a extremo se omite sola si Tesseract no está instalado.

---

## 📊 Estructura del Excel

| Hoja | Columnas |
|---|---|
| **Inventario** | `Producto` · `Stock` · `Ultima_Actualizacion` |
| **Historial** | `Fecha` · `Texto_OCR` · `Producto_Asignado` · `Cantidad_Sumada` |
| **Alias** | `Texto_OCR` · `Producto` |

Reemplaza los productos de ejemplo por tu catálogo real (nombres estándar, p. ej. `Arroz Diana 500g`). Para regenerar el ejemplo: `python scripts/crear_excel_ejemplo.py`.

---

## 🧠 Cómo aprende el sistema

Cada vez que confirmas, la corrección se guarda en la hoja **Alias** (comparada sin tildes, mayúsculas ni signos). Si hoy el OCR lee `ARR DIANA 500G` y lo asignas a `Arroz Diana 500g`, la próxima vez aparece solo, con 100 % de similitud. Si corriges un alias, el nuevo valor lo sobrescribe. Las filas agregadas a mano no crean alias.

---

## ⚙️ Ajustes que probablemente necesitarás

| Dónde | Qué ajustar | Cuándo |
|---|---|---|
| `infrastructure/parsing/parser_regex.py` → `PATRON_INICIO` / `PATRON_FINAL` (o pasar tus propios `patrones` a `ConfigParser`) | Formato de línea; deben tener los grupos `cantidad` y `producto` | Casi siempre: cada proveedor imprime distinto |
| mismo archivo → `IGNORAR`, `cantidad_maxima` | Palabras que descartan un renglón; tope de cantidad | Si entran encabezados o totales |
| `OCR_PSM` | `4` o `11` | Si el OCR mezcla renglones |
| `infrastructure/imagen/opencv_preprocesador.py` → `ConfigPreprocesamiento` | `bloque`, `constante`, `binarizar=False` | Letras cortadas o mucho ruido |
| `UMBRAL_SIMILITUD` | Valor 0-100 | Si sugiere demasiado o muy poco |

> 💡 Cuidado con productos casi idénticos (`Arroz Diana 500g` vs `1kg`): se parecen mucho en texto. Por eso la revisión humana no es opcional.

---

## 📸 Consejos para mejores fotos

- **Luz uniforme**, sin sombra de tu celular sobre el papel.
- **Fondo oscuro** para que la factura resalte.
- **Papel estirado**, sobre todo en tirillas térmicas.
- **De frente y sin inclinar**, llenando el encuadre y con el texto nítido.

---

## 🩺 Problemas frecuentes

| Síntoma | Causa probable / solución |
|---|---|
| "Tesseract no está instalado…" | Falta Tesseract o el `PATH`. En Windows define `TESSERACT_CMD`. |
| "Tesseract falló… idioma" | Falta el idioma `spa`. Revisa `tesseract --list-langs` o usa `OCR_IDIOMA=eng`. |
| "Cierra el archivo en Excel…" | `inventario.xlsx` está abierto. Ciérralo y confirma de nuevo (no se guardó nada). |
| La tabla sale vacía | Los patrones Regex no coinciden con tu formato. Ajusta `parser_regex.py`. |
| La cámara no abre en el celular | El navegador exige HTTPS. Usa "Subir imagen" → *Tomar foto*. |

---

## ⚠️ Limitaciones conocidas

- **Excel como base de datos:** sirve para un negocio pequeño, no para varios usuarios simultáneos. Migrar a SQLite solo requiere nuevos adaptadores de persistencia (los puertos ya existen).
- **Facturas duplicadas:** no se detectan; escanear dos veces suma doble. Revisa `Historial` antes de reprocesar.
- **Sin corrección de perspectiva:** las fotos muy inclinadas rinden peor.

---

## 🗺️ Hoja de ruta

- [x] Pipeline base: preprocesamiento → OCR → Regex → revisión → Excel
- [x] Tabla de alias que aprende de las correcciones
- [x] Arquitectura hexagonal, SOLID y pruebas automatizadas
- [ ] Probar con 3 a 5 facturas reales de tus proveedores y afinar los patrones Regex
- [ ] Corrección de perspectiva (detectar bordes y enderezar) → nuevo adaptador de `PreprocesadorImagen`
- [ ] Detección de facturas duplicadas (hash de imagen o número de factura)
- [ ] Botón para deshacer la última operación usando `Historial`
- [ ] Adaptadores SQLite con exportación a Excel

---

## 🧰 Tecnologías

Python · OpenCV · Tesseract OCR (`pytesseract`) · RapidFuzz · OpenPyXL · Streamlit · Pandas · Pytest

> **Sobre "sin IA":** no usa modelos de IA generativa ni servicios externos. Tesseract internamente usa una red neuronal (LSTM) para reconocer caracteres, pero corre 100 % local.
