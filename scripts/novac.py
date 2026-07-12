"""
novac.py - Compilador Nova por linea de comandos.

Uso:
    python scripts/novac.py programa.nova              # compila y ejecuta
    python scripts/novac.py programa.nova --tac        # muestra el TAC
    python scripts/novac.py programa.nova --opt        # TAC optimizado
    python scripts/novac.py programa.nova --tokens --ast --simbolos --bytecode
    python scripts/novac.py programa.nova --no-opt     # sin optimizador
    python scripts/novac.py programa.nova --no-run     # solo compila
"""

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from compiler.pipeline import compile_source  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description="Compilador del lenguaje Nova")
    ap.add_argument("file", help="programa .nova")
    ap.add_argument("--tokens", action="store_true", help="mostrar tokens")
    ap.add_argument("--ast", action="store_true", help="mostrar AST")
    ap.add_argument("--simbolos", action="store_true",
                    help="mostrar tabla de simbolos")
    ap.add_argument("--tac", action="store_true", help="mostrar TAC")
    ap.add_argument("--opt", action="store_true",
                    help="mostrar TAC optimizado y estadisticas")
    ap.add_argument("--bytecode", action="store_true", help="mostrar bytecode")
    ap.add_argument("--no-opt", action="store_true", help="no optimizar")
    ap.add_argument("--no-run", action="store_true", help="no ejecutar")
    args = ap.parse_args(argv)

    source = Path(args.file).read_text(encoding="utf-8")
    result = compile_source(source, optimize=not args.no_opt,
                            run=not args.no_run)

    if args.tokens:
        print("=== Tokens ===")
        for t in result.tokens:
            print(f"  L{t.line:<3} C{t.col:<3} {t.type:<10} {t.value!r}")
    if args.ast and result.ast_text:
        print("=== AST ===")
        print(result.ast_text)
    if args.simbolos and result.symbol_rows:
        print("=== Tabla de simbolos ===")
        for scope, level, name, kind, ty, line in result.symbol_rows:
            print(f"  {scope:<20} nivel {level}  {name:<12} "
                  f"{kind:<10} {ty:<22} L{line}")
    if args.tac and result.tac_text:
        print("=== TAC ===")
        print(result.tac_text)
    if args.opt and result.opt_text:
        print("=== TAC optimizado ===")
        print(result.opt_text)
        print("--- Optimizaciones aplicadas ---")
        for k, v in sorted(result.opt_stats.items()):
            print(f"  {k}: {v}")
    if args.bytecode and result.bytecode_text:
        print("=== Bytecode ===")
        print(result.bytecode_text)

    for w in result.warnings:
        print(str(w), file=sys.stderr)
    if result.errors:
        for e in result.errors:
            print(str(e), file=sys.stderr)
        return 1

    if not args.no_run:
        for line in result.output:
            print(line)
        if result.runtime_error:
            print(str(result.runtime_error), file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
