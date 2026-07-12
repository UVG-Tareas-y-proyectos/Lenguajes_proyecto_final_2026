"""
semantic.py - Fase 1: Analisis semantico de Nova.

Recorre el AST con una tabla de simbolos de ambitos anidados (global ->
funcion -> bloques) y verifica:

  * declaracion antes de uso y no redeclaracion en el mismo ambito
  * verificacion de tipos en operadores, asignaciones e inicializaciones
  * condiciones de if/while de tipo bool
  * llamadas: funcion existente, aridad y tipos de argumentos
  * return compatible con el tipo de la funcion
  * toda funcion no-void retorna en todos los caminos
  * existencia de main() sin parametros
  * avisos: variable sin usar, codigo inalcanzable despues de return

Recolecta TODOS los errores (no se detiene en el primero) y anota cada
expresion con su tipo estatico en `node.ty`.
"""

from dataclasses import dataclass, field
from typing import List, Optional

try:
    from . import ast_nodes as A
    from .errors import CompilerError
except ImportError:
    import ast_nodes as A
    from errors import CompilerError

ERROR = "<error>"   # tipo comodin: evita errores en cascada


@dataclass
class Symbol:
    name: str
    kind: str                 # 'variable' | 'parametro' | 'funcion'
    type: str                 # tipo de la variable o tipo de retorno
    line: int = 0
    col: int = 0
    params: Optional[List[str]] = None   # tipos de parametros (funciones)
    used: bool = False


class Scope:
    def __init__(self, name, level, parent=None):
        self.name = name
        self.level = level
        self.parent = parent
        self.symbols = {}

    def declare(self, sym):
        if sym.name in self.symbols:
            return False
        self.symbols[sym.name] = sym
        return True

    def resolve(self, name):
        scope = self
        while scope:
            if name in scope.symbols:
                return scope.symbols[name]
            scope = scope.parent
        return None


