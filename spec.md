# SPEC.md: Inventario por foto de factura

Especificación funcional y de diseño. Para reglas de arquitectura y convenciones ver `AGENTS.md`.

## 1. Objetivo

Reducir la captura manual de inventario: la persona toma o sube una foto de una factura, el sistema propone los renglones y a qué producto corresponde cada uno, la persona corrige lo necesario y confirma. El inventario se actualiza y la foto queda en un historial donde se puede corregir después.

## 2. Alcance

**Incluye**
- Subir una imagen (jpg, jpeg, png) o tomarla con la cámara del navegador.
- Lectura de texto con OCR y separación de descripción y cantidad por renglón.
- Sugerencia de producto por similitud contra el catálogo y alias aprendidos.
- Revisión y corrección antes de confirmar.
- Vista de inventario con suma y resta directa.
- Historial de facturas con foto y corrección posterior.

**No incluye (por ahora)**
- Proveedor, número y fecha de la factura, precios y totales.
- Usuarios, roles y autenticación.
- Alta y edición de productos del catálogo desde la UI (ver Decisiones abiertas).
- Reportes y exportaciones.

## 3. Flujo principal

```
Foto ─► OCR ─► líneas leídas ─► parser (descripción + cantidad)
     ─► emparejador (sugerencia de producto) ─► Factura PENDIENTE
     ─► la persona revisa y corrige ─► confirma
     ─► Factura CONFIRMADA + movimientos de inventario + alias aprendidos
```

Corrección posterior:

```
Historial ─► elige factura ─► edita líneas ─► guarda
          ─► Factura CORREGIDA + movimientos de corrección (solo la diferencia)
```

## 4. Modelo de dominio (resumen)

Detalle en `inventario_ocr/domain/`.

- **FotoFactura:** bytes de la imagen; `huella` (sha256) para detectar repetidas.
- **Factura:** `id`, `registrada_el`, `foto`, `lineas`, `estado`. Transiciones: `PENDIENTE → CONFIRMADA → CORREGIDA` (se puede corregir varias veces).
- **LineaFactura:**
  - Lo leído, que no se modifica: `texto_leido`, `confianza_lectura`, `descripcion`, `cantidad_leida`, `sugerencia`.
  - Lo confirmado, que edita la persona: `producto`, `cantidad`, `incluida`.
- **SugerenciaDeProducto:** `producto` (o ninguno) y `similitud` (0-100).
- **Producto / AliasProducto:** catálogo y alias aprendidos.
- **MovimientoInventario:** `producto`, `variacion` (+/-), `origen` (`FACTURA`, `AJUSTE_MANUAL`, `CORRECCION_FACTURA`), `fecha`, `factura_id` opcional.
- **Existencia:** `producto`, `cantidad`, `ultimo_movimiento`. Se calcula a partir de los movimientos.

### Reglas

| # | Regla |
|---|---|
| R1 | La existencia es la suma de movimientos; no se almacena ni se edita directamente. |
| R2 | Una línea mueve inventario solo si está incluida, tiene producto y su cantidad es mayor que 0. |
| R3 | Una factura confirmada agrupa sus líneas por producto y genera un movimiento `FACTURA` por producto. |
| R4 | Corregir genera solo la diferencia entre el efecto anterior y el nuevo, con origen `CORRECCION_FACTURA`. |
| R5 | Ningún movimiento (ajuste o corrección) puede dejar una existencia negativa; si ocurre, se rechaza todo con `ExistenciaInsuficiente`. |
| R6 | Si la persona cambia el producto sugerido de una línea, se guarda un alias nuevo (texto de la descripción → producto elegido). |
| R7 | Confirmar y corregir son atómicos: movimientos, alias y factura se guardan juntos o no se guarda nada. |
| R8 | No se permite confirmar una foto cuya huella ya pertenece a una factura confirmada (`FacturaDuplicada`). *Propuesta, ver Decisiones abiertas.* |
| R9 | Una factura solo se confirma desde `PENDIENTE` y solo se corrige desde `CONFIRMADA` o `CORREGIDA`. |

## 5. Casos de uso (capa application)

Todos reciben una `FabricaUnidadDeTrabajo` (y, si lo necesitan, otros puertos) por constructor y exponen `ejecutar(...)`.

| Caso de uso | Entrada | Salida | Resumen |
|---|---|---|---|
| `ProcesarFactura` | bytes de la foto | `PropuestaFactura` (foto, líneas, catálogo) | Lee con OCR, interpreta, sugiere productos. **No persiste nada.** |
| `ConfirmarFactura` | foto, `LineaFactura` revisadas | `ResumenConfirmacion` (líneas, unidades, alias nuevos) | Crea la `Factura`, valida R8 y R5, guarda movimientos y alias (R7). |
| `CorregirFactura` | `factura_id`, `LineaFactura` corregidas | `ResumenCorreccion` | Calcula diferencia (R4), valida R5, guarda (R7). |
| `AjustarInventario` | lista de `AjusteSolicitado` | `ResumenAjuste` | Crea movimientos `AJUSTE_MANUAL`, valida R5. |
| `ConsultarInventario` | filtro opcional | `InventarioConsultado` (existencias y catálogo) | Lectura. |
| `ListarFacturas` | nada (o paginación) | facturas, más recientes primero | Lectura para el historial. |

### Puertos (en `application/puertos.py`)

Los puertos son clases abstractas (`ABC`). Cada adaptador (real o fake en memoria) hereda explícitamente del puerto que implementa.

