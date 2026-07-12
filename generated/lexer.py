import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
for candidate in (BASE, BASE / 'shared', BASE.parent / 'src', BASE.parent / 'src' / 'shared'):
    if str(candidate) not in sys.path:
        sys.path.insert(0, str(candidate))

from tok import Token, EOF_TOKEN

import sys
from tok import Token

DFA_START  = 0
DFA_STATES = 11
DFA_TRANS  = {0: {'\t': 1, '\n': 2, ' ': 1, '(': 3, ')': 4, '+': 5, '-': 6, '0': 7, '1': 7, '2': 7, '3': 7, '4': 7, '5': 7, '6': 7, '7': 7, '8': 7, '9': 7, '=': 8, 'A': 9, 'B': 9, 'C': 9, 'D': 9, 'E': 9, 'F': 9, 'G': 9, 'H': 9, 'I': 9, 'J': 9, 'K': 9, 'L': 9, 'M': 9, 'N': 9, 'O': 9, 'P': 9, 'Q': 9, 'R': 9, 'S': 9, 'T': 9, 'U': 9, 'V': 9, 'W': 9, 'X': 9, 'Y': 9, 'Z': 9, '_': 9, 'a': 9, 'b': 9, 'c': 9, 'd': 9, 'e': 9, 'f': 9, 'g': 9, 'h': 9, 'i': 9, 'j': 9, 'k': 9, 'l': 9, 'm': 9, 'n': 9, 'o': 9, 'p': 9, 'q': 9, 'r': 9, 's': 9, 't': 9, 'u': 9, 'v': 9, 'w': 9, 'x': 9, 'y': 9, 'z': 9}, 1: {'\t': 1, ' ': 1}, 2: {}, 3: {}, 4: {}, 5: {}, 6: {}, 7: {'0': 7, '1': 7, '2': 7, '3': 7, '4': 7, '5': 7, '6': 7, '7': 7, '8': 7, '9': 7}, 8: {}, 9: {'0': 10, '1': 10, '2': 10, '3': 10, '4': 10, '5': 10, '6': 10, '7': 10, '8': 10, '9': 10, 'A': 10, 'B': 10, 'C': 10, 'D': 10, 'E': 10, 'F': 10, 'G': 10, 'H': 10, 'I': 10, 'J': 10, 'K': 10, 'L': 10, 'M': 10, 'N': 10, 'O': 10, 'P': 10, 'Q': 10, 'R': 10, 'S': 10, 'T': 10, 'U': 10, 'V': 10, 'W': 10, 'X': 10, 'Y': 10, 'Z': 10, '_': 10, 'a': 10, 'b': 10, 'c': 10, 'd': 10, 'e': 10, 'f': 10, 'g': 10, 'h': 10, 'i': 10, 'j': 10, 'k': 10, 'l': 10, 'm': 10, 'n': 10, 'o': 10, 'p': 10, 'q': 10, 'r': 10, 's': 10, 't': 10, 'u': 10, 'v': 10, 'w': 10, 'x': 10, 'y': 10, 'z': 10}, 10: {'0': 10, '1': 10, '2': 10, '3': 10, '4': 10, '5': 10, '6': 10, '7': 10, '8': 10, '9': 10, 'A': 10, 'B': 10, 'C': 10, 'D': 10, 'E': 10, 'F': 10, 'G': 10, 'H': 10, 'I': 10, 'J': 10, 'K': 10, 'L': 10, 'M': 10, 'N': 10, 'O': 10, 'P': 10, 'Q': 10, 'R': 10, 'S': 10, 'T': 10, 'U': 10, 'V': 10, 'W': 10, 'X': 10, 'Y': 10, 'Z': 10, '_': 10, 'a': 10, 'b': 10, 'c': 10, 'd': 10, 'e': 10, 'f': 10, 'g': 10, 'h': 10, 'i': 10, 'j': 10, 'k': 10, 'l': 10, 'm': 10, 'n': 10, 'o': 10, 'p': 10, 'q': 10, 'r': 10, 's': 10, 't': 10, 'u': 10, 'v': 10, 'w': 10, 'x': 10, 'y': 10, 'z': 10}}
DFA_ACCEPT = {1: [0], 2: [1], 3: [7], 4: [8], 5: [4], 6: [5], 7: [2], 8: [6], 9: [3], 10: [3]}

ACTIONS = []

def _action_0(lxm, line, col):
    return None
ACTIONS.append(_action_0)

def _action_1(lxm, line, col):
    return None
ACTIONS.append(_action_1)

def _action_2(lxm, line, col):
    return Token('INT',    lxm, line, col)
ACTIONS.append(_action_2)

def _action_3(lxm, line, col):
    return Token('ID',     lxm, line, col)
ACTIONS.append(_action_3)

def _action_4(lxm, line, col):
    return Token('SUMA',   lxm, line, col)
ACTIONS.append(_action_4)

def _action_5(lxm, line, col):
    return Token('RESTA',  lxm, line, col)
ACTIONS.append(_action_5)

def _action_6(lxm, line, col):
    return Token('IGUAL',  lxm, line, col)
ACTIONS.append(_action_6)

def _action_7(lxm, line, col):
    return Token('PARENI', lxm, line, col)
ACTIONS.append(_action_7)

def _action_8(lxm, line, col):
    return Token('PAREND', lxm, line, col)
ACTIONS.append(_action_8)

def tokenize(text: str) -> list:
    tokens = []
    pos, lineno, col = 0, 1, 1
    n = len(text)
    while pos < n:
        state = DFA_START
        last_accept = None
        last_pos = pos
        i = pos
        while i < n:
            ch = text[i]
            nxt = DFA_TRANS.get(state, {}).get(ch)
            if nxt is None:
                break
            state = nxt
            if state in DFA_ACCEPT:
                last_accept = DFA_ACCEPT[state]
                last_pos = i + 1
            i += 1
        if last_accept is None:
            ch = text[pos]
            raise SyntaxError(
                f'LEX ERROR linea {lineno} col {col}: caracter inesperado {repr(ch)}'
            )
        lexeme = text[pos:last_pos]
        result = ACTIONS[last_accept[0]](lexeme, lineno, col)
        if isinstance(result, Token):
            tokens.append(result)
        elif isinstance(result, tuple) and len(result) == 2:
            tokens.append(Token(result[0], result[1], lineno, col))
        for ch in lexeme:
            if ch == '\n':
                lineno += 1
                col = 1
            else:
                col += 1
        pos = last_pos
    tokens.append(EOF_TOKEN)
    return tokens

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('Uso: python lexer.py <archivo>')
        sys.exit(1)
    text = open(sys.argv[1], encoding='utf-8').read()
    for token in tokenize(text):
        print(token)