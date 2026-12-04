"""Editor matemático asistido para los métodos numéricos.

Mantiene una expresión canónica compatible con el motor simbólico y ofrece
plantillas, categorías de teclado y una vista previa legible.
"""
import html
import re

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QGridLayout, QPushButton, QLabel,
    QTabWidget, QWidget, QHBoxLayout
)


TECLAS = {
    "main": [
        ("7", "7"), ("8", "8"), ("9", "9"), ("÷", "/"), ("x²", "^(2)"), ("xⁿ", "^()"),
        ("4", "4"), ("5", "5"), ("6", "6"), ("×", "*"), ("√", "sqrt()"), ("√", "sqrt()"),
        ("1", "1"), ("2", "2"), ("3", "3"), ("−", "-"), ("(", "("), (")", ")"),
        ("0", "0"), (".", "."), ("x", "x"), ("+", "+"), ("Fracción", "()/()"), ("=", "="),
        ("π", "pi"), ("e", "e"), ("⌫", "BORRAR"), ("C", "LIMPIAR"),
    ],
    "abc": [
        ("x", "x"), ("y", "y"), ("(", "("), (")", ")"), ("[", "["), ("]", "]"),
        ("=", "="), ("<", "<"), (">", ">"), ("+", "+"), ("−", "-"), ("·", "*"),
        ("/", "/"), ("^", "^()"), ("π", "pi"), ("e", "e"), ("⌫", "BORRAR"), ("C", "LIMPIAR"),
    ],
    "func": [
        ("sen", "sen()"), ("cos", "cos()"), ("tan", "tan()"), ("ln", "ln()"), ("log", "log()"), ("exp", "exp()"),
        ("asin", "asin()"), ("acos", "acos()"), ("atan", "atan()"), ("√", "sqrt()"), ("|x|", "abs()"), ("e^", "e^()"),
        ("⌫", "BORRAR"), ("C", "LIMPIAR"),
    ],
}


def _vista_matematica(texto: str) -> str:
    """Vista previa HTML amigable; no se usa como entrada del motor."""
    s = html.escape(texto.strip()) if texto.strip() else "<span style='color:#94A3B8'>La expresión aparecerá aquí…</span>"
    s = s.replace("sen(", "sen(").replace("sqrt(", "√(").replace("pi", "π")
    # Mostrar exponentes entre paréntesis como superíndices legibles.
    s = re.sub(r'\^\(([^()]*)\)', r'<sup>(\1)</sup>', s)
    s = re.sub(r'\^([0-9]+)', r'<sup>\1</sup>', s)
    s = s.replace("*", " · ").replace("-", "−")
    # Fracciones con grupos explícitos: (numerador)/(denominador).
    def fraccion_html(match):
        return (
            '<span style="display:inline-block;vertical-align:middle;text-align:center;line-height:1.15">'
            f'<span style="display:block;border-bottom:1px solid #04335A;padding:0 5px">{match.group(1)}</span>'
            f'<span style="display:block;padding:0 5px">{match.group(2)}</span></span>'
        )
    s = re.sub(r'\(([^()]+)\)\s*/\s*\(([^()]+)\)', fraccion_html, s)
    s = re.sub(r'([A-Za-zπ0-9·x]+\([^()]*\))\s*/\s*([A-Za-zπ0-9·x]+\([^()]*\))', fraccion_html, s)
    return s


