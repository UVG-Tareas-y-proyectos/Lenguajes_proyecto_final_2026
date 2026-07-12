"""
vm.py - Fase 3: Maquina virtual de pila que ejecuta el bytecode.

Modelo de ejecucion:
  * pila de operandos compartida
  * pila de llamadas con frames (diccionario de locales por funcion)
  * diccionario de globales
  * `main` void puede ejecutarse igual que `main` int; si retorna valor
    queda en la pila y HALT lo descarta.

Errores en tiempo de ejecucion (division entre cero, limite de pasos
por bucles infinitos) se reportan como CompilerError de fase 'ejecucion'.
"""

try:
    from .errors import CompilerError
except ImportError:
    from errors import CompilerError


class VM:
    def __init__(self, step_limit=5_000_000):
        self.step_limit = step_limit

    def run(self, program):
        """Ejecuta el programa. Retorna (lineas_de_salida, error|None)."""
        code = program["code"]
        functions = program["functions"]
        output = []
        stack = []
        frames = [{}]
        # pila de retorno: (direccion_de_retorno,)
        call_stack = []
        globals_mem = {}
        pc = 0
        steps = 0

        def fmt(v):
            if isinstance(v, bool):
                return "true" if v else "false"
            return str(v)

        try:
            while True:
                steps += 1
                if steps > self.step_limit:
                    return output, CompilerError(
                        "ejecucion",
                        f"limite de {self.step_limit} pasos superado "
                        f"(posible bucle infinito)")
                ins = code[pc]
                op = ins[0]

                if op == "PUSH":
                    stack.append(ins[1])
                elif op == "POP":
                    stack.pop()
                elif op == "LOAD":
                    stack.append(frames[-1].get(ins[1], 0))
                elif op == "STORE":
                    frames[-1][ins[1]] = stack.pop()
                elif op == "GLOAD":
                    stack.append(globals_mem.get(ins[1], 0))
                elif op == "GSTORE":
                    globals_mem[ins[1]] = stack.pop()
                elif op in ("ADD", "SUB", "MUL", "DIV", "MOD", "LT", "LE",
                            "GT", "GE", "EQ", "NE"):
                    b = stack.pop()
                    a = stack.pop()
                    if op == "ADD":
                        stack.append(a + b)
                    elif op == "SUB":
                        stack.append(a - b)
                    elif op == "MUL":
                        stack.append(a * b)
                    elif op == "DIV":
                        if b == 0:
                            return output, CompilerError(
                                "ejecucion", "division entre cero")
                        stack.append(a // b)
                    elif op == "MOD":
                        if b == 0:
                            return output, CompilerError(
                                "ejecucion", "modulo entre cero")
                        stack.append(a % b)
                    elif op == "LT":
                        stack.append(a < b)
                    elif op == "LE":
                        stack.append(a <= b)
                    elif op == "GT":
                        stack.append(a > b)
                    elif op == "GE":
                        stack.append(a >= b)
                    elif op == "EQ":
                        stack.append(a == b)
                    else:
                        stack.append(a != b)
                elif op == "NEG":
                    stack.append(-stack.pop())
                elif op == "NOT":
                    stack.append(not stack.pop())
                elif op == "JMP":
                    pc = ins[1]
                    continue
                elif op == "JZ":
                    if not stack.pop():
                        pc = ins[1]
                        continue
                elif op == "CALL":
                    info = functions[ins[1]]
                    nargs = ins[2]
                    args = [stack.pop() for _ in range(nargs)][::-1]
                    frames.append(dict(zip(info["params"], args)))
                    call_stack.append(pc + 1)
                    pc = info["addr"]
                    continue
                elif op == "RETV":
                    value = stack.pop()
                    frames.pop()
                    pc = call_stack.pop()
                    stack.append(value)
                    continue
                elif op == "RET":
                    frames.pop()
                    pc = call_stack.pop()
                    continue
                elif op == "PRINT":
                    output.append(fmt(stack.pop()))
                elif op == "HALT":
                    return output, None
                pc += 1
        except Exception as exc:   # cinturon de seguridad de la VM
            return output, CompilerError(
                "ejecucion", f"error interno de la VM en pc={pc}: {exc}")
