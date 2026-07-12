# Parser generado por YAPar.
# Metodo: LALR(1)

import importlib
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
for candidate in (
    BASE,
    BASE / "shared",
    BASE.parent / "src",
    BASE.parent / "src" / "shared",
):
    if str(candidate) not in sys.path:
        sys.path.insert(0, str(candidate))

LEXER_MODULE = 'theparser_lexer'
PRODUCTIONS = [("program'", ['program']), ('program', ['stmt']), ('stmt', ['ID', 'IGUAL', 'expr']), ('stmt', ['expr']), ('expr', ['expr', 'SUMA', 'term']), ('expr', ['expr', 'RESTA', 'term']), ('expr', ['term']), ('term', ['PARENI', 'expr', 'PAREND']), ('term', ['ID']), ('term', ['INT'])]
TERMINALS = set(['ID', 'IGUAL', 'INT', 'PAREND', 'PARENI', 'RESTA', 'SUMA'])
IGNORED = set([])
ACTION = {(0, 'PARENI'): ('shift', 2), (0, 'INT'): ('shift', 5), (0, 'ID'): ('shift', 3), (1, '$'): ('reduce', 3), (1, 'RESTA'): ('shift', 8), (1, 'SUMA'): ('shift', 9), (2, 'INT'): ('shift', 5), (2, 'PARENI'): ('shift', 2), (2, 'ID'): ('shift', 11), (3, 'RESTA'): ('reduce', 8), (3, '$'): ('reduce', 8), (3, 'SUMA'): ('reduce', 8), (3, 'IGUAL'): ('shift', 12), (4, 'PAREND'): ('reduce', 6), (4, 'SUMA'): ('reduce', 6), (4, 'RESTA'): ('reduce', 6), (4, '$'): ('reduce', 6), (5, 'PAREND'): ('reduce', 9), (5, 'SUMA'): ('reduce', 9), (5, 'RESTA'): ('reduce', 9), (5, '$'): ('reduce', 9), (6, '$'): ('reduce', 1), (7, '$'): ('accept', None), (8, 'PARENI'): ('shift', 2), (8, 'INT'): ('shift', 5), (8, 'ID'): ('shift', 11), (9, 'PARENI'): ('shift', 2), (9, 'INT'): ('shift', 5), (9, 'ID'): ('shift', 11), (10, 'PAREND'): ('shift', 15), (10, 'RESTA'): ('shift', 8), (10, 'SUMA'): ('shift', 9), (11, 'PAREND'): ('reduce', 8), (11, 'SUMA'): ('reduce', 8), (11, 'RESTA'): ('reduce', 8), (11, '$'): ('reduce', 8), (12, 'PARENI'): ('shift', 2), (12, 'INT'): ('shift', 5), (12, 'ID'): ('shift', 11), (13, 'PAREND'): ('reduce', 5), (13, 'SUMA'): ('reduce', 5), (13, 'RESTA'): ('reduce', 5), (13, '$'): ('reduce', 5), (14, 'PAREND'): ('reduce', 4), (14, 'SUMA'): ('reduce', 4), (14, 'RESTA'): ('reduce', 4), (14, '$'): ('reduce', 4), (15, 'PAREND'): ('reduce', 7), (15, 'SUMA'): ('reduce', 7), (15, 'RESTA'): ('reduce', 7), (15, '$'): ('reduce', 7), (16, '$'): ('reduce', 2), (16, 'RESTA'): ('shift', 8), (16, 'SUMA'): ('shift', 9)}
GOTO = {(0, 'stmt'): 6, (0, 'expr'): 1, (0, 'program'): 7, (0, 'term'): 4, (2, 'term'): 4, (2, 'expr'): 10, (8, 'term'): 13, (9, 'term'): 14, (12, 'expr'): 16, (12, 'term'): 4}
CONFLICTS = []


class GeneratedParser:
    SHIFT = "shift"
    REDUCE = "reduce"
    ACCEPT = "accept"
    ERROR = "error"

    def __init__(self, lexer_module=None):
        self.lexer = lexer_module or importlib.import_module(LEXER_MODULE)

    def tokenize_types(self, text):
        tokens = self.lexer.tokenize(text)
        return [tok.type for tok in tokens if tok.type not in IGNORED and tok.type != "$"]

    def tokenize(self, text):
        return [tok for tok in self.lexer.tokenize(text) if tok.type not in IGNORED and tok.type != "$"]

    def parse_tokens(self, tokens):
        if not tokens or tokens[-1] != "$":
            tokens = list(tokens) + ["$"]

        stack = [0]
        symbols = ["$"]
        pos = 0
        steps = []

        while True:
            state = stack[-1]
            lookahead = tokens[pos]
            action_type, action_value = ACTION.get((state, lookahead), (self.ERROR, None))
            steps.append({
                "stack": list(stack),
                "symbols": list(symbols),
                "input": tokens[pos:],
                "action": (action_type, action_value),
            })

            if action_type == self.SHIFT:
                stack.append(action_value)
                symbols.append(lookahead)
                pos += 1
            elif action_type == self.REDUCE:
                head, body = PRODUCTIONS[action_value]
                pop_count = 0 if body == ["ε"] else len(body)
                for _ in range(pop_count):
                    stack.pop()
                    symbols.pop()
                goto_state = GOTO.get((stack[-1], head))
                if goto_state is None:
                    steps.append({"error": f"GOTO({stack[-1]}, {head}) indefinido"})
                    return steps, False
                stack.append(goto_state)
                symbols.append(head)
            elif action_type == self.ACCEPT:
                return steps, True
            else:
                steps.append({"error": f"Error sintactico en estado {state} con {lookahead!r}"})
                return steps, False

    def parse_text(self, text):
        return self.parse_tokens(self.tokenize_types(text))

    def error_location(self, steps, tokens):
        for step in reversed(steps):
            if "input" not in step or not step["input"]:
                continue
            consumed = len(tokens) + 1 - len(step["input"])
            if 0 <= consumed < len(tokens):
                tok = tokens[consumed]
                return f"linea {tok.line}, columna {tok.col}, token {tok.type!r}"
            return "fin de entrada"
        return "ubicacion no disponible"


def parse_text(text):
    return GeneratedParser().parse_text(text)


def main(argv=None):
    argv = argv or sys.argv[1:]
    if not argv:
        print("Uso: python " + Path(__file__).name + " <archivo_entrada>")
        return 2

    parser = GeneratedParser()
    exit_code = 0
    for path in argv:
        with open(path, "r", encoding="utf-8") as f:
            lines = f.readlines()
        for number, line in enumerate(lines, 1):
            text = line.rstrip("\n")
            if not text.strip():
                continue
            try:
                token_objects = parser.tokenize(text)
                tokens = [tok.type for tok in token_objects]
                steps, ok = parser.parse_tokens(tokens + ["$"])
            except Exception as exc:
                print(f"{path}:{number}: LEX ERROR: {exc}")
                exit_code = 1
                continue
            status = "ACEPTADA" if ok else "RECHAZADA"
            print(f"{path}:{number}: {status}  tokens={tokens}")
            if not ok:
                print(f"  Error cerca de {parser.error_location(steps, token_objects)}")
                exit_code = 1
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
