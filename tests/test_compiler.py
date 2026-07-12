"""
test_compiler.py - Pruebas de integracion del compilador Nova.

Cubre las tres fases del proyecto:
  Fase 1: analisis semantico (errores detectados con ubicacion)
  Fase 2: TAC y optimizador (misma salida con y sin optimizar)
  Fase 3: codegen + VM (programas completos con salida esperada)

Ejecutar:  python tests/test_compiler.py
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from compiler.pipeline import compile_source  # noqa: E402

PROGRAMS = ROOT / "examples" / "nova" / "programs"
CHECKS = []


def check(name):
    def deco(fn):
        CHECKS.append((name, fn))
        return fn
    return deco


def run_program(path, **kwargs):
    return compile_source(path.read_text(encoding="utf-8"), **kwargs)


# --- Fase 3: programas completos ---

@check("fibonacci: recursion e iteracion")
def _():
    r = run_program(PROGRAMS / "fibonacci.nova")
    assert r.ok and r.runtime_error is None, r.all_issues()
    assert r.output[1:12] == ["0", "1", "1", "2", "3", "5", "8", "13",
                              "21", "34", "55"], r.output
    assert r.output[-1] == "75025", r.output   # fib(25)


@check("primos: while, %, funciones bool y mcd")
def _():
    r = run_program(PROGRAMS / "primos.nova")
    assert r.ok and r.runtime_error is None
    primes = [int(x) for x in r.output[1:-2]]
    assert primes == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]
    assert r.output[-1] == "21"    # mcd(462, 1071)


@check("strings: concatenacion, else-if y cortocircuito")
def _():
    r = run_program(PROGRAMS / "strings.nova")
    assert r.ok and r.runtime_error is None
    assert r.output == ["Hola, UVG!", "logica booleana: ok",
                        "nota 95: sobresaliente", "nota 70: aprobado",
                        "nota 40: reprobado"], r.output


# --- Fase 1: analisis semantico ---

@check("errores.nova: todos los errores semanticos detectados")
def _():
    r = run_program(PROGRAMS / "errores.nova")
    assert not r.ok
    messages = " | ".join(e.message for e in r.errors)
    for fragment in ("no retorna un valor en todos los caminos",
                     "ya fue declarado",
                     "no se puede asignar string",
                     "'b' no declarada",
                     "no aplica entre int y bool",
                     "espera 1 argumento(s)",
                     "'inexistente' no declarada",
                     "condicion del if debe ser bool"):
        assert fragment in messages, f"falta: {fragment}"
    assert all(e.line > 0 for e in r.errors), "errores sin linea"


@check("semantico: main obligatorio y sin parametros")
def _():
    assert not compile_source("int f() { return 1; }").ok
    assert not compile_source("void main(int x) { }").ok
    assert compile_source("void main() { }").ok


@check("semantico: tipos en condiciones, retorno y llamadas")
def _():
    assert not compile_source("void main() { while (1) { } }").ok
    assert not compile_source("int f() { return true; } void main() { f(); }").ok
    assert not compile_source(
        'int f(int a) { return a; } void main() { f("x"); }').ok
    assert not compile_source(
        "void v() { } void main() { int x = v(); }").ok


@check("semantico: avisos de variable sin usar y codigo inalcanzable")
def _():
    r = compile_source("void main() { int nunca = 1; }")
    assert r.ok and any("no usada" in w.message for w in r.warnings)
    r = compile_source(
        "int f() { return 1; print(2); } void main() { print(f()); }")
    assert any("inalcanzable" in w.message for w in r.warnings)


# --- Fase 2: TAC y optimizador ---

@check("optimizador: misma salida con y sin optimizar")
def _():
    for name in ("fibonacci", "primos", "strings", "optimiza"):
        path = PROGRAMS / f"{name}.nova"
        with_opt = run_program(path, optimize=True)
        without = run_program(path, optimize=False)
        assert with_opt.output == without.output, name


@check("optimizador: plegado, codigo muerto y saltos constantes")
def _():
    r = run_program(PROGRAMS / "optimiza.nova")
    assert r.output == ["rama siempre tomada", "28", "20"], r.output
    stats = r.opt_stats
    assert stats.get("plegado de constantes", 0) >= 3
    assert stats.get("asignacion muerta eliminada", 0) >= 2
    assert stats.get("salto con condicion constante", 0) >= 2
    assert stats.get("codigo inalcanzable eliminado", 0) >= 1
    # el TAC optimizado no debe contener la rama inalcanzable
    assert "codigo inalcanzable" not in r.opt_text


# --- fases lexica y sintactica (frontend YALex/YAPar) ---

@check("frontend: errores lexicos y sintacticos con ubicacion")
def _():
    r = compile_source("void main() { int x = @; }")
    assert r.errors and r.errors[0].phase == "lexico"
    r = compile_source("void main() { int x = ; }")
    assert r.errors[0].phase == "sintactico"
    assert r.errors[0].line == 1 and r.errors[0].col == 23
    assert "se esperaba" in r.errors[0].message


# --- ejecucion (VM) ---

@check("vm: division entre cero y limite de pasos")
def _():
    r = compile_source("void main() { int b = 0; print(4 / b); }")
    assert r.runtime_error and "division entre cero" in r.runtime_error.message
    r = compile_source("void main() { while (1 < 2) { } }", step_limit=5000)
    assert r.runtime_error and "limite" in r.runtime_error.message


@check("vm: globales compartidas y shadowing")
def _():
    r = compile_source("""
        int contador = 100;
        void inc() { contador = contador + 1; }
        void main() { inc(); inc(); print(contador); }
    """)
    assert r.output == ["102"], r.output
    r = compile_source(
        "int x = 5; void main() { int x = 9; print(x); } ")
    assert r.output == ["9"]


@check("vm: booleanos se imprimen como true/false")
def _():
    r = compile_source("void main() { print(3 < 5); print(false); }")
    assert r.output == ["true", "false"], r.output


def main():
    failed = 0
    for name, fn in CHECKS:
        try:
            fn()
            print(f"  ok    {name}")
        except AssertionError as exc:
            failed += 1
            print(f"  FALLO {name}: {exc}")
    print(f"\n{len(CHECKS) - failed}/{len(CHECKS)} pruebas pasaron")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