class SemanticAnalyzer:
    NUMERIC_OPS = {"-", "*", "/", "%"}
    RELATIONAL_OPS = {"<", "<=", ">", ">="}
    EQUALITY_OPS = {"==", "!="}
    LOGICAL_OPS = {"&&", "||"}

    def __init__(self):
        self.errors = []
        self.global_scope = Scope("global", 0)
        self.scope = self.global_scope
        self.all_symbols = []      # [(ambito, nivel, Symbol)] para el reporte
        self.current_fun = None
        self._block_counter = 0

    # --- API principal ---

    def analyze(self, program):
        """Retorna la lista de CompilerError (errores y avisos)."""
        # Pase 1: registrar firmas de funciones (permite recursion mutua
        # y llamadas antes de la definicion textual).
        for decl in program.decls:
            if isinstance(decl, A.FunDecl):
                sym = Symbol(decl.name, "funcion", decl.ret_type,
                             decl.line, decl.col,
                             params=[p.var_type for p in decl.params])
                if not self.global_scope.declare(sym):
                    self.error(decl, f"'{decl.name}' ya fue declarado")
                else:
                    self._track(sym)

        # Pase 2: cuerpos de funciones y variables globales en orden.
        for decl in program.decls:
            if isinstance(decl, A.VarDecl):
                self.visit_var_decl(decl)
            else:
                self.visit_fun_decl(decl)

        main = self.global_scope.symbols.get("main")
        if main is None or main.kind != "funcion":
            self.errors.append(CompilerError(
                "semantico", "no se encontro la funcion main()"))
        elif main.params:
            self.error_at(main.line, main.col,
                          "main() no debe recibir parametros")
        if main:
            main.used = True
        return self.errors

    def symbol_table_rows(self):
        """Filas (ambito, nivel, nombre, clase, tipo, linea) para reportes."""
        rows = []
        for scope_name, level, sym in self.all_symbols:
            ty = sym.type
            if sym.kind == "funcion":
                ty = f"({', '.join(sym.params)}) -> {sym.type}"
            rows.append((scope_name, level, sym.name, sym.kind, ty, sym.line))
        return rows

    # --- Utilidades ---

    def error(self, node, msg):
        self.error_at(node.line, node.col, msg)

    def error_at(self, line, col, msg):
        self.errors.append(CompilerError("semantico", msg, line, col))

    def warn(self, node, msg):
        self.errors.append(CompilerError("semantico", msg, node.line,
                                         node.col, severity="warning"))

    def _track(self, sym):
        self.all_symbols.append((self.scope.name, self.scope.level, sym))

    def push_scope(self, name):
        self.scope = Scope(name, self.scope.level + 1, self.scope)

    def pop_scope(self):
        for sym in self.scope.symbols.values():
            if sym.kind == "variable" and not sym.used:
                self.errors.append(CompilerError(
                    "semantico", f"variable '{sym.name}' declarada pero no usada",
                    sym.line, sym.col, severity="warning"))
        self.scope = self.scope.parent

    def declare(self, node, kind, ty):
        sym = Symbol(node.name, kind, ty, node.line, node.col)
        if not self.scope.declare(sym):
            self.error(node, f"'{node.name}' ya fue declarado en este ambito")
            return None
        self._track(sym)
        return sym

    # --- Declaraciones ---

    def visit_var_decl(self, node):
        if node.init is not None:
            init_ty = self.visit_expr(node.init)
            if init_ty not in (node.var_type, ERROR):
                self.error(node, f"no se puede inicializar '{node.name}' de "
                                 f"tipo {node.var_type} con un valor {init_ty}")
        self.declare(node, "variable", node.var_type)

    def visit_fun_decl(self, node):
        self.current_fun = node
        self.push_scope(f"funcion {node.name}")
        for p in node.params:
            sym = Symbol(p.name, "parametro", p.var_type, p.line, p.col)
            if not self.scope.declare(sym):
                self.error(p, f"parametro '{p.name}' duplicado")
            else:
                self._track(sym)
        self.visit_block(node.body, new_scope=False)
        self.pop_scope()

        if node.ret_type != "void" and not self._returns(node.body):
            self.error(node, f"la funcion '{node.name}' de tipo {node.ret_type} "
                             f"no retorna un valor en todos los caminos")
        self.current_fun = None

    # --- Sentencias ---

    def visit_block(self, block, new_scope=True):
        if new_scope:
            self._block_counter += 1
            self.push_scope(f"bloque {self._block_counter}")
        returned = False
        for stmt in block.stmts:
            if returned:
                self.warn(stmt, "codigo inalcanzable despues de return")
                returned = False   # un solo aviso por bloque
            self.visit_stmt(stmt)
            if isinstance(stmt, A.Return):
                returned = True
        if new_scope:
            self.pop_scope()

    def visit_stmt(self, stmt):
        if isinstance(stmt, A.VarDecl):
            self.visit_var_decl(stmt)
        elif isinstance(stmt, A.Assign):
            self.visit_assign(stmt)
        elif isinstance(stmt, A.If):
            self.visit_if(stmt)
        elif isinstance(stmt, A.While):
            cond_ty = self.visit_expr(stmt.cond)
            if cond_ty not in ("bool", ERROR):
                self.error(stmt, f"la condicion del while debe ser bool, "
                                 f"no {cond_ty}")
            self.visit_block(stmt.body)
        elif isinstance(stmt, A.Return):
            self.visit_return(stmt)
        elif isinstance(stmt, A.Print):
            ty = self.visit_expr(stmt.expr)
            if ty == "void":
                self.error(stmt, "print() no acepta expresiones void")
        elif isinstance(stmt, A.ExprStmt):
            self.visit_expr(stmt.expr)
        elif isinstance(stmt, A.Block):
            self.visit_block(stmt)

    def visit_assign(self, stmt):
        expr_ty = self.visit_expr(stmt.expr)
        sym = self.scope.resolve(stmt.name)
        if sym is None:
            self.error(stmt, f"variable '{stmt.name}' no declarada")
            return
        if sym.kind == "funcion":
            self.error(stmt, f"'{stmt.name}' es una funcion, no una variable")
            return
        sym.used = True
        if expr_ty not in (sym.type, ERROR):
            self.error(stmt, f"no se puede asignar {expr_ty} a "
                             f"'{stmt.name}' de tipo {sym.type}")

    def visit_if(self, stmt):
        cond_ty = self.visit_expr(stmt.cond)
        if cond_ty not in ("bool", ERROR):
            self.error(stmt, f"la condicion del if debe ser bool, no {cond_ty}")
        self.visit_block(stmt.then_block)
        if isinstance(stmt.else_block, A.If):
            self.visit_if(stmt.else_block)
        elif isinstance(stmt.else_block, A.Block):
            self.visit_block(stmt.else_block)

    def visit_return(self, stmt):
        fun = self.current_fun
        if stmt.expr is None:
            if fun.ret_type != "void":
                self.error(stmt, f"la funcion '{fun.name}' debe retornar "
                                 f"un valor {fun.ret_type}")
            return
        ty = self.visit_expr(stmt.expr)
        if fun.ret_type == "void":
            self.error(stmt, f"la funcion void '{fun.name}' no puede "
                             f"retornar un valor")
        elif ty not in (fun.ret_type, ERROR):
            self.error(stmt, f"return de tipo {ty} en funcion "
                             f"'{fun.name}' de tipo {fun.ret_type}")

    # --- Analisis de retorno en todos los caminos ---

    def _returns(self, node):
        if isinstance(node, A.Block):
            return any(self._returns(s) for s in node.stmts)
        if isinstance(node, A.Return):
            return True
        if isinstance(node, A.If):
            if node.else_block is None:
                return False
            return self._returns(node.then_block) and self._returns(node.else_block)
        return False   # while no garantiza ejecutarse

    # --- Expresiones: retornan el tipo y lo anotan en node.ty ---

    def visit_expr(self, node):
        ty = self._type_of(node)
        if isinstance(node, A.Expr):
            node.ty = ty
        return ty

    def _type_of(self, node):
        if isinstance(node, A.Lit):
            return node.lit_type
        if isinstance(node, A.Var):
            sym = self.scope.resolve(node.name)
            if sym is None:
                self.error(node, f"variable '{node.name}' no declarada")
                return ERROR
            if sym.kind == "funcion":
                self.error(node, f"'{node.name}' es una funcion; "
                                 f"para llamarla use {node.name}(...)")
                return ERROR
            sym.used = True
            return sym.type
        if isinstance(node, A.Call):
            return self._type_of_call(node)
        if isinstance(node, A.UnOp):
            ty = self.visit_expr(node.operand)
            if node.op == "!":
                if ty not in ("bool", ERROR):
                    self.error(node, f"el operador '!' requiere bool, no {ty}")
                return "bool"
            if ty not in ("int", ERROR):
                self.error(node, f"el operador '-' unario requiere int, no {ty}")
            return "int"
        if isinstance(node, A.BinOp):
            return self._type_of_binop(node)
        return ERROR

    def _type_of_binop(self, node):
        lt = self.visit_expr(node.left)
        rt = self.visit_expr(node.right)
        op = node.op

        if "void" in (lt, rt):
            self.error(node, "no puede usarse el valor de una expresion void")
            return ERROR
        if ERROR in (lt, rt):
            return ERROR

        if op == "+":
            if lt == rt == "int":
                return "int"
            if lt == rt == "string":
                return "string"
            self.error(node, f"'+' no aplica entre {lt} y {rt}")
            return ERROR
        if op in self.NUMERIC_OPS:
            if lt == rt == "int":
                return "int"
            self.error(node, f"'{op}' requiere operandos int ({lt} y {rt})")
            return ERROR
        if op in self.RELATIONAL_OPS:
            if lt == rt == "int":
                return "bool"
            self.error(node, f"'{op}' requiere operandos int ({lt} y {rt})")
            return ERROR
        if op in self.EQUALITY_OPS:
            if lt == rt:
                return "bool"
            self.error(node, f"'{op}' no puede comparar {lt} con {rt}")
            return ERROR
        if op in self.LOGICAL_OPS:
            if lt == rt == "bool":
                return "bool"
            self.error(node, f"'{op}' requiere operandos bool ({lt} y {rt})")
            return ERROR
        return ERROR

    def _type_of_call(self, node):
        arg_types = [self.visit_expr(a) for a in node.args]
        sym = self.scope.resolve(node.name)
        if sym is None:
            self.error(node, f"funcion '{node.name}' no declarada")
            return ERROR
        if sym.kind != "funcion":
            self.error(node, f"'{node.name}' no es una funcion")
            return ERROR
        sym.used = True
        if len(arg_types) != len(sym.params):
            self.error(node, f"'{node.name}' espera {len(sym.params)} "
                             f"argumento(s) y recibe {len(arg_types)}")
            return sym.type
        for i, (expected, got) in enumerate(zip(sym.params, arg_types), 1):
            if got not in (expected, ERROR):
                self.error(node, f"argumento {i} de '{node.name}': "
                                 f"se esperaba {expected}, llego {got}")
        return sym.type
