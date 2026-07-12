"""
tac.py - Fase 2: Generacion de codigo intermedio de tres direcciones (TAC).

Cada funcion se traduce a una secuencia lineal de cuadruplas con
temporales (t1, t2, ...) y etiquetas (L1, L2, ...). Los operadores
logicos && y || se generan con evaluacion de cortocircuito (saltos).
Las variables globales se inicializan en la pseudo-funcion `_globals`,
que la VM ejecuta antes de main().

Operandos:
  * str          -> nombre de variable, parametro o temporal
  * Const(v)     -> constante (int, bool o string de Python)
"""

from dataclasses import dataclass

try:
    from . import ast_nodes as A
except ImportError:
    import ast_nodes as A


@dataclass(frozen=True)
class Const:
    value: object

    def __repr__(self):
        if isinstance(self.value, bool):
            return "true" if self.value else "false"
        if isinstance(self.value, str):
            return f'"{self.value}"'
        return str(self.value)


@dataclass
class Instr:
    """Cuadrupla generica: el significado depende de op.

    op        dst      a        b
    'fun'     nombre   params   ret_type   (encabezado de funcion)
    'endfun'  -        -        -
    '='       destino  fuente   -          (copia o constante)
    'bin'     destino  izq      der        (extra: oper aritm/logico)
    'un'      destino  operando -          (extra: '-' o '!')
    'label'   nombre   -        -
    'goto'    etiqueta -        -
    'ifz'     etiqueta cond     -          (salta si cond es falso/0)
    'param'   -        valor    -
    'call'    destino  nombre   n_args     (extra: tipo de retorno)
    'ret'     -        valor|None -
    'print'   -        valor    -
    """
    op: str
    dst: object = None
    a: object = None
    b: object = None
    extra: object = None

    def __repr__(self):
        def f(x):
            return repr(x) if isinstance(x, Const) else str(x)

        if self.op == "fun":
            params = ", ".join(self.a)
            return f"fun {self.dst}({params}):"
        if self.op == "endfun":
            return "endfun"
        if self.op == "=":
            return f"    {self.dst} = {f(self.a)}"
        if self.op == "bin":
            return f"    {self.dst} = {f(self.a)} {self.extra} {f(self.b)}"
        if self.op == "un":
            return f"    {self.dst} = {self.extra}{f(self.a)}"
        if self.op == "label":
            return f"  {self.dst}:"
        if self.op == "goto":
            return f"    goto {self.dst}"
        if self.op == "ifz":
            return f"    ifz {f(self.a)} goto {self.dst}"
        if self.op == "param":
            return f"    param {f(self.a)}"
        if self.op == "call":
            call = f"call {self.a}, {self.b}"
            return f"    {self.dst} = {call}" if self.dst else f"    {call}"
        if self.op == "ret":
            return f"    ret {f(self.a)}" if self.a is not None else "    ret"
        if self.op == "print":
            return f"    print {f(self.a)}"
        return f"    {self.op} {self.dst} {self.a} {self.b}"


def render(code):
    return "\n".join(repr(i) for i in code)