| Puerto | Responsabilidad |
|---|---|
| `LectorOcr` | `leer(bytes) → list[LineaLeida]` (texto y confianza por renglón). Lanza `FotoIlegible`. |
| `ParserFactura` | `interpretar(list[LineaLeida]) → list[LineaInterpretada]` (descripción y cantidad). |
| `EmparejadorProductos` | `sugerir(descripcion) → SugerenciaDeProducto`, usando catálogo y alias. |
| `RepositorioFacturas` | `guardar` (devuelve la factura con su id), `obtener`, `listar` (más recientes primero, con paginación opcional), `existe_confirmada_con_huella`. |
| `RepositorioProductos` | `catalogo`, `alias`, `guardar_alias`. |
| `RepositorioMovimientos` | `agregar`, `existencia_de(productos)`, `existencias_actuales`. |
| `UnidadDeTrabajo` | Context manager que expone los tres repositorios en una transacción. `confirmar()` hace commit; salir sin confirmar, o con excepción, revierte todo. |

`FabricaUnidadDeTrabajo` es un `Callable[[], UnidadDeTrabajo]`; así cada ejecución de un caso de uso abre su propia transacción.

### Objetos de intercambio (en `application/intercambio.py`)

`LineaLeida` y `LineaInterpretada` son los objetos de intercambio entre los puertos de lectura, no entidades del domain. El caso de uso los convierte en `LineaFactura.desde_lectura(...)`. Además: `PropuestaFactura`, `AjusteSolicitado`, `ResumenConfirmacion`, `ResumenCorreccion`, `ResumenAjuste` e `InventarioConsultado`.

## 6. Interfaz (adaptador primario, Streamlit)

Tres pestañas. La UI solo llama a casos de uso y captura `ErrorDominio`.

### 6.1 Captura y revisión
- Subir archivo o usar la cámara.
- Al cargar una foto nueva (detectada por huella) se ejecuta `ProcesarFactura`. Si ya se confirmó esa foto en esta sesión, se avisa y no se reprocesa.
- Tabla editable: **Incluir**, **Texto leído** (solo lectura), **Producto** (selector del catálogo), **Cantidad**, **Similitud %** y **Confianza %** (solo lectura). Se pueden agregar filas a mano.
- Botón *Confirmar y actualizar inventario* → `ConfirmarFactura`.

### 6.2 Inventario actual
- Tabla: **Producto**, **Existencia**, **Ajuste** (editable), **Última actualización**.
- *Ajuste* positivo suma, negativo resta. Botón *Aplicar ajustes (n)* → `AjustarInventario`. Tras aplicar, la columna se reinicia.
- Buscador por nombre.

### 6.3 Historial de facturas
- Selector de factura (fecha, número de líneas, id), más recientes primero.
- Muestra la foto y una tabla editable con las líneas (producto, cantidad, incluir).
- Botón *Guardar corrección* → `CorregirFactura`. Se informa que se revierte el efecto anterior y se aplica el nuevo.

### 6.4 Errores
Cualquier `ErrorDominio` se muestra con `st.error(str(error))`. Los mensajes del domain ya están redactados para la persona usuaria.

## 7. Criterios de aceptación

1. Subir una foto legible muestra líneas con sugerencias sin modificar el inventario.
2. Confirmar crea una factura `CONFIRMADA`, un movimiento `FACTURA` por producto y aumenta la existencia exactamente en esas cantidades.
3. Cambiar el producto de una línea antes de confirmar guarda un alias; la siguiente foto con ese texto sugiere el producto corregido.
4. Un ajuste de +5 y luego −2 deja la existencia en +3 y registra dos movimientos `AJUSTE_MANUAL`.
5. Un ajuste que dejaría la existencia negativa se rechaza sin cambiar nada.
6. Corregir una factura de (A:5, B:2) a (A:3, C:1) genera exactamente: A −2, B −2, C +1.
7. Una corrección que dejaría una existencia negativa se rechaza sin cambiar nada.
8. Una foto sin renglones detectables muestra aviso y permite agregar filas a mano.
9. Una foto ilegible muestra un mensaje claro y no deja estado a medias.
10. El historial muestra todas las facturas confirmadas con su foto.

## 8. Decisiones abiertas

| Tema | Estado | Nota |
|---|---|---|
| `Producto` como objeto vs. string | Hoy es objeto (`Producto(nombre)`). | La UI convierte entre ambos; si estorba, simplificar a string. Los puertos ya usan `Producto`. |
| Duplicados (R8) | Propuesta: rechazar. | Alternativa: avisar y permitir confirmar. Condiciona `ConfirmarFactura`. |
| Motor de OCR | Por definir. | El código original sugiere uno que entrega confianza por línea (p. ej. Tesseract). |
| Persistencia | Por definir. | SQLite es suficiente y simple; la foto como archivo o como blob. |
| Alta de productos | Por definir. | Hoy el catálogo viene de afuera; decidir si se crea desde la UI. |
| Política de imágenes | Por definir. | Tamaño máximo, compresión y retención de fotos antiguas. |
| Eliminar o anular una factura | No incluido. | Si se necesita, sería otro origen de movimiento (reversión total). |
| Firmas de los puertos vs. domain | Por verificar. | `cantidad_leida` como `Cantidad \| None`, `huella` como `str`, `existencia_de` devolviendo `Mapping[Producto, Cantidad]` y la excepción de factura no encontrada se asumieron al escribir `puertos.py`; confirmar contra `factura.py`, `valores.py`, `servicios.py` y `errors.py`. |

## 9. Fuera de alcance explícito

Precios y costos, proveedores, multiusuario, sincronización entre dispositivos, reportes.