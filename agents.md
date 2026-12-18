# AGENTS.md

Guía para cualquier agente de IA (o persona) que trabaje en este repositorio. Léela completa antes de escribir código. El detalle funcional está en `SPEC.md`.

## Qué es este proyecto

`inventario_ocr`: aplicación que actualiza un inventario a partir de **fotos de facturas**. Se lee la foto con OCR, se interpretan los renglones, se sugiere a qué producto corresponde cada uno, la persona revisa y corrige, y al confirmar se mueve el inventario. También se puede sumar o restar a mano y corregir facturas ya confirmadas desde un historial.

## Arquitectura: hexagonal (puertos y adaptadores)

```
inventario_ocr/
├── domain/            # Negocio puro. No importa nada de las otras capas ni de librerías externas.
├── application/       # Casos de uso + puertos (interfaces) + objetos de intercambio.
├── infrastructure/    # Adaptadores secundarios: OCR, parser, emparejador, base de datos, configuración.
├── ui/                # Adaptador primario: Streamlit. Solo habla con los casos de uso.
└── composicion.py     # Único lugar donde se conectan adaptadores con casos de uso.
```

### Regla de dependencias (no negociable)

```
ui ──► application ──► domain
infrastructure ──► application (implementa puertos) ──► domain
```

- `domain` no importa de `application`, `infrastructure`, `ui`, ni de Streamlit, pandas, ORMs, librerías de OCR o de imágenes.
- `application` no importa de `infrastructure` ni de `ui`.
- `ui` no importa de `infrastructure`. Obtiene los casos de uso a través del `Contenedor` de `composicion.py`.
- Los puertos son **clases abstractas (`ABC`) con `@abstractmethod`** y viven en `application/puertos.py` (no en el domain). Cada adaptador de `infrastructure` **hereda explícitamente** del puerto que implementa (`class TesseractLector(LectorOcr)`).
- Los errores de librerías externas se traducen a `ErrorDominio` (o subclase) dentro del adaptador. La UI solo captura `ErrorDominio`.

## Estado actual

| Capa | Estado |
|---|---|
| `domain/` | **Hecho** y probado manualmente. |
| `application/puertos.py` y `application/intercambio.py` | **Hecho** (contratos `ABC` y objetos de intercambio). Las firmas dependen de las del domain; verificar al escribir los casos de uso. |
| `application/` (casos de uso) | Pendiente. |
| `infrastructure/` | Pendiente. |
| `ui/` | Existe una versión previa con nombres antiguos; hay que adaptarla al domain nuevo (ver `SPEC.md`, sección Interfaz). |
| `composicion.py` | Pendiente de adaptar (`Contenedor`, `construir_contenedor(Configuracion)`). |

## Domain: glosario (usar estos nombres, no inventar sinónimos)

| Concepto | Clase | Archivo |
|---|---|---|
| Foto subida | `FotoFactura` (con `.huella`) | `factura.py` |
| Factura procesada | `Factura`, `EstadoFactura` (pendiente, confirmada, corregida) | `factura.py` |
| Renglón de factura | `LineaFactura` | `factura.py` |
| Producto del catálogo | `Producto` | `producto.py` |
| Forma aprendida de escribir un producto | `AliasProducto` | `producto.py` |
| Producto que el sistema cree que corresponde | `SugerenciaDeProducto` | `producto.py` |
| Cambio de stock | `MovimientoInventario`, `OrigenMovimiento` | `inventario.py` |
| Cuánto hay hoy de un producto | `Existencia` | `inventario.py` |
| Valores validados | `Cantidad`, `Similitud`, `ConfianzaLectura` | `valores.py` |
| Reglas que cruzan conceptos | `movimientos_por_correccion`, `exigir_existencia_suficiente`, `variacion_neta_por_producto` | `servicios.py` |
| Errores | `ErrorDominio` y subclases | `errors.py` |

Términos prohibidos por ambiguos: "entrada" (¿factura o ingreso de stock?), "stock" como campo guardado, "item". Usa `Factura`, `Existencia`, `MovimientoInventario`.

## Application: glosario

