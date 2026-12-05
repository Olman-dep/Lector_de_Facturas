"""Punto de entrada: `streamlit run app.py --server.address 0.0.0.0`."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from inventario_ocr.ui.streamlit_app import main  # noqa: E402

main()
