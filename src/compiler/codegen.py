"""
codegen.py - Fase 3: Generacion de codigo objetivo.

Traduce el TAC (optimizado o no) a bytecode de una maquina virtual de
pila (ver vm.py). Cada instruccion es una tupla (OPCODE, args...).

Layout del programa:
    0: CALL _globals   (inicializa variables globales)
    1: CALL main
    2: HALT
    3+: codigo de las funciones

Las etiquetas del TAC se resuelven por backpatching: se genera el cuerpo
con destinos locales y se les suma la direccion base de la funcion.
"""

try:
    from .tac import Const
except ImportError:
    from tac import Const

BIN_OPS = {"+": "ADD", "-": "SUB", "*": "MUL", "/": "DIV", "%": "MOD",
           "<": "LT", "<=": "LE", ">": "GT", ">=": "GE",
           "==": "EQ", "!=": "NE"}


class CodeGenerator:
    def generate(self, tac_code, globals_set):
        """Retorna {'code': [...], 'functions': {...}, 'globals': set}."""
        self.globals = globals_set
        code = [("CALL", "_globals", 0), ("CALL", "main", 0), ("HALT",)]
        functions = {}

        i = 0
        while i < len(tac_code):
            ins = tac_code[i]
            if ins.op != "fun":
                i += 1
                continue
            j = i + 1
            while tac_code[j].op != "endfun":
                j += 1
            base = len(code)
            functions[ins.dst] = {"addr": base, "params": list(ins.a),
                                  "ret_type": ins.b}
            body = self._function(tac_code[i + 1:j])
            for op in body:
                if op[0] in ("JMP", "JZ"):
                    op = (op[0], op[1] + base)
                code.append(op)
            i = j + 1

        return {"code": code, "functions": functions,
                "globals": set(globals_set)}

    def _function(self, body):
        out = []
        labels = {}
        fixups = []   # (indice, etiqueta) pendientes de resolver

        def push(operand):
            if isinstance(operand, Const):
                out.append(("PUSH", operand.value))
            elif operand in self.globals:
                out.append(("GLOAD", operand))
            else:
                out.append(("LOAD", operand))

        def store(name):
            out.append(("GSTORE" if name in self.globals else "STORE", name))

        for ins in body:
            if ins.op == "label":
                labels[ins.dst] = len(out)
            elif ins.op == "=":
                push(ins.a)
                store(ins.dst)
            elif ins.op == "bin":
                push(ins.a)
                push(ins.b)
                out.append((BIN_OPS[ins.extra],))
                store(ins.dst)
            elif ins.op == "un":
                push(ins.a)
                out.append(("NOT",) if ins.extra == "!" else ("NEG",))
                store(ins.dst)
            elif ins.op == "goto":
                fixups.append((len(out), ins.dst))
                out.append(("JMP", None))
            elif ins.op == "ifz":
                push(ins.a)
                fixups.append((len(out), ins.dst))
                out.append(("JZ", None))
            elif ins.op == "param":
                push(ins.a)
            elif ins.op == "call":
                out.append(("CALL", ins.a, ins.b))
                if ins.dst:
                    store(ins.dst)
                elif ins.extra not in ("void", None):
                    out.append(("POP",))   # valor de retorno ignorado
            elif ins.op == "ret":
                if ins.a is not None:
                    push(ins.a)
                    out.append(("RETV",))
                else:
                    out.append(("RET",))
            elif ins.op == "print":
                push(ins.a)
                out.append(("PRINT",))

        for idx, label in fixups:
            out[idx] = (out[idx][0], labels[label])
        return out


def render_bytecode(program):
    lines = []
    addr_to_fun = {info["addr"]: name
                   for name, info in program["functions"].items()}
    for i, ins in enumerate(program["code"]):
        if i in addr_to_fun:
            info = program["functions"][addr_to_fun[i]]
            params = ", ".join(info["params"])
            lines.append(f"\n; --- {addr_to_fun[i]}({params}) "
                         f"-> {info['ret_type']} ---")
        args = " ".join(repr(a) for a in ins[1:])
        lines.append(f"{i:4}  {ins[0]:<8} {args}")
    return "\n".join(lines)
