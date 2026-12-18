"""Adaptador primario: interfaz Streamlit. Solo habla con los casos de uso."""
from __future__ import annotations

import hashlib

import pandas as pd
import streamlit as st

from inventario_ocr.composicion import Contenedor, construir_contenedor
from inventario_ocr.domain.errors import ErrorDominio
from inventario_ocr.infrastructure.config import Configuracion
from inventario_ocr.ui.conversion import filas_a_lineas

_HUELLA = "huella_imagen"
_CONFIRMADA = "huella_confirmada"
_RESULTADO = "resultado_procesamiento"
_VERSION_INV = "version_editor_inventario"

_COLUMNAS_LINEAS = ["Incluir", "Texto OCR", "Producto", "Cantidad", "Similitud %", "Confianza OCR %"]


@st.cache_resource
def _contenedor() -> Contenedor:
    return construir_contenedor(Configuracion.desde_entorno())


def main() -> None:
    st.set_page_config(page_title="Inventario por foto", page_icon="📦", layout="wide")
    st.title("📦 Inventario por foto de factura")
    contenedor = _contenedor()

    tab_captura, tab_inventario, tab_historial = st.tabs(
        ["📷 Captura y revisión", "📋 Inventario actual", "🗂️ Historial de facturas"]
    )
    with tab_captura:
        _vista_captura(contenedor)
    with tab_inventario:
        _vista_inventario(contenedor)
    with tab_historial:
        _vista_historial(contenedor)


# --------------------------------------------------------------------------- #
# Captura
# --------------------------------------------------------------------------- #
def _vista_captura(c: Contenedor) -> None:
    archivo = st.file_uploader("Subir imagen", type=["jpg", "jpeg", "png"])
    with st.expander("Usar la cámara del navegador"):
        foto = st.camera_input("Tomar foto")
    imagen = foto or archivo
    if imagen is None:
        st.info("Sube o toma la foto de una factura para empezar.")
        return

    datos = imagen.getvalue()
    huella = hashlib.sha256(datos).hexdigest()

    # Evita reprocesar la misma foto justo después de confirmarla
    # (el uploader sigue conservando el archivo tras el rerun).
    if st.session_state.get(_CONFIRMADA) == huella:
        st.success("Esta factura ya fue registrada. Revísala o corrígela en el historial.")
        return

    if st.session_state.get(_HUELLA) != huella:
        with st.spinner("Leyendo la factura..."):
            try:
                st.session_state[_RESULTADO] = c.procesar_factura.ejecutar(datos)
            except ErrorDominio as error:
                st.error(str(error))
                return
        st.session_state[_HUELLA] = huella

    resultado = st.session_state[_RESULTADO]
    col_imagen, col_tabla = st.columns([1, 2])
    col_imagen.image(datos, caption="Factura", use_container_width=True)

    with col_tabla:
        if not resultado.lineas:
            st.warning(
                "No se detectaron renglones. Puedes agregar filas a mano abajo "
                "o ajustar los patrones del parser."
            )
        tabla = pd.DataFrame(
            [
                {
                    "Incluir": l.coincidencia.encontrada,
                    "Texto OCR": l.texto_ocr,
                    "Producto": l.coincidencia.producto,
                    "Cantidad": l.cantidad,
                    "Similitud %": round(l.coincidencia.similitud),
                    "Confianza OCR %": round(l.confianza_ocr),
                }
                for l in resultado.lineas
            ],
            columns=_COLUMNAS_LINEAS,
        )
        editada = st.data_editor(
            tabla,
            key=f"editor_{huella}",
            num_rows="dynamic",
            use_container_width=True,
            disabled=["Texto OCR", "Similitud %", "Confianza OCR %"],
            column_config={
                "Incluir": st.column_config.CheckboxColumn(default=True),
                "Producto": st.column_config.SelectboxColumn(options=resultado.catalogo),
                "Cantidad": st.column_config.NumberColumn(min_value=0, step=1),
            },
        )

        if st.button("✅ Confirmar y actualizar inventario", type="primary"):
            _confirmar(c, editada, datos, huella)


def _confirmar(c: Contenedor, tabla: pd.DataFrame, datos: bytes, huella: str) -> None:
    try:
        # confirmar_entrada ahora también guarda la imagen para el historial
        resumen = c.confirmar_entrada.ejecutar(
            filas_a_lineas(tabla.to_dict("records")), imagen=datos
        )
    except ErrorDominio as error:
        st.error(str(error))
        return
    st.success(
        f"Inventario actualizado: {resumen.lineas} líneas, {resumen.unidades:g} unidades, "
        f"{resumen.alias_guardados} alias nuevos."
    )
    st.session_state[_CONFIRMADA] = huella
    st.session_state.pop(_HUELLA, None)
    st.session_state.pop(_RESULTADO, None)


