"""Exportación uniforme a PDF para los módulos de BelugaCalc."""
from datetime import datetime
from pathlib import Path
import re
import tempfile

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QFileDialog, QMessageBox, QPushButton, QScrollArea,
    QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox,
    QTableWidget, QTextEdit, QPlainTextEdit, QLabel,
)


def _limpiar_html(texto):
    """Convierte HTML de las bitácoras en texto legible para el PDF."""
    texto = re.sub(r"<\s*br\s*/?>", "\n", texto, flags=re.I)
    texto = re.sub(r"</\s*(p|div|h[1-6]|li|tr)\s*>", "\n", texto, flags=re.I)
    texto = re.sub(r"<\s*li[^>]*>", "• ", texto, flags=re.I)
    texto = re.sub(r"<[^>]+>", "", texto)
    reemplazos = {"&nbsp;": " ", "&amp;": "&", "&lt;": "<", "&gt;": ">", "&quot;": '"', "&#39;": "'"}
    for origen, destino in reemplazos.items():
        texto = texto.replace(origen, destino)
    return re.sub(r"\n{3,}", "\n\n", texto).strip()


def _valor_entrada(widget):
    if isinstance(widget, QLineEdit):
        return widget.text().strip()
    if isinstance(widget, QSpinBox):
        return str(widget.value())
    if isinstance(widget, QDoubleSpinBox):
        return str(widget.value())
    if isinstance(widget, QComboBox):
        return widget.currentText()
    return None


def _etiqueta_campo(campo):
    """Intenta recuperar el rótulo visual asociado al control."""
    if isinstance(campo, QLineEdit) and campo.placeholderText().strip():
        return campo.placeholderText().strip()
    padre = campo.parentWidget()
    if padre is not None:
        etiquetas = [e.text().replace(":", "").strip() for e in padre.findChildren(QLabel)]
        etiquetas = [e for e in etiquetas if e]
        if etiquetas:
            return etiquetas[0]
    return campo.objectName() or campo.accessibleName() or campo.__class__.__name__


def _tabla_a_datos(tabla):
    encabezados = []
    for columna in range(tabla.columnCount()):
        item = tabla.horizontalHeaderItem(columna)
        encabezados.append(item.text() if item else f"Columna {columna + 1}")
    filas = []
    for fila in range(tabla.rowCount()):
        valores = []
        for columna in range(tabla.columnCount()):
            item = tabla.item(fila, columna)
            valores.append(item.text() if item else "")
        if any(valores):
            filas.append(valores)
    return encabezados, filas


def _buscar_contenido(widget):
    """Encuentra el área de contenido incluso en módulos con scroll general."""
    layout = widget.layout()
    if layout is None:
        return widget, None
    # Solo se entra al contenido del scroll cuando este es el contenedor
    # principal de toda la ventana. No confundirlo con scrolls internos
    # (por ejemplo, el scroll horizontal/vertical de matrices).
    if layout.count() == 1:
        elemento = layout.itemAt(0)
        scroll = elemento.widget() if elemento else None
        if isinstance(scroll, QScrollArea):
            contenido = scroll.widget()
            if contenido is not None and contenido.layout() is not None:
                return contenido, contenido.layout()
    return widget, layout


