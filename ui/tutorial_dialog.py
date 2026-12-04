"""Modo tutorial reutilizable para los módulos de BelugaCalc."""
from pathlib import Path
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap, QFont
from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame, QProgressBar

FONDO = "#F4F8FB"
BLANCO = "#FFFFFF"
TEXTO = "#031E36"
AZUL = "#04335A"
AZUL_MEDIO = "#4474A3"
BORDE = "#C4D4E6"
CELESTE = "#EAF5FC"

# Cada módulo tiene una guía propia. Las explicaciones describen el flujo
# real de uso y los conceptos necesarios para resolver ejercicios.
TUTORIALES = {
"basica": ("Calculadora Básica - Matrices", [
("Bienvenido al MODO TUTORIAL", "Vamos a aprender a realizar operaciones con matrices. Te explicaré los controles, las reglas y cómo interpretar el resultado.", "belugaEm_2.png"),
("1. ¿Qué es una matriz?", "Una matriz es una tabla de números organizada en filas y columnas. Su tamaño se expresa como filas × columnas. Por ejemplo, una matriz 2 × 3 tiene dos filas y tres columnas.", "belugaEm_0.png"),
("2. Elige la cantidad de matrices", "En el control «Matrices» puedes agregar o quitar matrices. Para una operación entre dos matrices, utiliza 2. Puedes usar más cuando el ejercicio lo solicite.", "belugaEm_0.png"),
("3. Define filas y columnas", "En cada tarjeta modifica F (filas) y C (columnas). Para sumar o restar, las matrices deben tener las mismas dimensiones. Para A × B, las columnas de A deben coincidir con las filas de B.", "belugaEm_1.png"),
("4. Introduce los valores", "Escribe los números en las celdas correspondientes. Verifica cuidadosamente cada fila y columna. En esta versión, las celdas vacías se interpretan como cero.", "belugaEm_0.png"),
("5. Selecciona la operación", "Entre las matrices selecciona + para sumar, − para restar o × para multiplicar. Asegúrate de que la operación coincida con lo que pide tu ejercicio.", "belugaEm_0.png"),
("6. Ejemplo de suma", "Si A = [[1, 2], [3, 4]] y B = [[5, 6], [7, 8]], sumamos posiciones correspondientes: 1+5=6, 2+6=8, 3+7=10 y 4+8=12. Resultado: [[6, 8], [10, 12]].", "belugaEm_2.png"),
("7. Ejemplo de multiplicación", "Multiplicamos cada fila de A por cada columna de B y sumamos los productos. La primera posición es (1×5)+(2×7)=19. Para multiplicar, las dimensiones internas deben coincidir.", "belugaEm_0.png"),
("8. Ejecuta y revisa", "Presiona «Ejecutar operación». El resultado aparece en el panel Resultado y los cálculos se muestran en «Procedimiento Paso a Paso». Si ocurre un error, revisa dimensiones y valores.", "belugaEm_1.png"),
("¡Ya puedes comenzar!", "Ya conoces el flujo: definir matrices, ingresar datos, seleccionar la operación y revisar el resultado. Cierra el tutorial para volver a trabajar.", "belugaEm_2.png")]),
"determinantes": ("Determinantes", [
("Bienvenido al tutorial de Determinantes", "Aprenderemos qué representa el determinante, cómo ingresar una matriz cuadrada y cómo interpretar el resultado.", "belugaEm_2.png"),
("1. ¿Qué es un determinante?", "Es un valor numérico asociado a una matriz cuadrada. Solo se calcula para matrices que tienen la misma cantidad de filas y columnas.", "belugaEm_0.png"),
("2. Define el tamaño", "Selecciona el orden de la matriz: 2×2, 3×3 o el tamaño permitido por el módulo. Una matriz no cuadrada no tiene determinante.", "belugaEm_0.png"),
("3. Ingresa los elementos", "Completa cada celda respetando las posiciones de filas y columnas. Revisa signos negativos, decimales y el orden de los elementos.", "belugaEm_1.png"),
("4. Selecciona el método", "Si el módulo ofrece distintos métodos, selecciona el solicitado o el que quieras estudiar. Puedes encontrar procedimientos como expansión por cofactores u operaciones por filas.", "belugaEm_0.png"),
("5. Calcula y analiza", "Presiona el botón de cálculo. El resultado es un número, no otra matriz. Revisa la bitácora para seguir los productos, signos y operaciones realizados.", "belugaEm_2.png"),
("6. Interpreta el resultado", "Si el determinante es distinto de cero, la matriz es invertible. Si el determinante es cero, la matriz es singular y no tiene inversa.", "belugaEm_1.png"),
("¡Tutorial terminado!", "Verifica que la matriz sea cuadrada, introduce los datos y revisa tanto el valor final como el procedimiento.", "belugaEm_2.png")]),
"inversa": ("Matriz Inversa", [
("Bienvenido al tutorial de Matriz Inversa", "Aprenderemos a comprobar si una matriz tiene inversa y cómo obtenerla desde BelugaCalc.", "belugaEm_2.png"),
("1. ¿Qué es la matriz inversa?", "La inversa de A es una matriz A⁻¹ que cumple A × A⁻¹ = I, donde I es la matriz identidad. No todas las matrices tienen inversa.", "belugaEm_0.png"),
("2. Ingresa una matriz cuadrada", "Selecciona el orden de la matriz y escribe sus elementos. La matriz debe tener igual número de filas y columnas.", "belugaEm_0.png"),
("3. Comprueba si es invertible", "Una condición fundamental es que su determinante sea diferente de cero. Si el determinante es cero, la matriz no tiene inversa.", "belugaEm_1.png"),
("4. Ejecuta el método", "Presiona el botón para calcular la inversa. Gauss-Jordan transforma la matriz aumentada [A | I] hasta obtener [I | A⁻¹], cuando la inversa existe.", "belugaEm_0.png"),
("5. Revisa el procedimiento", "Observa las operaciones elementales por filas que se aplicaron. Cada paso debe acercar el lado izquierdo a la matriz identidad.", "belugaEm_0.png"),
("6. Comprueba el resultado", "Multiplica A por la inversa obtenida. El resultado debe ser la matriz identidad, salvo pequeñas diferencias por redondeo decimal.", "belugaEm_2.png"),
("¡Tutorial terminado!", "Ya sabes cómo ingresar la matriz, verificar su invertibilidad y revisar la matriz inversa junto con el procedimiento.", "belugaEm_2.png")]),
"avanzada": ("Calculadora Avanzada", [
("Bienvenido a la Calculadora Avanzada", "En este módulo trabajaremos herramientas matriciales que requieren más pasos o análisis que las operaciones básicas.", "belugaEm_2.png"),
("1. Identifica el ejercicio", "Determina qué operación solicita el problema. Lee si necesitas operar matrices, calcular una propiedad o aplicar un procedimiento especial.", "belugaEm_0.png"),
("2. Configura las matrices", "Ajusta la cantidad de matrices y sus dimensiones de acuerdo con el ejercicio. Cada operación tiene requisitos de tamaño distintos.", "belugaEm_0.png"),
("3. Introduce los valores", "Completa las celdas con los números de cada matriz. Revisa signos negativos, decimales y el orden de los elementos.", "belugaEm_1.png"),
("4. Selecciona la operación", "Utiliza los controles del módulo para elegir la operación que necesitas. Si aparecen opciones adicionales, selecciona la que corresponda a tu guía.", "belugaEm_0.png"),
("5. Ejecuta el cálculo", "Presiona ejecutar. Si las dimensiones no son compatibles o falta algún dato, corrígelo según el mensaje que presente el programa.", "belugaEm_1.png"),
("6. Analiza resultado y bitácora", "El panel Resultado presenta la respuesta y el procedimiento explica cómo se obtuvo. Revisa las operaciones intermedias, no solo el valor final.", "belugaEm_2.png"),
("¡Tutorial terminado!", "Organiza primero los datos, verifica las dimensiones y luego ejecuta la operación. ¡Ya puedes comenzar!", "belugaEm_2.png")]),
"ecuaciones": ("Sistemas de Ecuaciones Matriciales", [
("Bienvenido al tutorial de Ecuaciones", "Aprenderemos a resolver sistemas lineales representados como AX = B utilizando la calculadora.", "belugaEm_2.png"),
("1. Comprende AX = B", "A contiene los coeficientes, X representa las incógnitas y B contiene los términos independientes. El objetivo es encontrar los valores de X.", "belugaEm_0.png"),
("2. Define ecuaciones y variables", "Configura cuántas ecuaciones y cuántas incógnitas tiene tu sistema. Esas cantidades determinan las dimensiones de las matrices.", "belugaEm_0.png"),
("3. Completa la matriz A", "Ingresa los coeficientes de cada incógnita, respetando el orden de las ecuaciones. En 2x + 3y = 7, los coeficientes son 2 y 3.", "belugaEm_1.png"),
("4. Completa el vector B", "Introduce los términos independientes. Para 2x + 3y = 7, el término independiente es 7. No incluyas aquí los coeficientes de las incógnitas.", "belugaEm_0.png"),
("5. Ejecuta la resolución", "Presiona resolver. El programa analiza el sistema y determina si tiene solución única, infinitas soluciones o si es incompatible.", "belugaEm_0.png"),
("6. Interpreta la solución", "Si hay solución única, los valores obtenidos corresponden a las incógnitas. Compruébalos sustituyéndolos en las ecuaciones originales.", "belugaEm_2.png"),
("¡Tutorial terminado!", "Separa coeficientes y términos independientes, y conserva el mismo orden de incógnitas en todas las ecuaciones.", "belugaEm_2.png")]),
"vectores": ("Operaciones Vectoriales", [
("Bienvenido al módulo de Vectores", "Vamos a conocer cómo ingresar vectores, seleccionar operaciones y leer los resultados y procedimientos.", "belugaEm_2.png"),
("1. ¿Qué es un vector?", "Un vector es una cantidad con componentes ordenadas. En dos dimensiones puede escribirse (x, y) y en tres dimensiones (x, y, z).", "belugaEm_0.png"),
("2. Ingresa las componentes", "Escribe cada componente en su campo correspondiente. Mantén el mismo orden para todos los vectores del ejercicio.", "belugaEm_0.png"),
("3. Selecciona la operación", "Elige la operación solicitada: suma, resta, producto punto, producto cruz o magnitud, según las opciones disponibles.", "belugaEm_1.png"),
("4. Revisa las condiciones", "Para sumar o restar, los vectores deben tener la misma dimensión. El producto cruz se utiliza con vectores tridimensionales; el producto punto produce un escalar.", "belugaEm_0.png"),
("5. Ejecuta y observa", "Presiona calcular. Revisa el resultado y la bitácora para entender qué componentes se combinaron y qué fórmula se aplicó.", "belugaEm_0.png"),
("6. Interpreta el resultado", "Un vector resultado conserva componentes; un escalar, como el producto punto o la magnitud, se expresa como un solo valor.", "belugaEm_2.png"),
("¡Tutorial terminado!", "Ya puedes ingresar componentes, elegir una operación y comprobar el procedimiento paso a paso.", "belugaEm_2.png")]),
"conversiones": ("Conversiones Numéricas", [
("Bienvenido al módulo de Conversiones", "Aprenderemos a convertir valores entre sistemas numéricos y a consultar el procedimiento que realiza BelugaCalc.", "belugaEm_2.png"),
("1. Selecciona el tipo de conversión", "En «Tipo de conversión» elige el origen y destino: decimal, binario, octal, hexadecimal o números romanos.", "belugaEm_0.png"),
("2. Introduce el número", "Escribe el valor en el campo Número. Usa símbolos válidos para el sistema de origen. Un número binario, por ejemplo, solo admite 0 y 1.", "belugaEm_1.png"),
("3. Presiona Convertir", "El programa valida la entrada y realiza la transformación. Si el valor no pertenece al sistema seleccionado, aparecerá un mensaje para corregirlo.", "belugaEm_0.png"),
("4. Revisa el resultado", "El valor convertido aparece en Resultado. Comprueba que corresponda al sistema de destino que seleccionaste.", "belugaEm_0.png"),
("5. Consulta el procedimiento", "En el área Procedimiento puedes observar las divisiones, residuos, potencias o reglas de conversión que se utilizaron.", "belugaEm_2.png"),
("¡Tutorial terminado!", "Selecciona el tipo correcto, introduce un valor válido y revisa tanto el resultado como los pasos de conversión.", "belugaEm_2.png")]),
"biseccion": ("Método de Bisección", [
("Bienvenido al método de Bisección", "Aprenderemos a encontrar una raíz aproximada usando la gráfica, un intervalo inicial y un proceso de iteraciones.", "belugaEm_2.png"),
("1. Escribe la función", "Introduce f(x) con la sintaxis admitida, por ejemplo x^2 - 4*x + 3. Utiliza * para multiplicar y paréntesis cuando sean necesarios.", "belugaEm_0.png"),
("2. Grafica primero", "Presiona «Graficar función». Observa dónde corta la curva al eje X y comprueba visualmente que no haya saltos o discontinuidades en el intervalo.", "belugaEm_0.png"),
("3. Selecciona A y B", "Elige dos extremos a ambos lados del cruce con el eje X. Debe cumplirse f(A) × f(B) < 0 y la función debe ser continua en [A, B].", "belugaEm_1.png"),
("4. Verifica el intervalo", "Presiona «Verificar intervalo». BelugaCalc evalúa los extremos y te informa si el intervalo cumple el cambio de signo. Si no es válido, ajusta A o B.", "belugaEm_0.png"),
("5. Configura iteraciones y error", "Indica el máximo de iteraciones y el error permitido. Una tolerancia menor suele pedir más precisión y puede requerir más iteraciones.", "belugaEm_0.png"),
("6. Calcula el punto medio", "En cada iteración se calcula C = (A + B) / 2. Ese punto medio es la nueva aproximación de la raíz.", "belugaEm_0.png"),
("7. Actualiza el intervalo", "Si f(A) × f(C) < 0, reemplaza B por C. Si f(A) × f(C) > 0, reemplaza A por C. Si f(C) = 0, encontraste una raíz exacta.", "belugaEm_1.png"),
("8. Revisa tabla, bitácora y gráfica", "La tabla muestra los valores de cada iteración; la bitácora explica las operaciones y la gráfica permite visualizar la raíz aproximada.", "belugaEm_2.png"),
("¡Tutorial terminado!", "Primero grafica, luego elige y verifica un intervalo válido, y finalmente calcula las iteraciones.", "belugaEm_2.png")]),
"regula_falsi": ("Método de Regula Falsi", [
("Bienvenido al método de Regula Falsi", "Este método aproxima una raíz usando una recta secante que une los extremos del intervalo.", "belugaEm_2.png"),
("1. Introduce la función", "Escribe f(x) con la sintaxis admitida, por ejemplo x^2 - 4*x + 3. Comprueba paréntesis, operadores y funciones matemáticas.", "belugaEm_0.png"),
("2. Grafica la función", "Presiona «Graficar función». Observa el cruce con el eje X y comprueba que la función sea continua en la zona elegida.", "belugaEm_0.png"),
("3. Escoge A y B", "Selecciona extremos a ambos lados de una raíz. Se requiere f(A) × f(B) < 0. Si el producto es positivo, los extremos no encierran un cambio de signo.", "belugaEm_1.png"),
("4. Verifica A y B", "Presiona «Verificar A y B». El programa evalúa ambos extremos y confirma si el intervalo es válido antes de calcular.", "belugaEm_0.png"),
("5. Configura n y Ea", "Indica el máximo de iteraciones y el error aproximado permitido en porcentaje, de acuerdo con las instrucciones del ejercicio.", "belugaEm_0.png"),
("6. Calcula la aproximación", "Regula Falsi utiliza xr = [A·f(B) − B·f(A)] / [f(B) − f(A)]. Es la intersección con el eje X de la recta que une los puntos extremos.", "belugaEm_0.png"),
("7. Actualiza A o B", "Se evalúa f(A) × f(xr). Si es negativo, B toma xr; si es positivo, A toma xr. Se repite hasta cumplir el error o el máximo de iteraciones.", "belugaEm_1.png"),
("8. Interpreta los resultados", "Consulta la tabla de iteraciones, el procedimiento y la gráfica. La aproximación xr final representa la raíz estimada.", "belugaEm_2.png"),
("¡Tutorial terminado!", "Grafica, valida el intervalo y después aplica la fórmula de Regula Falsi en cada iteración.", "belugaEm_2.png")]),
"newton": ("Método de Newton-Raphson", [
("Bienvenido a Newton-Raphson", "Aprenderemos a aproximar una raíz usando la función, su derivada y una estimación inicial.", "belugaEm_2.png"),
("1. Introduce f(x)", "Escribe la función cuya raíz deseas encontrar. Utiliza la sintaxis matemática admitida por el campo de entrada.", "belugaEm_0.png"),
("2. La derivada se calcula automáticamente", "En esta versión no necesitas escribir f'(x): BelugaCalc obtiene la derivada de la función que ingresaste. Revisa que f(x) esté escrita correctamente antes de continuar.", "belugaEm_0.png"),
("3. Elige el valor inicial", "Introduce x₀ cerca de la raíz que observaste en la gráfica o estimaste en el ejercicio. Un valor inicial inadecuado puede hacer que el método no converja.", "belugaEm_1.png"),
("4. Configura tolerancia e iteraciones", "Indica el error permitido y el máximo de iteraciones. La tolerancia define cuándo detener el proceso por precisión.", "belugaEm_0.png"),
("5. Aplica la fórmula", "La iteración es xₙ₊₁ = xₙ − f(xₙ) / f'(xₙ). El nuevo valor se calcula usando el anterior y la pendiente de la función.", "belugaEm_0.png"),
("6. Revisa condiciones", "Si f'(xₙ) es cero o muy cercana a cero, la división puede fallar o producir un salto grande. También puede ocurrir que el método no converja.", "belugaEm_1.png"),
("7. Analiza la respuesta", "Consulta la tabla, el error y la bitácora. La última aproximación es la raíz estimada; verifica que f(x) sea suficientemente cercana a cero.", "belugaEm_2.png"),
("¡Tutorial terminado!", "Newton-Raphson es rápido cuando el valor inicial es adecuado y la derivada no se anula cerca de la solución.", "belugaEm_2.png")]),
"secante": ("Método de la Secante", [
("Bienvenido al método de la Secante", "Aprenderemos a encontrar una raíz aproximada utilizando dos valores iniciales y una recta secante, sin calcular explícitamente la derivada.", "belugaEm_2.png"),
("1. Introduce la función", "Escribe f(x) en el campo correspondiente, usando operadores y paréntesis correctamente.", "belugaEm_0.png"),
("2. Selecciona dos valores iniciales", "Introduce x₀ y x₁. Es conveniente que estén cerca de la raíz que observaste en la gráfica, aunque no necesariamente deben encerrar un cambio de signo.", "belugaEm_0.png"),
("3. Configura el criterio de parada", "Indica el error permitido y el máximo de iteraciones para controlar cuándo finalizar el cálculo.", "belugaEm_1.png"),
("4. Calcula la siguiente aproximación", "La fórmula es xₙ₊₁ = xₙ − f(xₙ)(xₙ − xₙ₋₁) / [f(xₙ) − f(xₙ₋₁)]. Utiliza los dos valores anteriores para estimar el siguiente.", "belugaEm_0.png"),
("5. Ten cuidado con el denominador", "Si f(xₙ) − f(xₙ₋₁) es cero o muy cercano a cero, el cálculo puede fallar. El método también puede divergir si las aproximaciones iniciales no son adecuadas.", "belugaEm_1.png"),
("6. Revisa las iteraciones", "Observa la tabla y el error aproximado para ver cómo cambian los valores. El proceso termina al alcanzar la tolerancia o el límite de iteraciones.", "belugaEm_0.png"),
("7. Interpreta la raíz", "La última aproximación es la raíz estimada. Comprueba el valor de f(x) y revisa la gráfica para confirmar que la respuesta tenga sentido.", "belugaEm_2.png"),
("¡Tutorial terminado!", "La Secante utiliza dos aproximaciones iniciales y evita calcular la derivada explícitamente.", "belugaEm_2.png")])
}

