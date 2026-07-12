"""
frontend.py - Frontend del compilador Nova.

Integra las herramientas del curso anterior:
  - YALex genera el analizador lexico (regex -> NFA -> DFA minimizado).
  - YAPar construye la tabla LALR(1) de la gramatica.

Sobre esa tabla se ejecuta un shift-reduce con PILA DE VALORES: cada
reduccion invoca una accion semantica que construye el nodo AST de la
produccion. La tabla LALR y el lexer se cachean en `generated/` con hash
del archivo fuente para no reconstruirlos en cada corrida.
"""

import contextlib
import hashlib
import importlib.util
import io
import pickle
import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
for _p in ("src", "src/yalex", "src/yapar", "src/shared"):
    _v = str(PROJECT_ROOT / _p)
    if _v not in sys.path:
        sys.path.insert(0, _v)

try:
    from .ast_nodes import (Program, VarDecl, FunDecl, Param, Block, Assign,
                            If, While, Return, Print, ExprStmt, BinOp, UnOp,
                            Call, Var, Lit)
    from .errors import CompilerError
except ImportError:
    from ast_nodes import (Program, VarDecl, FunDecl, Param, Block, Assign,
                           If, While, Return, Print, ExprStmt, BinOp, UnOp,
                           Call, Var, Lit)
    from errors import CompilerError

YAL_PATH = PROJECT_ROOT / "examples" / "nova" / "nova.yal"
YALP_PATH = PROJECT_ROOT / "examples" / "nova" / "nova.yalp"
GEN_DIR = PROJECT_ROOT / "generated"

TYPE_MAP = {"TINT": "int", "TBOOL": "bool", "TSTRING": "string", "TVOID": "void"}