def instalar_boton_exportar(widget, nombre_modulo="BelugaCalc"):
    """Añade el botón rojo después del título, sin alterar la navegación."""
    if getattr(widget, "_exportacion_instalada", False):
        return
    contenido, layout = _buscar_contenido(widget)
    if layout is None:
        return

    fila = __import__('PyQt6.QtWidgets', fromlist=['QHBoxLayout']).QHBoxLayout()
    boton = QPushButton("Exportar", contenido)
    boton.setCursor(Qt.CursorShape.PointingHandCursor)
    boton.setToolTip("Guardar el ejercicio completo y su procedimiento en PDF")
    boton.setStyleSheet("""
        QPushButton {
            background:#DC3545; color:white; border:0;
            border-radius:9px; padding:9px 18px; font-weight:800;
        }
        QPushButton:hover { background:#B92332; }
        QPushButton:pressed { background:#941B28; }
        QPushButton:disabled { background:#E7A0A6; }
    """)
    boton.clicked.connect(lambda: exportar_ejercicio_pdf(widget, nombre_modulo))
    fila.addWidget(boton)
    fila.addStretch(1)

    # En el layout de pantalla, el índice 1 suele estar justo después del título.
    # En caso de que el módulo no tenga título separado, se coloca al principio.
    posicion = 1 if layout.count() >= 1 else 0
    layout.insertLayout(posicion, fila)
    widget._exportacion_instalada = True
    widget.btn_exportar_pdf = boton


