"""
CLI estilo YAPar.

Uso:
    python yapar_cli.py parser.yalp -l lexer.yal -o theparser.py
"""

import sys
import argparse
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC = PROJECT_ROOT / "src"

for path in (SRC, SRC / "yapar", SRC / "yalex", SRC / "shared"):
    value = str(path)
    if value not in sys.path:
        sys.path.insert(0, value)

from yapar.yapar_parser import YAParParser
from yapar.first_follow import compute_first, compute_follow
from yapar.lr0_automaton import LR0Automaton
from yapar.slr1_table import SLRTable
from yapar.lalr_table import LALRTable
from yapar.ll1_table import LL1Table
from yapar.parser_generator import ParserGenerator
from yalex.yalex_gen import YALexEngine


def build_parser(yalp_path, lexer_path, out_path, method="lalr"):
    out = Path(out_path)
    if out.suffix != ".py":
        out = out.with_suffix(".py")

    lexer_out = out.with_name(out.stem + "_lexer.py")
    lexer_module_name = lexer_out.stem

    YALexEngine().compile(str(lexer_path), str(lexer_out))

    grammar = YAParParser().parse_file(str(yalp_path))
    first = compute_first(grammar)
    follow = compute_follow(grammar, first)

    if method == "slr":
        automaton = LR0Automaton(grammar)
        table = SLRTable(grammar)
        table.build_slr(automaton, first, follow)
        method_name = "SLR(1)"
    elif method == "ll1":
        # Se construye para validar que la gramatica sea LL(1), pero el parser
        # generado independiente se mantiene LR para conservar una sola runtime.
        ll1 = LL1Table(grammar)
        ll1.build(first, follow)
        if ll1.conflicts:
            raise ValueError(f"La gramatica no es LL(1): {len(ll1.conflicts)} conflicto(s)")
        automaton = LR0Automaton(grammar)
        table = SLRTable(grammar)
        table.build_slr(automaton, first, follow)
        method_name = "LL(1) validada, runtime SLR(1)"
    else:
        table = LALRTable(grammar)
        table.build_lalr_full(first)
        method_name = "LALR(1)"

    if table.conflicts:
        details = ", ".join(
            f"estado {c['state']} terminal {c['terminal']} {c['type']}"
            for c in table.conflicts[:5]
        )
        raise ValueError(f"No se puede generar parser: {len(table.conflicts)} conflicto(s). {details}")

    ParserGenerator().generate_lr(grammar, table, lexer_module_name, out, method_name)
    return out, lexer_out


def main():
    parser = argparse.ArgumentParser(description="YAPar - Generador de analizadores sintacticos")
    parser.add_argument("parser", help="Archivo .yalp con la gramatica")
    parser.add_argument("-l", "--lexer", required=True, help="Archivo .yal de YALex")
    parser.add_argument("-o", "--out", default="theparser.py", help="Archivo parser generado")
    parser.add_argument(
        "--method",
        choices=("lalr", "slr", "ll1"),
        default="lalr",
        help="Metodo usado para construir la tabla del parser generado",
    )
    args = parser.parse_args()

    out, lexer_out = build_parser(
        yalp_path=Path(args.parser),
        lexer_path=Path(args.lexer),
        out_path=Path(args.out),
        method=args.method,
    )
    print(f"[YAPar] Parser generado: {out}")
    print(f"[YAPar] Lexer generado : {lexer_out}")


if __name__ == "__main__":
    main()