def crear_teclado_matematico(campo):
    """Crea panel estilo calculadora científica con plantillas de edición."""
    contenedor = QFrame()
    contenedor.setStyleSheet("QFrame { background: transparent; border: none; }")
    principal = QVBoxLayout(contenedor)
    principal.setContentsMargins(0, 0, 0, 0)
    principal.setSpacing(6)

    vista_frame = QFrame()
    vista_frame.setStyleSheet("QFrame{background:white;border:1px solid #C4D4E6;border-radius:9px;}")
    vista_layout = QVBoxLayout(vista_frame)
    vista_layout.setContentsMargins(10, 7, 10, 7)
    etiqueta_vista = QLabel()
    etiqueta_vista.setTextFormat(Qt.TextFormat.RichText)
    etiqueta_vista.setMinimumHeight(30)
    etiqueta_vista.setWordWrap(True)
    etiqueta_vista.setStyleSheet("color:#031E36;font-size:17px;border:0;")
    etiqueta_vista.setText(_vista_matematica(campo.text()))
    vista_layout.addWidget(etiqueta_vista)
    principal.addWidget(vista_frame)
    campo.textChanged.connect(lambda t: etiqueta_vista.setText(_vista_matematica(t)))

    barra = QHBoxLayout()
    titulo = QLabel("Editor matemático")
    titulo.setStyleSheet("color:#04335A;font-weight:800;")
    nota = QLabel("Ángulos: RAD")
    nota.setStyleSheet("color:#64748B;font-weight:700;")
    barra.addWidget(titulo)
    barra.addStretch()
    barra.addWidget(nota)
    principal.addLayout(barra)

    boton_toggle = QPushButton("Mostrar teclado matemático")
    boton_toggle.setCursor(Qt.CursorShape.PointingHandCursor)
    boton_toggle.setStyleSheet(
        "QPushButton{background:#E0F2FE;color:#04335A;border:1px solid #C4D4E6;"
        "border-radius:8px;padding:8px;font-weight:700;} QPushButton:hover{background:#BAE6FD;}"
    )
    principal.addWidget(boton_toggle)

    panel = QFrame()
    panel.setStyleSheet("QFrame{background:white;border:1px solid #C4D4E6;border-radius:10px;}")
    panel_layout = QVBoxLayout(panel)
    panel_layout.setContentsMargins(7, 7, 7, 7)
    tabs = QTabWidget()
    tabs.setStyleSheet("QTabBar::tab{background:#EAF3FA;color:#04335A;padding:7px 15px;border-radius:5px;} QTabBar::tab:selected{background:#2875A8;color:white;}")

    def insertar(valor):
        campo.setFocus()
        if valor == "LIMPIAR":
            campo.clear()
            return
        if valor == "BORRAR":
            campo.backspace()
            return
        # Plantillas con el cursor situado en el primer espacio editable.
        plantillas = {
            "()/()": ("()/()", 1), "^()": ("^()", 2), "sqrt()": ("sqrt()", 5),
"sen()": ("sen()", 4), "cos()": ("cos()", 4),
            "tan()": ("tan()", 4), "ln()": ("ln()", 3), "log()": ("log()", 4),
            "exp()": ("exp()", 4), "asin()": ("asin()", 5), "acos()": ("acos()", 5),
            "atan()": ("atan()", 5), "abs()": ("abs()", 4), "e^()": ("e^()", 3),
        }
        if valor in plantillas:
            texto, posicion = plantillas[valor]
            campo.insert(texto)
            campo.setCursorPosition(campo.cursorPosition() - len(texto) + posicion)
        else:
            campo.insert(valor)

    for nombre, teclas in TECLAS.items():
        pagina = QWidget()
        grid = QGridLayout(pagina)
        grid.setContentsMargins(3, 5, 3, 3)
        grid.setSpacing(5)
        columnas = 6
        for indice, (etiqueta, valor) in enumerate(teclas):
            tecla = QPushButton(etiqueta)
            tecla.setMinimumHeight(34)
            tecla.setCursor(Qt.CursorShape.PointingHandCursor)
            tecla.setStyleSheet(
                "QPushButton{background:#F0F7FF;color:#04335A;border:1px solid #C4D4E6;"
                "border-radius:6px;font-weight:700;padding:5px;} QPushButton:hover{background:#BAE6FD;}"
            )
            tecla.clicked.connect(lambda _, v=valor: insertar(v))
            grid.addWidget(tecla, indice // columnas, indice % columnas)
        tabs.addTab(pagina, nombre)
    panel_layout.addWidget(tabs)
    panel.hide()
    principal.addWidget(panel)

    def alternar():
        visible = not panel.isVisible()
        panel.setVisible(visible)
        boton_toggle.setText("Ocultar teclado matemático" if visible else "Mostrar teclado matemático")
    boton_toggle.clicked.connect(alternar)
    return contenedor
