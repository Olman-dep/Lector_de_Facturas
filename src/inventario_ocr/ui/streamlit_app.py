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
_RESULTADO = "resultado_procesamiento"


@st.cache_resource
def _contenedor() -> Contenedor:
    return construir_contenedor(Configuracion.desde_entorno())


def main() -> None:
    st.set_page_config(page_title="Inventario por foto", page_icon="📦", layout="wide")
    st.title(" Inventario por foto de factura")
    contenedor = _contenedor()

    tab_captura, tab_inventario = st.tabs([" Captura y revisión", " Inventario actual"])
    with tab_captura:
        _vista_captura(contenedor)
    with tab_inventario:
        _vista_inventario(contenedor)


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
            columns=["Incluir", "Texto OCR", "Producto", "Cantidad", "Similitud %", "Confianza OCR %"],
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

        if st.button(" Confirmar y actualizar inventario", type="primary"):
            _confirmar(c, editada)


def _confirmar(c: Contenedor, tabla: pd.DataFrame) -> None:
    try:
        resumen = c.confirmar_entrada.ejecutar(filas_a_lineas(tabla.to_dict("records")))
    except ErrorDominio as error:
        st.error(str(error))
        return
    st.success(
        f"Inventario actualizado: {resumen.lineas} líneas, {resumen.unidades:g} unidades, "
        f"{resumen.alias_guardados} alias nuevos."
    )
    st.session_state.pop(_HUELLA, None)
    st.session_state.pop(_RESULTADO, None)


def _vista_inventario(c: Contenedor) -> None:
    try:
        items = c.consultar_inventario.ejecutar()
    except ErrorDominio as error:
        st.error(str(error))
        return
    st.dataframe(
        pd.DataFrame(
            [
                {"Producto": i.producto, "Stock": i.stock, "Última actualización": i.ultima_actualizacion}
                for i in items
            ]
        ),
        use_container_width=True,
        hide_index=True,
    )