class TACGenerator:
    def __init__(self):
        self.code = []
        self.temp_count = 0
        self.label_count = 0
        self.globals = set()

    def generate(self, program):
        """Retorna (lista de Instr, set de nombres globales)."""
        global_inits = [d for d in program.decls if isinstance(d, A.VarDecl)]
        for d in global_inits:
            self.globals.add(d.name)

        self.emit("fun", "_globals", [], "void")
        for d in global_inits:
            value = self.expr(d.init) if d.init is not None \
                else self.default_value(d.var_type)
            self.emit("=", d.name, value)
        self.emit("ret")
        self.emit("endfun")

        for d in program.decls:
            if isinstance(d, A.FunDecl):
                self.fun_decl(d)
        return self.code, self.globals

    # --- utilidades ---

    def emit(self, op, dst=None, a=None, b=None, extra=None):
        self.code.append(Instr(op, dst, a, b, extra))

    def new_temp(self):
        self.temp_count += 1
        return f"t{self.temp_count}"

    def new_label(self):
        self.label_count += 1
        return f"L{self.label_count}"

    # --- declaraciones y sentencias ---

    def fun_decl(self, node):
        self.temp_count = 0
        self.emit("fun", node.name, [p.name for p in node.params], node.ret_type)
        self.block(node.body)
        # ret implicito al final (funciones void o caminos ya validados)
        self.emit("ret")
        self.emit("endfun")

    def block(self, block):
        for stmt in block.stmts:
            self.stmt(stmt)

    @staticmethod
    def default_value(var_type):
        return Const({"int": 0, "bool": False, "string": ""}[var_type])

    def stmt(self, stmt):
        if isinstance(stmt, A.VarDecl):
            # sin inicializador: valor por defecto, asi el local existe en el
            # frame antes de usarse (y el shadowing de globales es correcto)
            value = self.expr(stmt.init) if stmt.init is not None \
                else self.default_value(stmt.var_type)
            self.emit("=", stmt.name, value)
        elif isinstance(stmt, A.Assign):
            self.emit("=", stmt.name, self.expr(stmt.expr))
        elif isinstance(stmt, A.If):
            self.if_stmt(stmt)
        elif isinstance(stmt, A.While):
            start, end = self.new_label(), self.new_label()
            self.emit("label", start)
            self.emit("ifz", end, self.expr(stmt.cond))
            self.block(stmt.body)
            self.emit("goto", start)
            self.emit("label", end)
        elif isinstance(stmt, A.Return):
            value = self.expr(stmt.expr) if stmt.expr is not None else None
            self.emit("ret", a=value)
        elif isinstance(stmt, A.Print):
            self.emit("print", a=self.expr(stmt.expr))
        elif isinstance(stmt, A.ExprStmt):
            self.expr(stmt.expr)
        elif isinstance(stmt, A.Block):
            self.block(stmt)

    def if_stmt(self, stmt):
        else_label = self.new_label()
        self.emit("ifz", else_label, self.expr(stmt.cond))
        self.block(stmt.then_block)
        if stmt.else_block is None:
            self.emit("label", else_label)
            return
        end_label = self.new_label()
        self.emit("goto", end_label)
        self.emit("label", else_label)
        if isinstance(stmt.else_block, A.If):
            self.if_stmt(stmt.else_block)
        else:
            self.block(stmt.else_block)
        self.emit("label", end_label)

    # --- expresiones: retornan el operando con el resultado ---

    def expr(self, node):
        if isinstance(node, A.Lit):
            return Const(node.value)
        if isinstance(node, A.Var):
            return node.name
        if isinstance(node, A.UnOp):
            t = self.new_temp()
            self.emit("un", t, self.expr(node.operand), extra=node.op)
            return t
        if isinstance(node, A.BinOp):
            if node.op in ("&&", "||"):
                return self.short_circuit(node)
            t = self.new_temp()
            left = self.expr(node.left)
            right = self.expr(node.right)
            self.emit("bin", t, left, right, extra=node.op)
            return t
        if isinstance(node, A.Call):
            args = [self.expr(a) for a in node.args]
            for a in args:
                self.emit("param", a=a)
            ret_type = getattr(node, "ty", None)
            dst = self.new_temp() if ret_type not in ("void", None) else None
            self.emit("call", dst, node.name, len(args), extra=ret_type)
            return dst
        raise ValueError(f"expresion no soportada: {node!r}")

    def short_circuit(self, node):
        """&& y || con saltos: el operando derecho solo se evalua si hace falta."""
        t = self.new_temp()
        skip, end = self.new_label(), self.new_label()
        left = self.expr(node.left)
        if node.op == "&&":
            self.emit("ifz", skip, left)          # izq falso -> resultado falso
            self.emit("=", t, self.expr(node.right))
            self.emit("goto", end)
            self.emit("label", skip)
            self.emit("=", t, Const(False))
        else:
            self.emit("ifz", skip, left)          # izq falso -> evaluar der
            self.emit("=", t, Const(True))
            self.emit("goto", end)
            self.emit("label", skip)
            self.emit("=", t, self.expr(node.right))
        self.emit("label", end)
        return t