# --------------------------------------------------------------------------- #
# Inventario: sumar / restar directamente
# --------------------------------------------------------------------------- #
def _vista_inventario(c: Contenedor) -> None:
    try:
        items = c.consultar_inventario.ejecutar()
    except ErrorDominio as error:
        st.error(str(error))
        return

    st.caption(
        "Escribe en **Ajuste** un número positivo para sumar o negativo para restar "
        "(ej. `5` o `-2`) y pulsa *Aplicar ajustes*."
    )
    filtro = st.text_input("Buscar producto", placeholder="Filtrar por nombre...")

    tabla = pd.DataFrame(
        [
            {
                "Producto": i.producto,
                "Stock": i.stock,
                "Ajuste": 0.0,
                "Última actualización": i.ultima_actualizacion,
            }
            for i in items
            if filtro.lower() in i.producto.lower()
        ],
        columns=["Producto", "Stock", "Ajuste", "Última actualización"],
    )

    version = st.session_state.get(_VERSION_INV, 0)
    editada = st.data_editor(
        tabla,
        key=f"editor_inventario_{version}",
        hide_index=True,
        use_container_width=True,
        disabled=["Producto", "Stock", "Última actualización"],
        column_config={
            "Ajuste": st.column_config.NumberColumn(step=1, format="%+g", default=0),
        },
    )

    ajustes = [
        (fila["Producto"], float(fila["Ajuste"]))
        for fila in editada.to_dict("records")
        if pd.notna(fila["Ajuste"]) and float(fila["Ajuste"]) != 0
    ]
    if st.button(
        f"Aplicar ajustes ({len(ajustes)})",
        type="primary",
        disabled=not ajustes,
    ):
        try:
            c.ajustar_inventario.ejecutar(ajustes)
        except ErrorDominio as error:
            st.error(str(error))
            return
        st.session_state[_VERSION_INV] = version + 1  # reinicia la columna Ajuste
        st.toast("Inventario ajustado", icon="✅")
        st.rerun()


# --------------------------------------------------------------------------- #
# Historial de facturas: ver foto y corregir
# --------------------------------------------------------------------------- #
def _vista_historial(c: Contenedor) -> None:
    try:
        entradas = c.historial_entradas.listar()  # más recientes primero
    except ErrorDominio as error:
        st.error(str(error))
        return
    if not entradas:
        st.info("Aún no has confirmado ninguna factura.")
        return

    elegida = st.selectbox(
        "Factura",
        options=entradas,
        format_func=lambda e: f"{e.fecha:%Y-%m-%d %H:%M} · {len(e.lineas)} líneas · #{e.id}",
    )

    col_imagen, col_tabla = st.columns([1, 2])
    with col_imagen:
        if elegida.imagen:
            st.image(elegida.imagen, caption=f"Factura #{elegida.id}", use_container_width=True)
        else:
            st.caption("Sin imagen guardada.")

    with col_tabla:
        catalogo = c.consultar_inventario.catalogo()
        tabla = pd.DataFrame(
            [
                {
                    "Incluir": True,
                    "Texto OCR": l.texto_ocr,
                    "Producto": l.producto,
                    "Cantidad": l.cantidad,
                }
                for l in elegida.lineas
            ],
            columns=["Incluir", "Texto OCR", "Producto", "Cantidad"],
        )
        editada = st.data_editor(
            tabla,
            key=f"historial_{elegida.id}",
            num_rows="dynamic",
            use_container_width=True,
            disabled=["Texto OCR"],
            column_config={
                "Incluir": st.column_config.CheckboxColumn(default=True),
                "Producto": st.column_config.SelectboxColumn(options=catalogo),
                "Cantidad": st.column_config.NumberColumn(min_value=0, step=1),
            },
        )
        st.caption(
            "Al guardar se revierte el efecto original de esta factura en el inventario "
            "y se aplica la versión corregida."
        )
        if st.button("💾 Guardar corrección", type="primary", key=f"guardar_{elegida.id}"):
            try:
                c.corregir_entrada.ejecutar(
                    elegida.id, filas_a_lineas(editada.to_dict("records"))
                )
            except ErrorDominio as error:
                st.error(str(error))
                return
            st.toast("Factura corregida e inventario actualizado", icon="✅")
            st.rerun()