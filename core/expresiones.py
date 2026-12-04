"""Analizador matemático común y seguro para los métodos numéricos de BelugaCalc.

Acepta ecuaciones completas, notación de calculadora, multiplicación implícita,
funciones trigonométricas/logarítmicas y potencias compuestas.
"""
import ast
import io
import math
import re
import tokenize

import sympy as sp
from sympy.core.sympify import SympifyError

X = sp.Symbol("x", real=True)
FUNCTIONS = {
    "sin": sp.sin, "cos": sp.cos, "tan": sp.tan,
    "asin": sp.asin, "acos": sp.acos, "atan": sp.atan,
    "sqrt": sp.sqrt, "log": sp.log, "ln": sp.log,
    "exp": sp.exp, "abs": sp.Abs,
}
CONSTANTS = {"pi": sp.pi, "e": sp.E}


def normalizar_texto(texto: str) -> str:
    if not isinstance(texto, str) or not texto.strip():
        raise ValueError("Debes ingresar una ecuación o función matemática.")
    s = texto.strip().lower()
    s = (s.replace("−", "-").replace("×", "*").replace("·", "*")
           .replace("÷", "/").replace("π", "pi").replace("√", "sqrt"))
    s = s.replace("sen(", "sin(").replace("ln(", "log(")
    # En la guía, e( ... ) representa exponencial e^( ... ); aceptar ambas notaciones.
    s = re.sub(r"\be\s*\(", "exp(", s)
    # Algunos documentos usan punto como multiplicación: x.e(-x).
    s = re.sub(r"(?<=[0-9x)])\.(?=(?:exp|sin|cos|tan|sqrt|log|abs)\()", "*", s)
    s = s.replace("^", "**")
    supers = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")
    s = re.sub(r"([a-z0-9)]+)([⁰¹²³⁴⁵⁶⁷⁸⁹]+)",
               lambda m: f"({m.group(1)})**{m.group(2).translate(supers)}", s)
    # Reconocer la ecuación como diferencia de sus dos miembros.
    if s.count("=") > 1:
        raise ValueError("Solo se admite un signo igual por ecuación.")
    if "=" in s:
        izquierda, derecha = s.split("=", 1)
        if not izquierda.strip() or not derecha.strip():
            raise ValueError("La ecuación debe tener expresiones a ambos lados del signo =.")
        s = f"({izquierda})-({derecha})"
    # Tokenizar para insertar multiplicaciones implícitas sin convertir f(x) en f*(x).
    try:
        toks = list(tokenize.generate_tokens(io.StringIO(s).readline))
        significativos = [t for t in toks if t.type not in (tokenize.ENCODING, tokenize.ENDMARKER, tokenize.NEWLINE, tokenize.NL)]
        out = []
        for i, tok in enumerate(significativos):
            if i:
                prev = significativos[i - 1]
                prev_end = prev.type in (tokenize.NUMBER, tokenize.NAME) or prev.string == ")"
                curr_start = tok.type in (tokenize.NUMBER, tokenize.NAME) or tok.string == "("
                function_call = prev.type == tokenize.NAME and tok.string == "(" and prev.string in FUNCTIONS
                constant_or_variable = prev.type == tokenize.NAME and prev.string in (*CONSTANTS, "x")
                if prev_end and curr_start and not function_call:
                    # Evita separar operadores/nombres de funciones y solo multiplica factores contiguos.
                    if not (prev.type == tokenize.NAME and tok.type == tokenize.NAME and not constant_or_variable):
                        out.append("*")
            out.append(tok.string)
        s = "".join(out)
    except tokenize.TokenError as exc:
        raise ValueError("La expresión tiene paréntesis o caracteres incompletos.") from exc
    return s


