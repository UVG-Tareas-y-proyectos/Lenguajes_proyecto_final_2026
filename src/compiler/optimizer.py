"""
optimizer.py - Fase 2: Optimizacion del codigo intermedio (TAC).

Optimizaciones implementadas (se iteran hasta punto fijo):

  1. Plegado de constantes        t = 2 + 3        ->  t = 5
  2. Propagacion de constantes    x = 5; y = x + 1 ->  y = 6
  3. Propagacion de copias        y = x; z = y     ->  z = x
  4. Simplificacion algebraica    x*1, x+0, x*0, x/1, x-0
  5. Saltos con condicion constante   ifz true / ifz false
  6. Eliminacion de codigo inalcanzable (despues de goto/ret)
  7. Eliminacion de asignaciones muertas (valor nunca leido)
  8. Limpieza de saltos y etiquetas redundantes

Las pasadas 1-4 son locales a cada bloque basico; 5-8 operan sobre la
funcion completa. Las llamadas invalidan lo que se sabe de las variables
globales (pueden mutar dentro de la funcion llamada).
"""

try:
    from .tac import Instr, Const
except ImportError:
    from tac import Instr, Const

# ponytail: liveness local por funcion (¿se lee el nombre en algun punto?),
# suficiente para el alcance del curso; el paso natural siguiente seria
# analisis de vida por bloque con dataflow hacia atras.

FOLDABLE = {
    "+": lambda a, b: a + b,
    "-": lambda a, b: a - b,
    "*": lambda a, b: a * b,
    "<": lambda a, b: a < b,
    "<=": lambda a, b: a <= b,
    ">": lambda a, b: a > b,
    ">=": lambda a, b: a >= b,
    "==": lambda a, b: a == b,
    "!=": lambda a, b: a != b,
}