| Concepto | Nombre | Archivo |
|---|---|---|
| Renglón tal como lo devuelve el OCR | `LineaLeida` | `intercambio.py` |
| Renglón con descripción y cantidad separadas | `LineaInterpretada` | `intercambio.py` |
| Resultado de procesar una foto (no persistido) | `PropuestaFactura` (foto, líneas, catálogo) | `intercambio.py` |
| Variación manual solicitada | `AjusteSolicitado` | `intercambio.py` |
| Resultados de casos de uso | `ResumenConfirmacion`, `ResumenCorreccion`, `ResumenAjuste`, `InventarioConsultado` | `intercambio.py` |
| Contratos con infraestructura | `LectorOcr`, `ParserFactura`, `EmparejadorProductos`, `RepositorioFacturas`, `RepositorioProductos`, `RepositorioMovimientos`, `UnidadDeTrabajo` | `puertos.py` |
| Fábrica de transacciones | `FabricaUnidadDeTrabajo` (`Callable[[], UnidadDeTrabajo]`) | `puertos.py` |

Convenciones de los puertos:
- `UnidadDeTrabajo` es un context manager con `.facturas`, `.productos` y `.movimientos`. Se usa `with fabrica() as uow: ...; uow.confirmar()`. Salir del bloque sin llamar a `confirmar()` (o con excepción) revierte todo.
- `RepositorioFacturas.guardar(factura)` devuelve la factura con su id asignado.
- Todos los casos de uso (incluidos los de solo lectura) reciben una `FabricaUnidadDeTrabajo`, no repositorios sueltos.

## Reglas de negocio que no se rompen

1. **La existencia no se guarda: es la suma de `MovimientoInventario`.** Nunca se edita un número directamente.
2. **Lo leído nunca se sobrescribe.** En `LineaFactura`, `texto_leido`, `descripcion` y `cantidad_leida` quedan intactos; la persona solo cambia `producto`, `cantidad` e `incluida`.
3. **Solo mueven inventario** las líneas con `mueve_inventario == True` (incluida, con producto y cantidad > 0).
4. **Corregir una factura** genera únicamente la diferencia (`movimientos_por_correccion`) con origen `CORRECCION_FACTURA`. No se borran movimientos antiguos.
5. **La existencia no puede quedar negativa.** Se valida con `exigir_existencia_suficiente` antes de guardar cualquier movimiento (ajustes manuales y correcciones incluidos).
6. **Corregir y ajustar son atómicos:** se guarda todo o nada, usando `UnidadDeTrabajo`.
7. **Aprendizaje de alias:** si la persona cambia el producto sugerido, `LineaFactura.alias_nuevo()` devuelve el alias que el caso de uso debe guardar.
8. Una `Factura` pendiente solo puede confirmarse; una confirmada o corregida solo puede corregirse (`EstadoFacturaInvalido` en otro caso).

## Convenciones de código

- Python 3.11+, `from __future__ import annotations` en cada módulo.
- Nombres en **español**, claros y completos (`registrada_el`, no `ts`; `variacion`, no `delta`). Excepciones: términos técnicos estándar.
- Value objects y movimientos: `@dataclass(frozen=True, slots=True)`. Entidades mutables: `@dataclass(slots=True)`.
- Un archivo por concepto de negocio en el domain. No crear `utils.py` ni `helpers.py`.
- Crear líneas de lectura con `LineaFactura.desde_lectura(...)`. Con el constructor directo `producto` y `cantidad` quedan sin valor y la línea no mueve inventario.
- Los casos de uso son clases con un método `ejecutar(...)`, reciben sus puertos (o la `FabricaUnidadDeTrabajo`) por constructor y devuelven objetos de intercambio simples (no entidades de infraestructura).
- Los puertos son `ABC`; los fakes en memoria y los adaptadores reales heredan de ellos.
- Tipos explícitos en firmas públicas. Sin `Any` salvo en bordes con librerías sin tipos.
- Sin comentarios que repitan el código; comentarios solo para explicar el porqué.

## Cómo trabajar aquí

- Antes de agregar algo, ubica en qué capa vive. Si dudas, pregunta qué dependería de qué.
- No muevas lógica de negocio a la UI ni a los adaptadores. Si una regla aparece fuera del domain, es una señal para moverla.
- Cada caso de uso se prueba con adaptadores en memoria (fakes) de los puertos; el domain se prueba sin ningún fake.
- Si cambias nombres o reglas del domain, actualiza este archivo y `SPEC.md` en el mismo cambio.
- Si una decisión de `SPEC.md` (sección Decisiones abiertas) condiciona tu trabajo, pregunta antes de asumirla.

## Orden sugerido de trabajo

1. ~~`application/puertos.py` y objetos de intercambio (`LineaLeida`, resúmenes).~~ **Hecho.**
2. Casos de uso con fakes en memoria y sus pruebas.
3. Adaptadores de infraestructura (persistencia, OCR, parser, emparejador, configuración).
4. `composicion.py`.
5. Adaptar `ui/` a los casos de uso nuevos.