def _ast_to_sympy(node):
    if isinstance(node, ast.Expression):
        return _ast_to_sympy(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return sp.Rational(str(node.value))
    if isinstance(node, ast.Name):
        if node.id == "x": return X
        if node.id in CONSTANTS: return CONSTANTS[node.id]
        raise ValueError(f"Nombre no permitido: {node.id}.")
    if isinstance(node, ast.BinOp):
        a, b = _ast_to_sympy(node.left), _ast_to_sympy(node.right)
        ops = {ast.Add: lambda: a+b, ast.Sub: lambda: a-b,
               ast.Mult: lambda: a*b, ast.Div: lambda: a/b,
               ast.Pow: lambda: a**b, ast.Mod: lambda: sp.Mod(a,b)}
        for typ, fn in ops.items():
            if isinstance(node.op, typ): return fn()
        raise ValueError("Operador no permitido.")
    if isinstance(node, ast.UnaryOp):
        v = _ast_to_sympy(node.operand)
        if isinstance(node.op, ast.UAdd): return v
        if isinstance(node.op, ast.USub): return -v
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        name = node.func.id
        if name not in FUNCTIONS or node.keywords or len(node.args) != 1:
            raise ValueError(f"Función no permitida o argumentos incorrectos: {name}.")
        return FUNCTIONS[name](_ast_to_sympy(node.args[0]))
    raise ValueError("La expresión contiene una operación no permitida.")


def preparar_funcion(expresion):
    texto = normalizar_texto(expresion)
    try:
        simb = _ast_to_sympy(ast.parse(texto, mode="eval"))
    except (SyntaxError, TypeError, ZeroDivisionError, SympifyError) as exc:
        raise ValueError("No se pudo interpretar la ecuación. Revisa paréntesis, operadores y funciones.") from exc
    if simb.free_symbols - {X}:
        raise ValueError("La función solo puede contener la variable x.")
    numeric = sp.lambdify(X, simb, modules=["math"])
    def f(value):
        try: result = float(numeric(float(value)))
        except (ValueError, TypeError, ZeroDivisionError, OverflowError) as exc:
            raise ValueError(f"No se puede evaluar la función en x={value:.10g}; revisa el dominio.") from exc
        if not math.isfinite(result):
            raise ValueError(f"La función no produce un valor real finito en x={value:.10g}.")
        return result
    return simb, f


def buscar_intervalos(expresion, x_min=-10, x_max=10, muestras=2000, max_intervalos=12):
    """Encuentra candidatos por cambio de signo, evitando saltos y discontinuidades.

    Devuelve lista de diccionarios {a,b,fa,fb,raiz_aprox}; son candidatos que
    deben validarse con continuidad antes de ejecutar Bisección/Regula Falsi.
    """
    simb, f = preparar_funcion(expresion)
    x_min, x_max = float(x_min), float(x_max)
    if not (math.isfinite(x_min) and math.isfinite(x_max) and x_min < x_max):
        raise ValueError("El rango de búsqueda debe ser finito y tener mínimo menor que máximo.")
    if muestras < 50: muestras = 50
    # La comprobación simbólica de continuidad se reserva para el intervalo
    # elegido por el usuario; evaluar pertenencia al dominio en miles de puntos
    # puede volver muy lenta la búsqueda. Aquí descartamos puntos no evaluables
    # y los métodos cerrados vuelven a validar continuidad antes de iterar.
    step = (x_max-x_min)/int(muestras)
    candidates = []
    prev_x = prev_y = None
    for i in range(int(muestras)+1):
        x = x_min + i*step
        try:
            y = f(x)
        except (ValueError, TypeError, OverflowError):
            prev_x = prev_y = None
            continue
        if abs(y) < 1e-12:
            # Si la raíz cae en un punto de la malla, construir el intervalo
            # desde el lado donde la función sí está definida. No expandir
            # automáticamente a ambos lados: una raíz puede estar en la
            # frontera del dominio (por ejemplo, una raíz cuadrada).
            vecinos = []
            for aa, bb in ((max(x_min, x-step), x), (x, min(x_max, x+step))):
                if aa >= bb:
                    continue
                try:
                    faa, fbb = f(aa), f(bb)
                    # El extremo x es la raíz; el otro extremo debe pertenecer
                    # al dominio y el tramo debe ser continuo.
                    if abs(fbb) < 1e-12 or abs(faa) < 1e-12:
                        vecinos.append((aa, bb, faa, fbb))
                except Exception:
                    continue
            if vecinos:
                # Preferir el tramo con mayor distancia al extremo del dominio
                # solo cuando ambos lados sean válidos; en empate, el izquierdo.
                aa, bb, faa, fbb = vecinos[0]
                candidates.append({"a":aa,"b":bb,"fa":faa,"fb":fbb,"raiz_aprox":x, "raiz_en_extremo":True})
        elif prev_x is not None and prev_y*y < 0:
            # Rechaza posibles discontinuidades: bisección de prueba debe acercarse a un cero real.
            mid = (prev_x+x)/2
            try:
                ym = f(mid)
                if max(abs(prev_y),abs(y),abs(ym)) < 1e8 and abs(ym) < max(abs(prev_y),abs(y))*1.5:
                    candidates.append({"a":prev_x,"b":x,"fa":prev_y,"fb":y,"raiz_aprox":mid})
            except Exception: pass
        prev_x, prev_y = x, y
    # Quitar duplicados cercanos, manteniendo los intervalos más estrechos.
    unique=[]
    for c in candidates:
        if not unique or abs(c["raiz_aprox"]-unique[-1]["raiz_aprox"]) > step*2:
            unique.append(c)
    return unique[:max_intervalos]


def buscar_aproximaciones_iniciales(expresion, x_min=-10, x_max=10, muestras=600, max_candidatos=10):
    """Sugiere puntos iniciales para Newton y Secante.

    Primero aprovecha intervalos con cambio de signo. También inspecciona mínimos
    locales de |f(x)| para advertir posibles raíces tangenciales; estos últimos
    son candidatos y no se presentan como raíces garantizadas.
    """
    simb, f = preparar_funcion(expresion)
    x_min, x_max = float(x_min), float(x_max)
    if not (math.isfinite(x_min) and math.isfinite(x_max) and x_min < x_max):
        raise ValueError("El rango de búsqueda debe ser finito y tener mínimo menor que máximo.")
    muestras = max(100, int(muestras))
    paso = (x_max - x_min) / muestras
    candidatos = []

    # Raíces con cambio de signo: las aproximaciones son más confiables.
    for item in buscar_intervalos(expresion, x_min, x_max, muestras=muestras, max_intervalos=max_candidatos):
        a, b = item["a"], item["b"]
        candidatos.append({"x0": item["raiz_aprox"], "x1": b if abs(f(b)) < abs(f(a)) else a,
                           "a": a, "b": b, "residuo_estimado": abs(f(item["raiz_aprox"])),
                           "tipo": "Cambio de signo", "confianza": "Alta"})

    # Candidatos tangenciales: mínimo local de |f|, sujeto a revisión del residuo.
    prev = []
    for i in range(muestras + 1):
        x = x_min + i * paso
        try:
            y = abs(f(x))
            if math.isfinite(y): prev.append((x, y))
            else: prev.append((x, math.inf))
        except Exception:
            prev.append((x, math.inf))
    for i in range(1, len(prev)-1):
        x, y = prev[i]
        if y <= prev[i-1][1] and y <= prev[i+1][1] and math.isfinite(y):
            if y <= 1e-3:
                candidatos.append({"x0": x, "x1": x + paso, "a": x-paso, "b": x+paso,
                                   "residuo_estimado": y, "tipo": "Posible raíz tangencial",
                                   "confianza": "Revisar residuo"})

    candidatos.sort(key=lambda c: (c["residuo_estimado"], 0 if c["tipo"] == "Cambio de signo" else 1))
    unicos = []
    for c in candidatos:
        if all(abs(c["x0"] - u["x0"]) > paso * 3 for u in unicos):
            unicos.append(c)
        if len(unicos) >= max_candidatos:
            break
    return unicos