class Optimizer:
    def __init__(self, globals_set=None):
        self.globals = globals_set or set()
        self.stats = {}

    def note(self, what, n=1):
        if n:
            self.stats[what] = self.stats.get(what, 0) + n

    def optimize(self, code):
        """Retorna (codigo optimizado, stats dict)."""
        result = []
        i = 0
        while i < len(code):
            if code[i].op == "fun":
                j = i + 1
                while code[j].op != "endfun":
                    j += 1
                body = self.optimize_function(code[i + 1:j])
                result.append(code[i])
                result.extend(body)
                result.append(code[j])
                i = j + 1
            else:
                result.append(code[i])
                i += 1
        return result, self.stats

    def optimize_function(self, body):
        for _ in range(10):
            before = len(body), [repr(x) for x in body]
            body = self.local_pass(body)
            body = self.const_jumps(body)
            body = self.unreachable(body)
            body = self.dead_stores(body)
            body = self.clean_jumps(body)
            if (len(body), [repr(x) for x in body]) == before:
                break
        return body

    # --- bloques basicos ---

    def blocks(self, body):
        leaders = {0}
        for idx, ins in enumerate(body):
            if ins.op == "label":
                leaders.add(idx)
            if ins.op in ("goto", "ifz", "ret") and idx + 1 < len(body):
                leaders.add(idx + 1)
        order = sorted(leaders)
        return [body[a:b] for a, b in zip(order, order[1:] + [len(body)])]

    # --- pasada local: folding + propagacion + algebra ---

    def local_pass(self, body):
        out = []
        for block in self.blocks(body):
            env = {}   # nombre -> Const | nombre copiado
            for ins in block:
                out_ins = self.rewrite(ins, env)
                if out_ins is not None:
                    out.append(out_ins)
        return out

    def subst(self, x, env, what="propagacion de constantes"):
        seen = set()
        while isinstance(x, str) and x in env and x not in seen:
            seen.add(x)
            nxt = env[x]
            if isinstance(nxt, Const):
                self.note(what)
                return nxt
            self.note("propagacion de copias")
            x = nxt
        return x

    def invalidate(self, env, name):
        env.pop(name, None)
        for k in [k for k, v in env.items() if v == name]:
            del env[k]

    def invalidate_globals(self, env):
        for g in list(self.globals):
            self.invalidate(env, g)

    def rewrite(self, ins, env):
        op = ins.op
        if op == "=":
            a = self.subst(ins.a, env)
            self.invalidate(env, ins.dst)
            if a == ins.dst:
                return None
            env[ins.dst] = a if isinstance(a, (Const, str)) else None
            return Instr("=", ins.dst, a)
        if op == "bin":
            a = self.subst(ins.a, env)
            b = self.subst(ins.b, env)
            self.invalidate(env, ins.dst)
            folded = self.fold(ins.extra, a, b)
            if folded is not None:
                env[ins.dst] = folded
                return Instr("=", ins.dst, folded)
            simplified = self.algebra(ins.extra, a, b)
            if simplified is not None:
                if isinstance(simplified, (Const, str)):
                    env[ins.dst] = simplified
                return Instr("=", ins.dst, simplified)
            return Instr("bin", ins.dst, a, b, extra=ins.extra)
        if op == "un":
            a = self.subst(ins.a, env)
            self.invalidate(env, ins.dst)
            if isinstance(a, Const):
                self.note("plegado de constantes")
                value = (not a.value) if ins.extra == "!" else -a.value
                env[ins.dst] = Const(value)
                return Instr("=", ins.dst, Const(value))
            return Instr("un", ins.dst, a, extra=ins.extra)
        if op == "ifz":
            return Instr("ifz", ins.dst, self.subst(ins.a, env))
        if op in ("param", "print", "ret"):
            a = self.subst(ins.a, env) if ins.a is not None else None
            return Instr(op, ins.dst, a)
        if op == "call":
            if ins.dst:
                self.invalidate(env, ins.dst)
            self.invalidate_globals(env)
            return ins
        return ins

    def fold(self, op, a, b):
        if not (isinstance(a, Const) and isinstance(b, Const)):
            return None
        if op in ("/", "%"):
            if not isinstance(b.value, int) or b.value == 0:
                return None   # el error de division se reporta en ejecucion
            self.note("plegado de constantes")
            v = a.value // b.value if op == "/" else a.value % b.value
            return Const(v)
        fn = FOLDABLE.get(op)
        if fn is None:
            return None
        self.note("plegado de constantes")
        return Const(fn(a.value, b.value))

    def algebra(self, op, a, b):
        def is_int(x, v):
            return isinstance(x, Const) and not isinstance(x.value, bool) \
                and x.value == v
        result = None
        if op == "+" and is_int(b, 0):
            result = a
        elif op == "+" and is_int(a, 0):
            result = b
        elif op == "-" and is_int(b, 0):
            result = a
        elif op == "*" and (is_int(a, 1) or is_int(b, 1)):
            result = b if is_int(a, 1) else a
        elif op == "*" and (is_int(a, 0) or is_int(b, 0)):
            result = Const(0)
        elif op == "/" and is_int(b, 1):
            result = a
        if result is not None:
            self.note("simplificacion algebraica")
        return result

    # --- saltos con condicion constante ---

    def const_jumps(self, body):
        out = []
        for ins in body:
            if ins.op == "ifz" and isinstance(ins.a, Const):
                self.note("salto con condicion constante")
                if ins.a.value:
                    continue                      # nunca salta: se elimina
                out.append(Instr("goto", ins.dst))  # siempre salta
            else:
                out.append(ins)
        return out

    # --- codigo inalcanzable ---

    def unreachable(self, body):
        out = []
        skipping = False
        removed = 0
        for ins in body:
            if ins.op == "label":
                skipping = False
            if skipping:
                removed += 1
                continue
            out.append(ins)
            if ins.op in ("goto", "ret"):
                skipping = True
        self.note("codigo inalcanzable eliminado", removed)
        return out

    # --- asignaciones muertas ---

    def dead_stores(self, body):
        read = set()
        for ins in body:
            for x in (ins.a, ins.b):
                if isinstance(x, str):
                    read.add(x)
        out = []
        for ins in body:
            if ins.op in ("=", "bin", "un") and ins.dst not in read \
                    and ins.dst not in self.globals:
                self.note("asignacion muerta eliminada")
                continue
            if ins.op == "call" and ins.dst and ins.dst not in read:
                ins = Instr("call", None, ins.a, ins.b, extra=ins.extra)
            out.append(ins)
        return out

    # --- limpieza de saltos y etiquetas ---

    def clean_jumps(self, body):
        # goto L seguido inmediatamente de la etiqueta L
        out = []
        for idx, ins in enumerate(body):
            nxt = body[idx + 1] if idx + 1 < len(body) else None
            if ins.op == "goto" and nxt is not None and nxt.op == "label" \
                    and nxt.dst == ins.dst:
                self.note("goto redundante eliminado")
                continue
            out.append(ins)
        # etiquetas que nadie salta
        used = {i.dst for i in out if i.op in ("goto", "ifz")}
        cleaned = []
        for ins in out:
            if ins.op == "label" and ins.dst not in used:
                self.note("etiqueta sin uso eliminada")
                continue
            cleaned.append(ins)
        return cleaned
