# 📦 Inventario OCR — Gestión de inventario mediante facturas

Sistema local desarrollado en Python para digitalizar facturas físicas y automatizar la actualización de inventarios en Excel mediante reconocimiento óptico de caracteres (OCR).

El sistema permite capturar una fotografía de una factura, extraer automáticamente los productos y sus cantidades, revisar y corregir los resultados desde una interfaz web y actualizar el inventario únicamente después de la confirmación del usuario.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Architecture](https://img.shields.io/badge/Architecture-Hexagonal-informational)
![OCR](https://img.shields.io/badge/OCR-Tesseract-orange)
![Testing](https://img.shields.io/badge/Testing-Pytest-green)
![Cost](https://img.shields.io/badge/Cost-100%25%20Local-success)

---

## ✨ Características principales

- **Procesamiento local:** no requiere APIs externas, servicios en la nube ni suscripciones.
- **Reconocimiento OCR:** extracción de texto mediante Tesseract y procesamiento de imágenes con OpenCV.
- **Identificación de productos:** búsqueda mediante coincidencias exactas y similitud difusa con RapidFuzz.
- **Revisión humana:** permite modificar productos, cantidades y registros antes de actualizar el inventario.
- **Aprendizaje incremental:** registra alias de productos para mejorar futuras identificaciones.
- **Control de inventario:** actualiza existencias y registra el historial de movimientos.
- **Persistencia segura:** escritura atómica mediante archivos temporales y reemplazo del libro Excel.
- **Arquitectura desacoplada:** implementación basada en arquitectura hexagonal, principios SOLID e inyección de dependencias.

> **Importante:** el sistema funciona como un asistente de captura, no como un proceso de automatización completamente autónomo. Los resultados del OCR siempre deben revisarse antes de confirmar una operación.

## 📑 Tabla de contenido

1. [Flujo de funcionamiento](#-flujo-de-funcionamiento)
2. [Demostración del proceso](#-uso-del-sistema)
3. [Requisitos e instalación](#-requisitos-e-instalación)
4. [Arquitectura del proyecto](#-arquitectura-del-proyecto)
5. [Estructura de directorios](#-estructura-de-directorios)
6. [Persistencia y estructura de Excel](#-persistencia-y-estructura-de-excel)
7. [Configuración](#-configuración)
8. [Pruebas](#-pruebas)
9. [Limitaciones conocidas](#-limitaciones-conocidas)
10. [Hoja de ruta](#-hoja-de-ruta)
11. [Tecnologías utilizadas](#-tecnologías-utilizadas)

---

## 🔄 Flujo de funcionamiento

El procesamiento de una factura se divide en varias etapas independientes:

```text
       📱 Fotografía de la factura
                  │
                  ▼
       🖼️ Preprocesamiento (OpenCV)
                  │
                  ▼
        🔤 Reconocimiento OCR
             (Tesseract)
                  │
                  ▼
       🧮 Extracción de información
          (Regex + RapidFuzz)
                  │
                  ▼
          ✏️ Revisión del usuario
                  │
                  ▼
          ✅ Confirmación manual
                  │
                  ▼
         📊 Actualización de Excel
                  │
                  ▼
       📚 Historial + Alias aprendidos
```

### Etapas del procesamiento

| Etapa | Descripción | Tecnología |
|---|---|---|
| 1. Captura | Recepción de la fotografía de la factura. | Streamlit |
| 2. Preprocesamiento | Escala de grises, reescalado, reducción de ruido y binarización adaptativa. | OpenCV |
| 3. Reconocimiento | Extracción de palabras, texto y coordenadas espaciales. | Tesseract |
| 4. Parsing | Agrupación por renglones y extracción de cantidades y descripciones mediante expresiones regulares. | Regex |
| 5. Identificación | Comparación contra el catálogo y los alias existentes. | RapidFuzz |
| 6. Validación | Revisión y corrección de los productos detectados. | Streamlit |
| 7. Persistencia | Actualización de existencias, registro de movimientos y almacenamiento de alias. | OpenPyXL |

---

## 🖥️ Uso del sistema

### 1. Capturar una factura

El usuario puede cargar una imagen desde el equipo o tomar una fotografía directamente desde el celular.

### 2. Procesar la información

El motor OCR analiza la imagen y genera una propuesta de productos, cantidades y coincidencias con el catálogo existente.

### 3. Revisar y corregir

Desde la interfaz se puede:

- Modificar las cantidades detectadas.
- Seleccionar otro producto del catálogo.
- Excluir registros incorrectos.
- Agregar productos manualmente.
- Corregir las coincidencias sugeridas.

### 4. Confirmar la operación

Al seleccionar **Confirmar y actualizar inventario**, el sistema registra los movimientos aprobados y actualiza el archivo Excel.

### 5. Consultar el inventario

La pestaña Inventario actual permite consultar las existencias después de cada operación.

> ⚠️ Antes de confirmar, cierra `inventario.xlsx` si está abierto en Excel para evitar bloqueos del archivo.

---

## 🛠️ Requisitos e instalación

### Requisitos previos

- Python 3.10 o superior.
- Tesseract OCR.
- Idioma español (`spa`) instalado en Tesseract.
- Git (opcional).

### 1. Instalar Tesseract OCR

| Sistema operativo | Instalación |
|---|---|
| Windows | [Instalador UB-Mannheim](https://github.com/UB-Mannheim/tesseract/wiki). Seleccionar el paquete de idioma Spanish. |
| Ubuntu / Debian | `sudo apt install tesseract-ocr tesseract-ocr-spa` |
| macOS | `brew install tesseract tesseract-lang` |

Verificar la instalación:

```bash
tesseract --version
tesseract --list-langs
```

La lista de idiomas debe incluir `spa`.

### 2. Clonar el repositorio

```bash
git clone <URL_DEL_REPOSITORIO>
cd inventario-ocr
```

### 3. Crear el entorno virtual

```bash
python -m venv venv
```

Activar el entorno:

**Windows:**

```powershell
venv\Scripts\activate
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### 4. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 5. Ejecutar la aplicación

```bash
streamlit run app.py
```

La aplicación estará disponible en:

```text
http://localhost:8501
```

### Acceso desde el celular

1. Conecta el celular y el computador a la misma red Wi-Fi.
2. Identifica la dirección IP local del computador.
3. Ejecuta Streamlit con:

```bash
streamlit run app.py --server.address 0.0.0.0
```

4. Abre desde el celular:

```text
http://IP-DE-TU-PC:8501
```

Si el navegador no permite acceder directamente a la cámara por no utilizar HTTPS, usa la opción de cargar imagen y selecciona tomar fotografía.

---

## 🏛️ Arquitectura del proyecto

El sistema implementa **Arquitectura Hexagonal (Ports & Adapters)**, separando las reglas de negocio de los detalles técnicos de infraestructura.

El objetivo es mantener un núcleo independiente de frameworks, motores OCR y mecanismos de persistencia.

### Diagrama de arquitectura

```text
┌───────────────────────────────────────────────┐
│               ADAPTADOR PRIMARIO              │
│                                               │
│                 Streamlit UI                 │
└──────────────────────┬────────────────────────┘
                       │
                       ▼
┌───────────────────────────────────────────────┐
│                  APPLICATION                  │
│                                               │
│              Casos de uso                    │
│                                               │
│  ProcesarFactura · ConfirmarFactura           │
│  CorregirFactura · ConsultarInventario        │
│                                               │
│               Ports / Protocol                │
└──────────────────────┬────────────────────────┘
                       │
                       ▼
┌───────────────────────────────────────────────┐
│                    DOMAIN                     │
│                                               │
│  Factura · Producto · Inventario              │
│  Value Objects · Servicios · Errores          │
│                                               │
│          Reglas de negocio independientes     │
└──────────────────────▲────────────────────────┘
                       │
                       │ Implementación de puertos
                       │
┌──────────────────────┴────────────────────────┐
│              INFRASTRUCTURE                   │
│                                               │
│  OpenCV · Tesseract · Regex · RapidFuzz       │
│  Excel Repositories · Unit of Work            │
│                                               │
└───────────────────────────────────────────────┘

              Composition Root
          (Inyección de dependencias)
```

### Responsabilidades por capa

**Domain**

Contiene las entidades, objetos de valor, reglas de negocio y excepciones del sistema. No depende de frameworks externos.

**Application**

Orquesta los casos de uso y define los contratos (Protocol) necesarios para interactuar con la infraestructura.

**Infrastructure**

Implementa los adaptadores concretos para procesamiento de imágenes, OCR, identificación de productos y persistencia en Excel.

**UI**

Proporciona la interfaz web mediante Streamlit y transforma las interacciones del usuario en operaciones de aplicación.

**Composition Root**

Centraliza la construcción de dependencias y conecta los casos de uso con sus implementaciones concretas.

### Principios SOLID aplicados

| Principio | Aplicación |
|---|---|
| SRP | Separación de responsabilidades entre preprocesamiento, OCR, parsing y persistencia. |
| OCP | Posibilidad de incorporar nuevos patrones de facturas y adaptadores sin modificar el núcleo. |
| LSP | Implementaciones intercambiables de los contratos definidos mediante Protocol. |
| ISP | Interfaces segregadas según las operaciones de lectura y escritura. |
| DIP | Los casos de uso dependen de abstracciones, no de implementaciones concretas. |

---

## 📁 Estructura de directorios

```text
inventario-ocr/
│
├── app.py
│
├── data/
│   └── inventario.xlsx
│
├── scripts/
│   └── crear_excel_ejemplo.py
│
├── src/
│   └── inventario_ocr/
│       │
│       ├── domain/
│       │   ├── __init__.py
│       │   ├── factura.py
│       │   ├── producto.py
│       │   ├── inventario.py
│       │   ├── valores.py
│       │   ├── servicios.py
│       │   └── errors.py
│       │
│       ├── application/
│       │   ├── ports/
│       │   └── use_cases/
│       │
│       ├── infrastructure/
│       │   ├── imagen/
│       │   ├── ocr/
│       │   ├── parsing/
│       │   ├── similitud/
│       │   ├── persistencia/
│       │   └── config.py
│       │
│       ├── ui/
│       │   ├── streamlit_app.py
│       │   └── conversion.py
│       │
│       └── composicion.py
│
├── tests/
│   ├── unit/
│   └── integration/
│
├── pyproject.toml
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

---

## 📊 Persistencia y estructura de Excel

La persistencia inicial utiliza un libro Excel local como almacenamiento de información.

El archivo `data/inventario.xlsx` contiene tres hojas:

| Hoja | Columnas | Propósito |
|---|---|---|
| Inventario | Producto, Stock, Ultima_Actualizacion | Catálogo maestro y existencias. |
| Historial | Fecha, Texto_OCR, Producto_Asignado, Cantidad_Sumada | Auditoría de movimientos confirmados. |
| Alias | Texto_OCR, Producto | Asociación entre lecturas OCR y productos reales. |

### Aprendizaje incremental mediante Alias

El sistema utiliza las correcciones confirmadas para mejorar futuras identificaciones.

Ejemplo:

| Texto detectado | Producto asignado |
|---|---|
| ARR DIANA 500G | Arroz Diana 500g |
| ACEIT OLI 1L | Aceite de Oliva 1L |
| LECHE ENT 1L | Leche Entera 1L |

Cuando una lectura coincide exactamente con un alias aprendido, el sistema puede asociarla directamente al producto correspondiente.

Si no existe una coincidencia exacta, utiliza RapidFuzz para calcular la similitud respecto al catálogo.

Las correcciones realizadas durante la revisión pueden alimentar el diccionario de alias después de confirmar la operación.

**Importante:** los productos agregados manualmente no generan alias automáticamente.

---

## ⚙️ Configuración

El sistema permite ajustar diferentes parámetros mediante variables de entorno.

| Variable | Valor predeterminado | Descripción |
|---|---|---|
| `INVENTARIO_EXCEL` | `data/inventario.xlsx` | Ubicación del archivo de inventario. |
| `OCR_IDIOMA` | `spa` | Idioma del reconocimiento OCR. |
| `OCR_PSM` | `6` | Modo de segmentación de Tesseract. |
| `TESSERACT_CMD` | PATH del sistema | Ruta al ejecutable de Tesseract. |
| `UMBRAL_SIMILITUD` | `70` | Porcentaje mínimo para sugerir coincidencias. |

### Ajustes según el proveedor

| Necesidad | Archivo |
|---|---|
| Adaptar patrones de extracción de productos. | `infrastructure/parsing/parser_regex.py` |
| Excluir encabezados, subtotales y datos irrelevantes. | `infrastructure/parsing/parser_regex.py` |
| Ajustar procesamiento y limpieza de imágenes. | `infrastructure/imagen/opencv_preprocesador.py` |
| Modificar el umbral de coincidencia. | Configuración del sistema. |

> ⚠️ Productos con presentaciones similares, como Arroz Diana de 500 g y 1 kg, requieren especial atención durante la validación.

---

## 🧪 Pruebas

El proyecto contempla pruebas unitarias y de integración para validar las reglas de negocio y el comportamiento de los adaptadores.

Instalar las dependencias de desarrollo:

```bash
pip install -r requirements-dev.txt
```

Ejecutar la suite:

```bash
pytest
```

### Tipos de pruebas

| Tipo | Objetivo |
|---|---|
| Unitarias | Validar entidades, objetos de valor, servicios y casos de uso. |
| Integración | Comprobar el funcionamiento de los repositorios y el libro Excel. |
| Pipeline OCR | Validar el procesamiento de imágenes y la extracción de información. |

Las pruebas unitarias utilizan dobles en memoria para evitar depender de archivos físicos. Las pruebas de integración que requieren Tesseract pueden omitirse cuando el motor no está instalado en el entorno.

---

## ⚠️ Limitaciones conocidas

- **Calidad de imagen:** fotografías borrosas, inclinadas o con sombras pueden reducir la precisión del OCR.
- **Formatos de proveedores:** las facturas presentan estructuras diferentes y pueden requerir patrones específicos de extracción.
- **Abreviaturas:** algunos nombres comerciales pueden generar coincidencias incorrectas.
- **Presentaciones similares:** productos con nombres parecidos y diferentes unidades necesitan validación humana.
- **Concurrencia:** Excel está pensado para operación local de un usuario. Para varios usuarios simultáneos se recomienda migrar la persistencia a SQLite u otra base de datos.
- **Acceso desde móviles:** algunos navegadores restringen el acceso directo a la cámara en conexiones HTTP locales.

### Recomendaciones para fotografiar facturas

- Utilizar iluminación uniforme.
- Evitar sombras sobre el papel.
- Mantener la factura completamente extendida.
- Tomar fotografías de frente.
- Procurar que el texto tenga suficiente nitidez y contraste.

---

## 🗺️ Hoja de ruta

### Implementado

- [x] Pipeline de procesamiento OpenCV → Tesseract → Regex → RapidFuzz.
- [x] Interfaz de revisión y confirmación mediante Streamlit.
- [x] Actualización del inventario en Excel.
- [x] Registro de historial de movimientos.
- [x] Aprendizaje incremental mediante alias.
- [x] Separación del dominio en módulos independientes.
- [x] Arquitectura hexagonal con contratos e inyección de dependencias.
- [x] Persistencia atómica mediante archivo temporal y reemplazo.

### En desarrollo / pendiente

- [ ] Calibrar patrones Regex con 3–5 formatos reales de proveedores.
- [ ] Persistir la huella de `FotoFactura` para detectar facturas duplicadas.
- [ ] Implementar deshacer la última operación y corrección de movimientos.
- [ ] Incorporar detección de bordes y corrección de perspectiva con OpenCV.
- [ ] Implementar adaptadores de persistencia SQLite.
- [ ] Incorporar exportación periódica de información a Excel.

---

## 🧰 Tecnologías utilizadas

| Categoría | Tecnologías |
|---|---|
| Lenguaje | Python 3.10+ |
| Interfaz | Streamlit |
| Procesamiento de imágenes | OpenCV |
| Reconocimiento OCR | Tesseract OCR, Pytesseract |
| Extracción de información | Expresiones regulares (Regex) |
| Similitud de texto | RapidFuzz |
| Persistencia | OpenPyXL, Excel |
| Manipulación de datos | Pandas |
| Arquitectura | Hexagonal (Ports & Adapters) |
| Pruebas | Pytest |

### Nota sobre inteligencia artificial

Este proyecto no utiliza modelos generativos, LLMs, servicios de visión artificial en la nube ni APIs externas.

El reconocimiento de caracteres se realiza localmente mediante Tesseract OCR, que utiliza modelos de reconocimiento basados en redes neuronales LSTM tradicionales.

El procesamiento funciona en CPU y no requiere conexión a internet una vez instaladas las dependencias.

---

## 🎯 Objetivo del proyecto

Desarrollar una herramienta práctica que reduzca el trabajo manual asociado al registro de facturas y la actualización de inventarios, manteniendo la trazabilidad de las operaciones y el control humano sobre cada modificación.

El proyecto también busca aplicar principios de ingeniería de software como arquitectura hexagonal, separación de responsabilidades, inversión de dependencias, pruebas automatizadas y persistencia segura en una solución de uso real.