def _md5(text):
    return hashlib.md5(text.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# Acciones semanticas: (cabeza, cuerpo) -> funcion(children) -> valor
# `children` trae un valor por simbolo del cuerpo: Token para terminales,
# nodo/lista para no terminales. Producciones sin accion registrada hacen
# passthrough del unico hijo.
# ---------------------------------------------------------------------------

BUILDERS = {}


def rule(head, *body):
    def deco(fn):
        BUILDERS[(head, tuple(body))] = fn
        return fn
    return deco


def _binop(c):
    return BinOp(op=c[1].value, left=c[0], right=c[2], line=c[1].line, col=c[1].col)


def _first_list(c):
    return [c[0]]


def _append_list(c):
    return c[0] + [c[-1]]


def _empty(_c):
    return []


rule("program", "decl_list")(lambda c: Program(decls=c[0]))
rule("decl_list", "decl_list", "decl")(_append_list)
rule("decl_list", "decl")(_first_list)

rule("var_decl", "type", "ID", "SEMI")(
    lambda c: VarDecl(var_type=TYPE_MAP[c[0].type], name=c[1].value,
                      line=c[1].line, col=c[1].col))
rule("var_decl", "type", "ID", "ASSIGN", "expr", "SEMI")(
    lambda c: VarDecl(var_type=TYPE_MAP[c[0].type], name=c[1].value, init=c[3],
                      line=c[1].line, col=c[1].col))

rule("fun_decl", "type", "ID", "LPAREN", "params", "RPAREN", "block")(
    lambda c: FunDecl(ret_type=TYPE_MAP[c[0].type], name=c[1].value,
                      params=c[3], body=c[5], line=c[1].line, col=c[1].col))
rule("fun_decl", "TVOID", "ID", "LPAREN", "params", "RPAREN", "block")(
    lambda c: FunDecl(ret_type="void", name=c[1].value,
                      params=c[3], body=c[5], line=c[1].line, col=c[1].col))

rule("params", "ε")(_empty)
rule("param_list", "param_list", "COMMA", "param")(_append_list)
rule("param_list", "param")(_first_list)
rule("param", "type", "ID")(
    lambda c: Param(var_type=TYPE_MAP[c[0].type], name=c[1].value,
                    line=c[1].line, col=c[1].col))

rule("block", "LBRACE", "stmt_list", "RBRACE")(
    lambda c: Block(stmts=c[1], line=c[0].line, col=c[0].col))
rule("stmt_list", "stmt_list", "stmt")(_append_list)
rule("stmt_list", "ε")(_empty)

rule("stmt", "ID", "ASSIGN", "expr", "SEMI")(
    lambda c: Assign(name=c[0].value, expr=c[2], line=c[0].line, col=c[0].col))
rule("stmt", "RETURN", "expr", "SEMI")(
    lambda c: Return(expr=c[1], line=c[0].line, col=c[0].col))
rule("stmt", "RETURN", "SEMI")(
    lambda c: Return(line=c[0].line, col=c[0].col))
rule("stmt", "PRINT", "LPAREN", "expr", "RPAREN", "SEMI")(
    lambda c: Print(expr=c[2], line=c[0].line, col=c[0].col))
rule("stmt", "expr", "SEMI")(
    lambda c: ExprStmt(expr=c[0], line=getattr(c[0], "line", 0),
                       col=getattr(c[0], "col", 0)))

rule("if_stmt", "IF", "LPAREN", "expr", "RPAREN", "block")(
    lambda c: If(cond=c[2], then_block=c[4], line=c[0].line, col=c[0].col))
rule("if_stmt", "IF", "LPAREN", "expr", "RPAREN", "block", "ELSE", "block")(
    lambda c: If(cond=c[2], then_block=c[4], else_block=c[6],
                 line=c[0].line, col=c[0].col))
rule("if_stmt", "IF", "LPAREN", "expr", "RPAREN", "block", "ELSE", "if_stmt")(
    lambda c: If(cond=c[2], then_block=c[4], else_block=c[6],
                 line=c[0].line, col=c[0].col))

rule("while_stmt", "WHILE", "LPAREN", "expr", "RPAREN", "block")(
    lambda c: While(cond=c[2], body=c[4], line=c[0].line, col=c[0].col))

for _head, _op, _sub in (
    ("or_expr", "OR", "and_expr"),
    ("and_expr", "AND", "eq_expr"),
    ("eq_expr", "EQ", "rel_expr"), ("eq_expr", "NE", "rel_expr"),
    ("rel_expr", "LT", "add_expr"), ("rel_expr", "LE", "add_expr"),
    ("rel_expr", "GT", "add_expr"), ("rel_expr", "GE", "add_expr"),
    ("add_expr", "PLUS", "mul_expr"), ("add_expr", "MINUS", "mul_expr"),
    ("mul_expr", "STAR", "unary"), ("mul_expr", "SLASH", "unary"),
    ("mul_expr", "MOD", "unary"),
):
    rule(_head, _head, _op, _sub)(_binop)

rule("unary", "NOT", "unary")(
    lambda c: UnOp(op="!", operand=c[1], line=c[0].line, col=c[0].col))
rule("unary", "MINUS", "unary")(
    lambda c: UnOp(op="-", operand=c[1], line=c[0].line, col=c[0].col))

rule("primary", "LPAREN", "expr", "RPAREN")(lambda c: c[1])
rule("primary", "ID")(
    lambda c: Var(name=c[0].value, line=c[0].line, col=c[0].col))
rule("primary", "NUM")(
    lambda c: Lit(lit_type="int", value=int(c[0].value),
                  line=c[0].line, col=c[0].col))
rule("primary", "STR")(
    lambda c: Lit(lit_type="string", value=c[0].value[1:-1],
                  line=c[0].line, col=c[0].col))
rule("primary", "TRUE")(
    lambda c: Lit(lit_type="bool", value=True, line=c[0].line, col=c[0].col))
rule("primary", "FALSE")(
    lambda c: Lit(lit_type="bool", value=False, line=c[0].line, col=c[0].col))

rule("call", "ID", "LPAREN", "args", "RPAREN")(
    lambda c: Call(name=c[0].value, args=c[2], line=c[0].line, col=c[0].col))
rule("args", "ε")(_empty)
rule("arg_list", "arg_list", "COMMA", "expr")(_append_list)
rule("arg_list", "expr")(_first_list)


# ---------------------------------------------------------------------------
# Frontend: lexer generado + tabla LALR cacheada + parser con valores
# ---------------------------------------------------------------------------

class NovaFrontend:
    def __init__(self, yal_path=YAL_PATH, yalp_path=YALP_PATH, gen_dir=GEN_DIR):
        self.yal_path = Path(yal_path)
        self.yalp_path = Path(yalp_path)
        self.gen_dir = Path(gen_dir)
        self.gen_dir.mkdir(exist_ok=True)
        self.lexer = self._ensure_lexer()
        self.action, self.goto, self.productions = self._ensure_table()

    # --- Lexer generado por YALex, regenerado solo si cambia el .yal ---

    def _ensure_lexer(self):
        from yalex.yalex_gen import YALexEngine

        yal_text = self.yal_path.read_text(encoding="utf-8")
        out = self.gen_dir / "nova_lexer.py"
        stamp = self.gen_dir / "nova_lexer.hash"
        digest = _md5(yal_text)
        if not out.exists() or not stamp.exists() or stamp.read_text() != digest:
            with contextlib.redirect_stdout(io.StringIO()):
                YALexEngine().compile(str(self.yal_path), str(out))
            stamp.write_text(digest)
        spec = importlib.util.spec_from_file_location("nova_lexer", out)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    # --- Tabla LALR construida por YAPar, cacheada por hash del .yalp ---

    def _ensure_table(self):
        yalp_text = self.yalp_path.read_text(encoding="utf-8")
        digest = _md5(yalp_text)
        # Cache local generado por este mismo programa (no es entrada externa);
        # pickle es seguro aqui y necesario porque las claves son tuplas.
        cache = self.gen_dir / "nova_table.pkl"
        if cache.exists():
            try:
                data = pickle.loads(cache.read_bytes())
                if data.get("hash") == digest:
                    return data["action"], data["goto"], data["productions"]
            except Exception:
                pass

        from yapar.yapar_parser import YAParParser
        from yapar.first_follow import compute_first
        from yapar.lalr_table import LALRTable

        grammar = YAParParser().parse_file(str(self.yalp_path))
        table = LALRTable(grammar)
        table.build_lalr_full(compute_first(grammar))
        if table.conflicts:
            raise ValueError(f"La gramatica tiene {len(table.conflicts)} "
                             f"conflicto(s) LALR: {table.conflicts[:3]}")
        productions = [(p.head, list(p.body)) for p in grammar.productions]
        cache.write_bytes(pickle.dumps({
            "hash": digest, "action": table.action,
            "goto": table.goto_table, "productions": productions,
        }))
        return table.action, table.goto_table, productions

    # --- Fase lexica ---

    def tokenize(self, text):
        """Retorna (tokens, errores). El lexer aborta en el primer caracter
        invalido; se reporta ese error con su ubicacion."""
        try:
            tokens = [t for t in self.lexer.tokenize(text) if t.type != "$"]
            return tokens, []
        except SyntaxError as exc:
            m = re.search(r"linea (\d+) col (\d+)", str(exc))
            line, col = (int(m.group(1)), int(m.group(2))) if m else (0, 0)
            return [], [CompilerError("lexico", str(exc), line, col)]

    # --- Fase sintactica: shift-reduce LALR con pila de valores ---

    def parse(self, text):
        """Retorna (ast, tokens, errores). ast es None si hubo error."""
        tokens, errors = self.tokenize(text)
        if errors:
            return None, tokens, errors
        if not tokens:
            return None, tokens, [CompilerError("sintactico", "programa vacio")]

        types = [t.type for t in tokens] + ["$"]
        states = [0]
        values = []
        pos = 0

        while True:
            state = states[-1]
            lookahead = types[pos]
            action = self.action.get((state, lookahead))

            if action is None:
                expected = sorted(t for (s, t) in self.action if s == state)
                if pos < len(tokens):
                    tok = tokens[pos]
                    msg = (f"token inesperado {tok.value!r}; "
                           f"se esperaba uno de: {', '.join(expected)}")
                    err = CompilerError("sintactico", msg, tok.line, tok.col)
                else:
                    msg = (f"fin de archivo inesperado; "
                           f"se esperaba uno de: {', '.join(expected)}")
                    last = tokens[-1]
                    err = CompilerError("sintactico", msg, last.line, last.col)
                return None, tokens, [err]

            kind, value = action
            if kind == "shift":
                states.append(value)
                values.append(tokens[pos])
                pos += 1
            elif kind == "reduce":
                head, body = self.productions[value]
                count = 0 if body == ["ε"] else len(body)
                children = values[len(values) - count:] if count else []
                del values[len(values) - count:]
                del states[len(states) - count:]
                builder = BUILDERS.get((head, tuple(body)))
                if builder:
                    node = builder(children)
                elif count == 1:
                    node = children[0]
                else:  # produccion sin accion: no deberia ocurrir
                    node = children
                goto_state = self.goto.get((states[-1], head))
                if goto_state is None:
                    err = CompilerError("sintactico",
                                        f"GOTO({states[-1]}, {head}) indefinido")
                    return None, tokens, [err]
                states.append(goto_state)
                values.append(node)
            elif kind == "accept":
                return values[-1], tokens, []
