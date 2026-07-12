import argparse
import importlib.util
import os
from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC = PROJECT_ROOT / "src"
GENERATED = PROJECT_ROOT / "generated"

for path in (PROJECT_ROOT, SRC, SRC / "yapar", SRC / "yalex", SRC / "shared", SRC / "bridge"):
    value = str(path)
    if value not in sys.path:
        sys.path.insert(0, value)

from src.yapar.yapar_parser import YAParParser
from src.yapar.first_follow import compute_first, compute_follow
from src.yapar.lr0_automaton import LR0Automaton
from src.yapar.slr1_table import SLRTable
from src.yapar.lalr_table import LALRTable
from src.yapar.ll1_table import LL1Table
from src.yalex.yalex_gen import YALexEngine


LINE = "-" * 60


def section(title):
    print(f"\n{LINE}\n  {title}\n{LINE}")


def load_module(path):
    spec = importlib.util.spec_from_file_location("_yalex_generated", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def clean_symbol(symbol):
    return "epsilon" if symbol == "ε" else symbol


def clean_set(values):
    return ", ".join(sorted(clean_symbol(value) for value in values))


def syntax_location(steps, tokens):
    for step in reversed(steps):
        remaining = step.get("input")
        if not remaining:
            continue
        used = len(tokens) + 1 - len(remaining)
        if 0 <= used < len(tokens):
            token = tokens[used]
            return f"linea {token.line}, columna {token.col}, token {token.type!r}"
        return "fin de entrada"
    return "ubicacion no disponible"


def build_tables(grammar, run_slr=True, run_lalr=True, run_ll1=True):
    first = compute_first(grammar)
    follow = compute_follow(grammar, first)
    automaton = LR0Automaton(grammar)

    slr = lalr = ll1 = None
    if run_slr:
        slr = SLRTable(grammar)
        slr.build_slr(automaton, first, follow)
    if run_lalr:
        lalr = LALRTable(grammar)
        lalr.build_lalr_full(first)
    if run_ll1:
        ll1 = LL1Table(grammar)
        ll1.build(first, follow)
        if ll1.conflicts:
            ll1 = None
    return first, follow, automaton, slr, lalr, ll1


def tokenize(lexer, text, ignored):
    tokens = lexer.tokenize(text)
    return [tok for tok in tokens if tok.type not in ignored and tok.type != "$"]


def print_table(name, table):
    if table is None:
        return
    section(f"Tabla {name}")
    if table.conflicts:
        print(f"  {len(table.conflicts)} conflicto(s)")
    else:
        print("  Sin conflictos.")
    table.print_table()


def run_pipeline(yal_path, yalp_path, input_path, run_slr=True, run_lalr=True,
                 run_ll1=True, verbose=False, show_tables=False):
    GENERATED.mkdir(exist_ok=True)

    section("YALex")
    lexer_path = GENERATED / "_generated_lexer.py"
    YALexEngine().compile(yal_path, str(lexer_path))
    lexer = load_module(lexer_path)
    print(f"  Lexer: {lexer_path}")

    section("YAPar")
    grammar = YAParParser().parse_file(yalp_path)
    print(f"  Inicial       : {grammar.start_symbol}")
    print(f"  Terminales    : {sorted(grammar.terminals)}")
    print(f"  No terminales : {sorted(grammar.non_terminals)}")
    print(f"  Producciones  : {len(grammar.productions)}")

    first, follow, automaton, slr, lalr, ll1 = build_tables(
        grammar, run_slr=run_slr, run_lalr=run_lalr, run_ll1=run_ll1
    )

    section("FIRST / FOLLOW")
    non_terms = sorted(nt for nt in grammar.non_terminals if nt != grammar.augmented_start)
    width = max((len(nt) for nt in non_terms), default=8)
    for nt in non_terms:
        print(f"  FIRST({nt:<{width}}) = {{ {clean_set(first.get(nt, set()))} }}")
    print()
    for nt in non_terms:
        print(f"  FOLLOW({nt:<{width}}) = {{ {clean_set(follow.get(nt, set()))} }}")

    section("Automata LR(0)")
    print(f"  Estados     : {len(automaton.states)}")
    print(f"  Transiciones: {len(automaton.transitions)}")
    if verbose:
        automaton.print_automaton()

    if show_tables or verbose:
        print_table("SLR(1)", slr)
        print_table("LALR(1)", lalr)
        print_table("LL(1)", ll1)

    section("Cadenas")
    accepted = {"SLR(1)": 0, "LALR(1)": 0, "LL(1)": 0}
    total = 0
    errors = []

    with open(input_path, "r", encoding="utf-8") as f:
        lines = [line.rstrip("\n") for line in f]

    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        total += 1
        print(f"\n  {number}. {line}")
        try:
            raw_tokens = tokenize(lexer, line, grammar.ignored_tokens)
        except Exception as exc:
            print(f"     lex error: {exc}")
            errors.append(str(exc))
            continue

        token_types = [tok.type for tok in raw_tokens]
        print(f"     tokens: {token_types}")
        for name, table in (("SLR(1)", slr), ("LALR(1)", lalr), ("LL(1)", ll1)):
            if table is None:
                continue
            steps, ok = table.parse(token_types + ["$"])
            print(f"     {name:<7}: {'ACEPTADA' if ok else 'RECHAZADA'}")
            if ok:
                accepted[name] += 1
            else:
                print(f"       cerca de {syntax_location(steps, raw_tokens)}")

    section("Resumen")
    print(f"  Cadenas: {total}")
    for name, count in accepted.items():
        if name != "LL(1)" or ll1 is not None:
            print(f"  {name:<7}: {count}/{total}")
    if run_ll1 and ll1 is None:
        print("  LL(1)  : N/A (la gramatica no es LL(1))")
    if errors:
        print(f"  Errores: {len(errors)}")

    return errors


def resolve(path):
    return path if os.path.isabs(path) else os.path.abspath(path)


def main():
    parser = argparse.ArgumentParser(description="Pipeline YALex + YAPar")
    parser.add_argument("--yal", required=True, help="Archivo .yal")
    parser.add_argument("--yalp", required=True, help="Archivo .yalp")
    parser.add_argument("--input", required=True, help="Archivo de cadenas")
    parser.add_argument("--no-slr", action="store_true", help="Omitir SLR(1)")
    parser.add_argument("--no-lalr", action="store_true", help="Omitir LALR(1)")
    parser.add_argument("--no-ll1", action="store_true", help="Omitir LL(1)")
    parser.add_argument("-t", "--tables", action="store_true", help="Mostrar tablas")
    parser.add_argument("-v", "--verbose", action="store_true", help="Mostrar automata completo")
    args = parser.parse_args()

    errors = run_pipeline(
        yal_path=resolve(args.yal),
        yalp_path=resolve(args.yalp),
        input_path=resolve(args.input),
        run_slr=not args.no_slr,
        run_lalr=not args.no_lalr,
        run_ll1=not args.no_ll1,
        verbose=args.verbose,
        show_tables=args.tables,
    )
    raise SystemExit(1 if errors else 0)


if __name__ == "__main__":
    main()