class TutorialDialog(QDialog):
    def __init__(self, modulo="basica", parent=None):
        super().__init__(parent)
        self.modulo = modulo if modulo in TUTORIALES else "basica"
        self.nombre, self.pasos = TUTORIALES[self.modulo]
        self.indice = 0
        self.assets_dir = Path(__file__).resolve().parent.parent / "assets"
        self.setWindowTitle(f"BelugaCalc - Tutorial: {self.nombre}")
        self.setModal(True)
        self.setFixedSize(900, 550)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        self._crear_ui()
        self._mostrar_paso()

    def _crear_ui(self):
        self.setObjectName("tutorialDialog")
        self.setStyleSheet(f"""
            QDialog#tutorialDialog {{ background:{FONDO}; border:1px solid {BORDE}; border-radius:24px; }}
            QFrame#tarjeta {{ background:{BLANCO}; border:1px solid {BORDE}; border-radius:20px; }}
            QLabel {{ color:{TEXTO}; background:transparent; border:none; }}
            QPushButton {{ background:{AZUL}; color:white; border:1px solid {AZUL}; border-radius:13px; padding:9px 22px; font-size:16px; font-weight:700; }}
            QPushButton:hover {{ background:{AZUL_MEDIO}; }}
            QPushButton#cerrar {{ background:white; color:{AZUL}; border:1px solid {BORDE}; border-radius:22px; padding:0; font-size:29px; font-weight:400; }}
            QPushButton#cerrar:hover {{ background:{CELESTE}; }}
            QProgressBar {{ background:#E3EDF6; border:none; border-radius:5px; height:8px; }}
            QProgressBar::chunk {{ background:{AZUL_MEDIO}; border-radius:5px; }}
        """)
        root = QVBoxLayout(self); root.setContentsMargins(18,18,18,18); root.setSpacing(12)
        header = QHBoxLayout()
        self.lbl_modulo = QLabel(self.nombre); self.lbl_modulo.setStyleSheet(f"color:{AZUL_MEDIO};font-size:12px;font-weight:800;")
        header.addWidget(self.lbl_modulo,1)
        self.btn_cerrar = QPushButton("×"); self.btn_cerrar.setObjectName("cerrar"); self.btn_cerrar.setFixedSize(46,46)
        self.btn_cerrar.setCursor(Qt.CursorShape.PointingHandCursor); self.btn_cerrar.clicked.connect(self.reject)
        header.addWidget(self.btn_cerrar); root.addLayout(header)
        tarjeta = QFrame(); tarjeta.setObjectName("tarjeta"); cuerpo = QVBoxLayout(tarjeta)
        cuerpo.setContentsMargins(28,22,28,20); cuerpo.setSpacing(14)
        self.lbl_titulo = QLabel(); self.lbl_titulo.setWordWrap(True); self.lbl_titulo.setFont(QFont("Segoe UI",22,QFont.Weight.Bold)); cuerpo.addWidget(self.lbl_titulo)
        fila = QHBoxLayout(); fila.setSpacing(22)
        self.lbl_texto = QLabel(); self.lbl_texto.setWordWrap(True); self.lbl_texto.setFont(QFont("Segoe UI",16))
        self.lbl_texto.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter); fila.addWidget(self.lbl_texto,3)
        self.lbl_mascota = QLabel(); self.lbl_mascota.setFixedSize(280,280); self.lbl_mascota.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_mascota.setStyleSheet(f"background:{CELESTE};border:1px solid {BORDE};border-radius:18px;"); fila.addWidget(self.lbl_mascota,2)
        cuerpo.addLayout(fila,1); root.addWidget(tarjeta,1)
        footer = QHBoxLayout(); self.lbl_contador = QLabel(); self.lbl_contador.setStyleSheet(f"color:{AZUL_MEDIO};font-size:12px;font-weight:700;")
        footer.addWidget(self.lbl_contador); footer.addStretch()
        self.progreso = QProgressBar(); self.progreso.setTextVisible(False); self.progreso.setFixedWidth(125); footer.addWidget(self.progreso)
        self.btn_siguiente = QPushButton("Siguiente"); self.btn_siguiente.setMinimumSize(165,48); self.btn_siguiente.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_siguiente.clicked.connect(self._siguiente); footer.addWidget(self.btn_siguiente); root.addLayout(footer)

    def _mostrar_paso(self):
        titulo, texto, imagen = self.pasos[self.indice]
        self.lbl_titulo.setText(titulo); self.lbl_texto.setText(texto)
        self.lbl_contador.setText(f"Paso {self.indice+1} de {len(self.pasos)}")
        self.progreso.setMaximum(len(self.pasos)); self.progreso.setValue(self.indice+1)
        pixmap = QPixmap(str(self.assets_dir / imagen))
        if not pixmap.isNull():
            self.lbl_mascota.setPixmap(pixmap.scaled(self.lbl_mascota.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        else: self.lbl_mascota.setText("BelugaCalc")
        self.btn_siguiente.setText("Finalizar" if self.indice == len(self.pasos)-1 else "Siguiente")

    def _siguiente(self):
        if self.indice >= len(self.pasos)-1: self.accept(); return
        self.indice += 1; self._mostrar_paso()

def mostrar_tutorial(modulo, parent=None):
    return TutorialDialog(modulo, parent).exec()
