"""
ast_nodes.py - Nodos del Arbol de Sintaxis Abstracta (AST) de Nova.

Cada nodo guarda linea y columna para reportar errores semanticos con
ubicacion exacta. El atributo `ty` lo llena el analizador semantico con
el tipo estatico de cada expresion ('int', 'bool', 'string', 'void').
"""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Node:
    line: int = field(default=0, kw_only=True)
    col: int = field(default=0, kw_only=True)


# --- Declaraciones ---

@dataclass
class Program(Node):
    decls: List[Node] = field(default_factory=list)


@dataclass
class Param(Node):
    var_type: str = ""
    name: str = ""


@dataclass
class VarDecl(Node):
    var_type: str = ""
    name: str = ""
    init: Optional[Node] = None


@dataclass
class FunDecl(Node):
    ret_type: str = ""
    name: str = ""
    params: List[Param] = field(default_factory=list)
    body: Optional["Block"] = None


# --- Sentencias ---

@dataclass
class Block(Node):
    stmts: List[Node] = field(default_factory=list)


@dataclass
class Assign(Node):
    name: str = ""
    expr: Optional[Node] = None


@dataclass
class If(Node):
    cond: Optional[Node] = None
    then_block: Optional[Block] = None
    else_block: Optional[Node] = None   # Block, If (else-if) o None


@dataclass
class While(Node):
    cond: Optional[Node] = None
    body: Optional[Block] = None


@dataclass
class Return(Node):
    expr: Optional[Node] = None


@dataclass
class Print(Node):
    expr: Optional[Node] = None


@dataclass
class ExprStmt(Node):
    expr: Optional[Node] = None


# --- Expresiones ---

@dataclass
class Expr(Node):
    ty: Optional[str] = field(default=None, kw_only=True)


@dataclass
class BinOp(Expr):
    op: str = ""
    left: Optional[Node] = None
    right: Optional[Node] = None


@dataclass
class UnOp(Expr):
    op: str = ""
    operand: Optional[Node] = None


@dataclass
class Call(Expr):
    name: str = ""
    args: List[Node] = field(default_factory=list)


@dataclass
class Var(Expr):
    name: str = ""


@dataclass
class Lit(Expr):
    lit_type: str = ""   # 'int' | 'bool' | 'string'
    value: object = None


def dump_ast(node, indent=0):
    """Representacion textual del AST, una linea por nodo."""
    pad = "  " * indent
    lines = []

    def loc(n):
        return f" (L{n.line}:C{n.col})" if getattr(n, "line", 0) else ""

    if isinstance(node, Program):
        lines.append(f"{pad}Program")
        for d in node.decls:
            lines.extend(dump_ast(d, indent + 1))
    elif isinstance(node, FunDecl):
        params = ", ".join(f"{p.var_type} {p.name}" for p in node.params)
        lines.append(f"{pad}FunDecl {node.ret_type} {node.name}({params}){loc(node)}")
        lines.extend(dump_ast(node.body, indent + 1))
    elif isinstance(node, VarDecl):
        lines.append(f"{pad}VarDecl {node.var_type} {node.name}{loc(node)}")
        if node.init:
            lines.extend(dump_ast(node.init, indent + 1))
    elif isinstance(node, Block):
        lines.append(f"{pad}Block")
        for s in node.stmts:
            lines.extend(dump_ast(s, indent + 1))
    elif isinstance(node, Assign):
        lines.append(f"{pad}Assign {node.name}{loc(node)}")
        lines.extend(dump_ast(node.expr, indent + 1))
    elif isinstance(node, If):
        lines.append(f"{pad}If{loc(node)}")
        lines.extend(dump_ast(node.cond, indent + 1))
        lines.append(f"{pad}  Then:")
        lines.extend(dump_ast(node.then_block, indent + 2))
        if node.else_block:
            lines.append(f"{pad}  Else:")
            lines.extend(dump_ast(node.else_block, indent + 2))
    elif isinstance(node, While):
        lines.append(f"{pad}While{loc(node)}")
        lines.extend(dump_ast(node.cond, indent + 1))
        lines.extend(dump_ast(node.body, indent + 1))
    elif isinstance(node, Return):
        lines.append(f"{pad}Return{loc(node)}")
        if node.expr:
            lines.extend(dump_ast(node.expr, indent + 1))
    elif isinstance(node, Print):
        lines.append(f"{pad}Print{loc(node)}")
        lines.extend(dump_ast(node.expr, indent + 1))
    elif isinstance(node, ExprStmt):
        lines.append(f"{pad}ExprStmt")
        lines.extend(dump_ast(node.expr, indent + 1))
    elif isinstance(node, BinOp):
        ty = f" : {node.ty}" if node.ty else ""
        lines.append(f"{pad}BinOp '{node.op}'{ty}{loc(node)}")
        lines.extend(dump_ast(node.left, indent + 1))
        lines.extend(dump_ast(node.right, indent + 1))
    elif isinstance(node, UnOp):
        ty = f" : {node.ty}" if node.ty else ""
        lines.append(f"{pad}UnOp '{node.op}'{ty}{loc(node)}")
        lines.extend(dump_ast(node.operand, indent + 1))
    elif isinstance(node, Call):
        ty = f" : {node.ty}" if node.ty else ""
        lines.append(f"{pad}Call {node.name}(...){ty}{loc(node)}")
        for a in node.args:
            lines.extend(dump_ast(a, indent + 1))
    elif isinstance(node, Var):
        ty = f" : {node.ty}" if node.ty else ""
        lines.append(f"{pad}Var {node.name}{ty}{loc(node)}")
    elif isinstance(node, Lit):
        lines.append(f"{pad}Lit {node.lit_type} {node.value!r}")
    elif node is None:
        lines.append(f"{pad}<vacio>")
    else:
        lines.append(f"{pad}{node!r}")
    return lines