def exportar_ejercicio_pdf(widget, nombre_modulo="BelugaCalc"):
    """Genera y guarda localmente un PDF con entradas, resultados, tablas y bitácora."""
    ruta, _ = QFileDialog.getSaveFileName(
        widget,
        "Exportar ejercicio a PDF",
        f"BelugaCalc_{nombre_modulo.replace(' ', '_')}.pdf",
        "Documento PDF (*.pdf)"
    )
    if not ruta:
        return
    if not ruta.lower().endswith('.pdf'):
        ruta += '.pdf'

    try:
        from reportlab.lib import colors
        from reportlab.lib.enums import TA_CENTER
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import mm
        from reportlab.platypus import (
            SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
            PageBreak, Image as PDFImage, KeepTogether,
        )
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont

        # Fuente Unicode para acentos, símbolos matemáticos y caracteres españoles.
        fuentes = [
            Path("C:/Windows/Fonts/arial.ttf"),
            Path("C:/Windows/Fonts/Arial.ttf"),
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        ]
        fuente = "Helvetica"
        for archivo in fuentes:
            if archivo.exists():
                try:
                    pdfmetrics.registerFont(TTFont("BelugaUnicode", str(archivo)))
                    fuente = "BelugaUnicode"
                    break
                except Exception:
                    pass

        estilos = getSampleStyleSheet()
        estilos.add(ParagraphStyle(
            name="BelugaTitle", parent=estilos["Title"], fontName=fuente,
            fontSize=20, leading=25, textColor=colors.HexColor("#04335A"),
            alignment=TA_CENTER, spaceAfter=5*mm
        ))
        estilos.add(ParagraphStyle(
            name="BelugaHeading", parent=estilos["Heading2"], fontName=fuente,
            fontSize=12, leading=16, textColor=colors.HexColor("#04335A"),
            spaceBefore=5*mm, spaceAfter=2*mm
        ))
        estilos.add(ParagraphStyle(
            name="BelugaBody", parent=estilos["BodyText"], fontName=fuente,
            fontSize=8.5, leading=12, spaceAfter=2*mm, wordWrap="CJK"
        ))
        estilos.add(ParagraphStyle(
            name="BelugaSmall", parent=estilos["BodyText"], fontName=fuente,
            fontSize=7, leading=9, wordWrap="CJK"
        ))

        historia = []
        historia.append(Paragraph("BelugaCalc", estilos["BelugaTitle"]))
        historia.append(Paragraph(f"Reporte de ejercicio — {nombre_modulo}", estilos["Heading2"]))
        historia.append(Paragraph(f"Fecha de exportación: {datetime.now().strftime('%d/%m/%Y %H:%M')}", estilos["BelugaBody"]))
        historia.append(Spacer(1, 3*mm))

        # Datos de entrada: campos de texto, selectores y controles numéricos.
        entradas = []
        vistos = set()
        for clase in (QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox):
            for campo in widget.findChildren(clase):
                if campo is getattr(widget, "btn_exportar_pdf", None):
                    continue
                valor = _valor_entrada(campo)
                if valor is None or not valor:
                    continue
                etiqueta = _etiqueta_campo(campo)
                clave = (id(campo), etiqueta, valor)
                if clave not in vistos:
                    entradas.append([str(etiqueta), str(valor)])
                    vistos.add(clave)
        if entradas:
            historia.append(Paragraph("Datos ingresados", estilos["BelugaHeading"]))
            tabla_entradas = Table([["Campo", "Valor"]] + entradas, colWidths=[48*mm, 125*mm], repeatRows=1)
            tabla_entradas.setStyle(TableStyle([
                ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#C4D4E6")),
                ("TEXTCOLOR", (0,0), (-1,0), colors.HexColor("#04335A")),
                ("FONTNAME", (0,0), (-1,-1), fuente), ("FONTSIZE", (0,0), (-1,-1), 8),
                ("GRID", (0,0), (-1,-1), .35, colors.HexColor("#C4D4E6")),
                ("VALIGN", (0,0), (-1,-1), "TOP"),
                ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#F4F8FB")]),
                ("LEFTPADDING", (0,0), (-1,-1), 6), ("RIGHTPADDING", (0,0), (-1,-1), 6),
            ]))
            historia.append(tabla_entradas)

        # Resultado textual conocido.
        etiquetas_resultado = (
            "lbl_resultado", "lbl_estado", "lbl_res_texto", "lbl_expresion_res",
            "lbl_resultado_texto", "lbl_conversion_resultado", "lbl_resumen",
            "lbl_resultado_final", "lbl_estado_intervalo"
        )
        resultados = []
        for atributo in etiquetas_resultado:
            elemento = getattr(widget, atributo, None)
            if isinstance(elemento, QLabel):
                valor = elemento.text().strip()
                if valor:
                    texto_limpio = _limpiar_html(valor)
                    if texto_limpio and texto_limpio not in resultados:
                        resultados.append(texto_limpio)
        if resultados:
            historia.append(Paragraph("Resultado / estado", estilos["BelugaHeading"]))
            for resultado in resultados:
                historia.append(Paragraph(resultado.replace("&", "&amp;"), estilos["BelugaBody"]))

        # Bitácora: se conserva todo el texto, incluso si excede una página.
        procedimientos = []
        nombres_bitacora = ("txt_bitacora", "txt_pasos", "bitacora", "txt_procedimiento", "txt_pasos_procedimiento")
        for atributo in nombres_bitacora:
            elemento = getattr(widget, atributo, None)
            if isinstance(elemento, (QTextEdit, QPlainTextEdit)):
                texto = elemento.toPlainText().strip()
                if texto:
                    procedimientos.append(texto)
        if not procedimientos:
            for elemento in widget.findChildren(QTextEdit) + widget.findChildren(QPlainTextEdit):
                texto = elemento.toPlainText().strip()
                if texto and texto not in procedimientos:
                    procedimientos.append(texto)
        if procedimientos:
            historia.append(Paragraph("Procedimiento completo", estilos["BelugaHeading"]))
            for procedimiento in procedimientos:
                for linea in procedimiento.splitlines():
                    linea = linea.strip()
                    if linea:
                        seguro = (linea.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
                        historia.append(Paragraph(seguro, estilos["BelugaBody"]))
                    else:
                        historia.append(Spacer(1, 1.5*mm))

        # Todas las tablas visibles: matrices, iteraciones y resultados.
        tablas = widget.findChildren(QTableWidget)
        if tablas:
            historia.append(Paragraph("Tablas del ejercicio", estilos["BelugaHeading"]))
        for indice, tabla in enumerate(tablas, 1):
            encabezados, filas = _tabla_a_datos(tabla)
            if not encabezados and not filas:
                continue
            titulo = tabla.objectName() or f"Tabla {indice}"
            historia.append(Paragraph(titulo, estilos["BelugaBody"]))
            datos = [[Paragraph(str(v).replace("&", "&amp;"), estilos["BelugaSmall"]) for v in encabezados]]
            datos += [[Paragraph(str(v).replace("&", "&amp;"), estilos["BelugaSmall"]) for v in fila] for fila in filas]
            ancho = landscape(A4)[0] - 30*mm
            col_width = ancho / max(1, len(encabezados))
            tabla_pdf = Table(datos, colWidths=[col_width]*len(encabezados), repeatRows=1, hAlign="LEFT")
            tabla_pdf.setStyle(TableStyle([
                ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#C4D4E6")),
                ("TEXTCOLOR", (0,0), (-1,0), colors.HexColor("#04335A")),
                ("FONTNAME", (0,0), (-1,-1), fuente), ("GRID", (0,0), (-1,-1), .3, colors.HexColor("#CBD5E1")),
                ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
                ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#F4F8FB")]),
                ("LEFTPADDING", (0,0), (-1,-1), 3), ("RIGHTPADDING", (0,0), (-1,-1), 3),
                ("TOPPADDING", (0,0), (-1,-1), 3), ("BOTTOMPADDING", (0,0), (-1,-1), 3),
            ]))
            historia.append(tabla_pdf)
            historia.append(Spacer(1, 3*mm))

        # Exporta también las gráficas Matplotlib si el módulo las contiene.
        canvases = []
        archivos_graficas = []
        for objeto in widget.findChildren(__import__('PyQt6.QtWidgets', fromlist=['QWidget']).QWidget):
            figura = getattr(objeto, "figure", None)
            if figura is not None and hasattr(figura, "savefig"):
                canvases.append(figura)
        if canvases:
            historia.append(Paragraph("Gráfica(s) del ejercicio", estilos["BelugaHeading"]))
            for figura in canvases:
                temporal = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
                temporal.close()
                figura.savefig(temporal.name, dpi=160, bbox_inches="tight")
                archivos_graficas.append(temporal.name)
                historia.append(PDFImage(temporal.name, width=165*mm, height=90*mm, kind="proportional"))
                historia.append(Spacer(1, 3*mm))

        if not entradas and not resultados and not procedimientos and not tablas and not canvases:
            historia.append(Paragraph("No se encontraron datos calculados para exportar. Realiza un ejercicio y vuelve a intentarlo.", estilos["BelugaBody"]))

        def pie_pagina(canvas, doc):
            canvas.saveState()
            canvas.setStrokeColor(colors.HexColor("#C4D4E6"))
            ancho_pagina = doc.pagesize[0]
            canvas.line(15*mm, 13*mm, ancho_pagina - 15*mm, 13*mm)
            canvas.setFont(fuente, 7)
            canvas.setFillColor(colors.HexColor("#64748B"))
            canvas.drawString(15*mm, 8*mm, "BelugaCalc — Reporte de procedimiento")
            canvas.drawRightString(ancho_pagina - 15*mm, 8*mm, f"Página {doc.page}")
            canvas.restoreState()

        documento = SimpleDocTemplate(
            ruta, pagesize=landscape(A4), rightMargin=15*mm,
            leftMargin=15*mm, topMargin=15*mm, bottomMargin=19*mm,
            title=f"BelugaCalc - {nombre_modulo}", author="BelugaCalc"
        )
        documento.build(historia, onFirstPage=pie_pagina, onLaterPages=pie_pagina)
        for archivo in archivos_graficas:
            try:
                Path(archivo).unlink(missing_ok=True)
            except Exception:
                pass
        QMessageBox.information(widget, "Exportación completada", f"El PDF se guardó correctamente en:\n{ruta}")

    except ImportError:
        QMessageBox.critical(
            widget, "Dependencia faltante",
            "No se encontró ReportLab. Instálalo con:\n\npip install reportlab"
        )
    except Exception as error:
        QMessageBox.critical(widget, "Error al exportar", f"No se pudo generar el PDF:\n{error}")
