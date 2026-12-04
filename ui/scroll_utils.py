"""Utilidades visuales compartidas para ventanas con contenido desplazable."""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QScrollArea, QVBoxLayout, QWidget, QFrame


def instalar_scroll_vertical(ventana: QWidget, contenido: QWidget) -> QScrollArea:
    """Coloca el contenido completo de una ventana dentro de un scroll vertical.

    El tamaño de la ventana no cambia cuando se despliegan paneles (por ejemplo,
    el teclado matemático); el usuario puede recorrer el contenido con la barra.
    """
    scroll = QScrollArea(ventana)
    scroll.setWidgetResizable(True)
    scroll.setFrameShape(QFrame.Shape.NoFrame)
    scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
    scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    scroll.setWidget(contenido)
    scroll.setStyleSheet(
        "QScrollArea { border: none; background: #F4F8FB; }"
        "QScrollBar:vertical { background:#E7EEF5; width:11px; margin:2px; border-radius:5px; }"
        "QScrollBar::handle:vertical { background:#9DB6CC; min-height:28px; border-radius:5px; }"
        "QScrollBar::handle:vertical:hover { background:#6489A8; }"
        "QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height:0px; }"
    )

    exterior = QVBoxLayout(ventana)
    exterior.setContentsMargins(0, 0, 0, 0)
    exterior.setSpacing(0)
    exterior.addWidget(scroll)
    return scroll
