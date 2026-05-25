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

LEXER_MODULE = 'full_parser_lexer'
PRODUCTIONS = [("program'", ['program']), ('program', ['decl_list']), ('decl_list', ['decl_list', 'decl']), ('decl_list', ['decl']), ('decl', ['class_decl']), ('decl', ['fun_decl']), ('decl', ['stmt']), ('class_decl', ['CLASS', 'ID', 'LBRACE', 'member_list', 'RBRACE']), ('member_list', ['member_list', 'member']), ('member_list', ['ε']), ('member', ['fun_decl']), ('member', ['stmt']), ('fun_decl', ['FUN', 'ID', 'LPAREN', 'param_list', 'RPAREN', 'block']), ('param_list', ['id_list']), ('param_list', ['ε']), ('id_list', ['id_list', 'COMMA', 'ID']), ('id_list', ['ID']), ('block', ['LBRACE', 'stmt_list', 'RBRACE']), ('stmt_list', ['stmt_list', 'stmt']), ('stmt_list', ['ε']), ('stmt', ['RETURN', 'expr', 'SEMI']), ('stmt', ['IF', 'expr', 'block']), ('stmt', ['WHILE', 'expr', 'block']), ('stmt', ['ID', 'ASSIGN', 'expr', 'SEMI']), ('stmt', ['expr', 'SEMI']), ('stmt', ['block']), ('expr', ['expr', 'PLUS', 'term']), ('expr', ['expr', 'MINUS', 'term']), ('expr', ['expr', 'LT', 'term']), ('expr', ['expr', 'EQ', 'term']), ('expr', ['term']), ('term', ['term', 'STAR', 'factor']), ('term', ['term', 'SLASH', 'factor']), ('term', ['factor']), ('factor', ['call']), ('factor', ['list']), ('factor', ['LPAREN', 'expr', 'RPAREN']), ('factor', ['ID']), ('factor', ['INT']), ('call', ['ID', 'LPAREN', 'arg_list', 'RPAREN']), ('list', ['LBRACKET', 'arg_list', 'RBRACKET']), ('arg_list', ['expr_list']), ('arg_list', ['ε']), ('expr_list', ['expr_list', 'COMMA', 'expr']), ('expr_list', ['expr'])]
TERMINALS = set(['ASSIGN', 'CLASS', 'COMMA', 'EQ', 'FUN', 'ID', 'IF', 'INT', 'LBRACE', 'LBRACKET', 'LPAREN', 'LT', 'MINUS', 'PLUS', 'RBRACE', 'RBRACKET', 'RETURN', 'RPAREN', 'SEMI', 'SLASH', 'STAR', 'WHILE'])
IGNORED = set([])
ACTION = {(0, 'LPAREN'): ('shift', 10), (0, 'INT'): ('shift', 8), (0, 'LBRACKET'): ('shift', 19), (0, 'ID'): ('shift', 4), (0, 'CLASS'): ('shift', 14), (0, 'FUN'): ('shift', 17), (0, 'LBRACE'): ('shift', 21), (0, 'WHILE'): ('shift', 18), (0, 'IF'): ('shift', 13), (0, 'RETURN'): ('shift', 2), (1, 'EQ'): ('shift', 24), (1, 'LT'): ('shift', 27), (1, 'PLUS'): ('shift', 26), (1, 'SEMI'): ('shift', 23), (1, 'MINUS'): ('shift', 25), (2, 'INT'): ('shift', 8), (2, 'LBRACKET'): ('shift', 19), (2, 'LPAREN'): ('shift', 10), (2, 'ID'): ('shift', 29), (3, 'SEMI'): ('reduce', 34), (3, 'EQ'): ('reduce', 34), (3, 'MINUS'): ('reduce', 34), (3, 'PLUS'): ('reduce', 34), (3, 'SLASH'): ('reduce', 34), (3, 'LBRACE'): ('reduce', 34), (3, 'RPAREN'): ('reduce', 34), (3, 'COMMA'): ('reduce', 34), (3, 'RBRACKET'): ('reduce', 34), (3, 'STAR'): ('reduce', 34), (3, 'LT'): ('reduce', 34), (4, 'LPAREN'): ('shift', 30), (4, 'ASSIGN'): ('shift', 31), (4, 'SEMI'): ('reduce', 37), (4, 'EQ'): ('reduce', 37), (4, 'MINUS'): ('reduce', 37), (4, 'PLUS'): ('reduce', 37), (4, 'SLASH'): ('reduce', 37), (4, 'STAR'): ('reduce', 37), (4, 'LT'): ('reduce', 37), (5, 'RETURN'): ('reduce', 3), (5, 'FUN'): ('reduce', 3), (5, 'LBRACE'): ('reduce', 3), (5, 'WHILE'): ('reduce', 3), (5, 'LPAREN'): ('reduce', 3), (5, 'ID'): ('reduce', 3), (5, 'LBRACKET'): ('reduce', 3), (5, 'INT'): ('reduce', 3), (5, '$'): ('reduce', 3), (5, 'IF'): ('reduce', 3), (5, 'CLASS'): ('reduce', 3), (6, 'COMMA'): ('reduce', 30), (6, 'RPAREN'): ('reduce', 30), (6, 'SEMI'): ('reduce', 30), (6, 'EQ'): ('reduce', 30), (6, 'MINUS'): ('reduce', 30), (6, 'PLUS'): ('reduce', 30), (6, 'LBRACE'): ('reduce', 30), (6, 'RBRACKET'): ('reduce', 30), (6, 'LT'): ('reduce', 30), (6, 'STAR'): ('shift', 33), (6, 'SLASH'): ('shift', 32), (7, 'LPAREN'): ('shift', 10), (7, 'INT'): ('shift', 8), (7, 'LBRACKET'): ('shift', 19), (7, 'ID'): ('shift', 4), (7, '$'): ('reduce', 1), (7, 'CLASS'): ('shift', 14), (7, 'FUN'): ('shift', 17), (7, 'LBRACE'): ('shift', 21), (7, 'WHILE'): ('shift', 18), (7, 'IF'): ('shift', 13), (7, 'RETURN'): ('shift', 2), (8, 'SEMI'): ('reduce', 38), (8, 'EQ'): ('reduce', 38), (8, 'MINUS'): ('reduce', 38), (8, 'PLUS'): ('reduce', 38), (8, 'SLASH'): ('reduce', 38), (8, 'LBRACE'): ('reduce', 38), (8, 'RPAREN'): ('reduce', 38), (8, 'COMMA'): ('reduce', 38), (8, 'RBRACKET'): ('reduce', 38), (8, 'STAR'): ('reduce', 38), (8, 'LT'): ('reduce', 38), (9, 'RETURN'): ('reduce', 5), (9, 'FUN'): ('reduce', 5), (9, 'IF'): ('reduce', 5), (9, 'WHILE'): ('reduce', 5), (9, 'LPAREN'): ('reduce', 5), (9, 'ID'): ('reduce', 5), (9, 'LBRACKET'): ('reduce', 5), (9, 'INT'): ('reduce', 5), (9, '$'): ('reduce', 5), (9, 'LBRACE'): ('reduce', 5), (9, 'CLASS'): ('reduce', 5), (10, 'LBRACKET'): ('shift', 19), (10, 'LPAREN'): ('shift', 10), (10, 'ID'): ('shift', 29), (10, 'INT'): ('shift', 8), (11, '$'): ('accept', None), (12, 'SEMI'): ('reduce', 35), (12, 'EQ'): ('reduce', 35), (12, 'MINUS'): ('reduce', 35), (12, 'PLUS'): ('reduce', 35), (12, 'SLASH'): ('reduce', 35), (12, 'LBRACE'): ('reduce', 35), (12, 'RPAREN'): ('reduce', 35), (12, 'COMMA'): ('reduce', 35), (12, 'RBRACKET'): ('reduce', 35), (12, 'STAR'): ('reduce', 35), (12, 'LT'): ('reduce', 35), (13, 'LBRACKET'): ('shift', 19), (13, 'LPAREN'): ('shift', 10), (13, 'ID'): ('shift', 29), (13, 'INT'): ('shift', 8), (14, 'ID'): ('shift', 37), (15, 'RETURN'): ('reduce', 25), (15, 'FUN'): ('reduce', 25), (15, 'IF'): ('reduce', 25), (15, 'WHILE'): ('reduce', 25), (15, 'RBRACE'): ('reduce', 25), (15, 'ID'): ('reduce', 25), (15, 'LBRACKET'): ('reduce', 25), (15, 'INT'): ('reduce', 25), (15, 'LPAREN'): ('reduce', 25), (15, '$'): ('reduce', 25), (15, 'LBRACE'): ('reduce', 25), (15, 'CLASS'): ('reduce', 25), (16, 'SEMI'): ('reduce', 33), (16, 'EQ'): ('reduce', 33), (16, 'MINUS'): ('reduce', 33), (16, 'PLUS'): ('reduce', 33), (16, 'SLASH'): ('reduce', 33), (16, 'LBRACE'): ('reduce', 33), (16, 'RPAREN'): ('reduce', 33), (16, 'COMMA'): ('reduce', 33), (16, 'RBRACKET'): ('reduce', 33), (16, 'STAR'): ('reduce', 33), (16, 'LT'): ('reduce', 33), (17, 'ID'): ('shift', 38), (18, 'LBRACKET'): ('shift', 19), (18, 'LPAREN'): ('shift', 10), (18, 'ID'): ('shift', 29), (18, 'INT'): ('shift', 8), (19, 'ID'): ('shift', 29), (19, 'LPAREN'): ('shift', 10), (19, 'INT'): ('shift', 8), (19, 'LBRACKET'): ('shift', 19), (19, 'RBRACKET'): ('reduce', 42), (20, 'RETURN'): ('reduce', 6), (20, 'FUN'): ('reduce', 6), (20, 'IF'): ('reduce', 6), (20, 'WHILE'): ('reduce', 6), (20, 'LPAREN'): ('reduce', 6), (20, 'ID'): ('reduce', 6), (20, 'LBRACKET'): ('reduce', 6), (20, 'INT'): ('reduce', 6), (20, '$'): ('reduce', 6), (20, 'LBRACE'): ('reduce', 6), (20, 'CLASS'): ('reduce', 6), (21, 'RETURN'): ('reduce', 19), (21, 'IF'): ('reduce', 19), (21, 'WHILE'): ('reduce', 19), (21, 'LPAREN'): ('reduce', 19), (21, 'ID'): ('reduce', 19), (21, 'LBRACKET'): ('reduce', 19), (21, 'INT'): ('reduce', 19), (21, 'RBRACE'): ('reduce', 19), (21, 'LBRACE'): ('reduce', 19), (22, 'RETURN'): ('reduce', 4), (22, 'FUN'): ('reduce', 4), (22, 'IF'): ('reduce', 4), (22, 'WHILE'): ('reduce', 4), (22, 'LPAREN'): ('reduce', 4), (22, 'ID'): ('reduce', 4), (22, 'LBRACKET'): ('reduce', 4), (22, 'INT'): ('reduce', 4), (22, '$'): ('reduce', 4), (22, 'LBRACE'): ('reduce', 4), (22, 'CLASS'): ('reduce', 4), (23, 'RETURN'): ('reduce', 24), (23, 'FUN'): ('reduce', 24), (23, 'IF'): ('reduce', 24), (23, 'WHILE'): ('reduce', 24), (23, 'RBRACE'): ('reduce', 24), (23, 'ID'): ('reduce', 24), (23, 'LBRACKET'): ('reduce', 24), (23, 'INT'): ('reduce', 24), (23, 'LPAREN'): ('reduce', 24), (23, '$'): ('reduce', 24), (23, 'LBRACE'): ('reduce', 24), (23, 'CLASS'): ('reduce', 24), (24, 'ID'): ('shift', 29), (24, 'INT'): ('shift', 8), (24, 'LBRACKET'): ('shift', 19), (24, 'LPAREN'): ('shift', 10), (25, 'ID'): ('shift', 29), (25, 'INT'): ('shift', 8), (25, 'LBRACKET'): ('shift', 19), (25, 'LPAREN'): ('shift', 10), (26, 'ID'): ('shift', 29), (26, 'INT'): ('shift', 8), (26, 'LBRACKET'): ('shift', 19), (26, 'LPAREN'): ('shift', 10), (27, 'ID'): ('shift', 29), (27, 'INT'): ('shift', 8), (27, 'LBRACKET'): ('shift', 19), (27, 'LPAREN'): ('shift', 10), (28, 'SEMI'): ('shift', 48), (28, 'EQ'): ('shift', 24), (28, 'LT'): ('shift', 27), (28, 'PLUS'): ('shift', 26), (28, 'MINUS'): ('shift', 25), (29, 'LPAREN'): ('shift', 30), (29, 'SEMI'): ('reduce', 37), (29, 'EQ'): ('reduce', 37), (29, 'MINUS'): ('reduce', 37), (29, 'PLUS'): ('reduce', 37), (29, 'SLASH'): ('reduce', 37), (29, 'LBRACE'): ('reduce', 37), (29, 'RPAREN'): ('reduce', 37), (29, 'COMMA'): ('reduce', 37), (29, 'RBRACKET'): ('reduce', 37), (29, 'STAR'): ('reduce', 37), (29, 'LT'): ('reduce', 37), (30, 'LBRACKET'): ('shift', 19), (30, 'ID'): ('shift', 29), (30, 'RPAREN'): ('reduce', 42), (30, 'LPAREN'): ('shift', 10), (30, 'INT'): ('shift', 8), (31, 'INT'): ('shift', 8), (31, 'ID'): ('shift', 29), (31, 'LBRACKET'): ('shift', 19), (31, 'LPAREN'): ('shift', 10), (32, 'ID'): ('shift', 29), (32, 'INT'): ('shift', 8), (32, 'LBRACKET'): ('shift', 19), (32, 'LPAREN'): ('shift', 10), (33, 'ID'): ('shift', 29), (33, 'INT'): ('shift', 8), (33, 'LBRACKET'): ('shift', 19), (33, 'LPAREN'): ('shift', 10), (34, 'RETURN'): ('reduce', 2), (34, 'FUN'): ('reduce', 2), (34, 'LBRACE'): ('reduce', 2), (34, 'WHILE'): ('reduce', 2), (34, 'LPAREN'): ('reduce', 2), (34, 'ID'): ('reduce', 2), (34, 'LBRACKET'): ('reduce', 2), (34, 'INT'): ('reduce', 2), (34, '$'): ('reduce', 2), (34, 'IF'): ('reduce', 2), (34, 'CLASS'): ('reduce', 2), (35, 'RPAREN'): ('shift', 53), (35, 'MINUS'): ('shift', 25), (35, 'PLUS'): ('shift', 26), (35, 'EQ'): ('shift', 24), (35, 'LT'): ('shift', 27), (36, 'PLUS'): ('shift', 26), (36, 'EQ'): ('shift', 24), (36, 'LT'): ('shift', 27), (36, 'LBRACE'): ('shift', 21), (36, 'MINUS'): ('shift', 25), (37, 'LBRACE'): ('shift', 55), (38, 'LPAREN'): ('shift', 56), (39, 'PLUS'): ('shift', 26), (39, 'EQ'): ('shift', 24), (39, 'LT'): ('shift', 27), (39, 'LBRACE'): ('shift', 21), (39, 'MINUS'): ('shift', 25), (40, 'RBRACKET'): ('shift', 58), (41, 'MINUS'): ('shift', 25), (41, 'RPAREN'): ('reduce', 44), (41, 'COMMA'): ('reduce', 44), (41, 'RBRACKET'): ('reduce', 44), (41, 'PLUS'): ('shift', 26), (41, 'EQ'): ('shift', 24), (41, 'LT'): ('shift', 27), (42, 'COMMA'): ('shift', 59), (42, 'RPAREN'): ('reduce', 41), (42, 'RBRACKET'): ('reduce', 41), (43, 'LBRACE'): ('shift', 21), (43, 'WHILE'): ('shift', 18), (43, 'LPAREN'): ('shift', 10), (43, 'IF'): ('shift', 13), (43, 'INT'): ('shift', 8), (43, 'RETURN'): ('shift', 2), (43, 'ID'): ('shift', 4), (43, 'LBRACKET'): ('shift', 19), (43, 'RBRACE'): ('shift', 60), (44, 'COMMA'): ('reduce', 29), (44, 'RPAREN'): ('reduce', 29), (44, 'SEMI'): ('reduce', 29), (44, 'EQ'): ('reduce', 29), (44, 'MINUS'): ('reduce', 29), (44, 'PLUS'): ('reduce', 29), (44, 'LBRACE'): ('reduce', 29), (44, 'RBRACKET'): ('reduce', 29), (44, 'LT'): ('reduce', 29), (44, 'STAR'): ('shift', 33), (44, 'SLASH'): ('shift', 32), (45, 'STAR'): ('shift', 33), (45, 'COMMA'): ('reduce', 27), (45, 'RPAREN'): ('reduce', 27), (45, 'SEMI'): ('reduce', 27), (45, 'EQ'): ('reduce', 27), (45, 'MINUS'): ('reduce', 27), (45, 'PLUS'): ('reduce', 27), (45, 'LBRACE'): ('reduce', 27), (45, 'RBRACKET'): ('reduce', 27), (45, 'LT'): ('reduce', 27), (45, 'SLASH'): ('shift', 32), (46, 'STAR'): ('shift', 33), (46, 'COMMA'): ('reduce', 26), (46, 'RPAREN'): ('reduce', 26), (46, 'SEMI'): ('reduce', 26), (46, 'EQ'): ('reduce', 26), (46, 'MINUS'): ('reduce', 26), (46, 'PLUS'): ('reduce', 26), (46, 'LBRACE'): ('reduce', 26), (46, 'RBRACKET'): ('reduce', 26), (46, 'LT'): ('reduce', 26), (46, 'SLASH'): ('shift', 32), (47, 'STAR'): ('shift', 33), (47, 'SLASH'): ('shift', 32), (47, 'COMMA'): ('reduce', 28), (47, 'RPAREN'): ('reduce', 28), (47, 'SEMI'): ('reduce', 28), (47, 'EQ'): ('reduce', 28), (47, 'MINUS'): ('reduce', 28), (47, 'PLUS'): ('reduce', 28), (47, 'LBRACE'): ('reduce', 28), (47, 'RBRACKET'): ('reduce', 28), (47, 'LT'): ('reduce', 28), (48, 'RETURN'): ('reduce', 20), (48, 'FUN'): ('reduce', 20), (48, 'IF'): ('reduce', 20), (48, 'WHILE'): ('reduce', 20), (48, 'RBRACE'): ('reduce', 20), (48, 'ID'): ('reduce', 20), (48, 'LBRACKET'): ('reduce', 20), (48, 'INT'): ('reduce', 20), (48, 'LPAREN'): ('reduce', 20), (48, '$'): ('reduce', 20), (48, 'LBRACE'): ('reduce', 20), (48, 'CLASS'): ('reduce', 20), (49, 'RPAREN'): ('shift', 62), (50, 'EQ'): ('shift', 24), (50, 'SEMI'): ('shift', 63), (50, 'LT'): ('shift', 27), (50, 'PLUS'): ('shift', 26), (50, 'MINUS'): ('shift', 25), (51, 'SEMI'): ('reduce', 32), (51, 'EQ'): ('reduce', 32), (51, 'MINUS'): ('reduce', 32), (51, 'PLUS'): ('reduce', 32), (51, 'SLASH'): ('reduce', 32), (51, 'LBRACE'): ('reduce', 32), (51, 'RPAREN'): ('reduce', 32), (51, 'COMMA'): ('reduce', 32), (51, 'RBRACKET'): ('reduce', 32), (51, 'STAR'): ('reduce', 32), (51, 'LT'): ('reduce', 32), (52, 'SEMI'): ('reduce', 31), (52, 'EQ'): ('reduce', 31), (52, 'MINUS'): ('reduce', 31), (52, 'PLUS'): ('reduce', 31), (52, 'SLASH'): ('reduce', 31), (52, 'LBRACE'): ('reduce', 31), (52, 'RPAREN'): ('reduce', 31), (52, 'COMMA'): ('reduce', 31), (52, 'RBRACKET'): ('reduce', 31), (52, 'STAR'): ('reduce', 31), (52, 'LT'): ('reduce', 31), (53, 'SEMI'): ('reduce', 36), (53, 'EQ'): ('reduce', 36), (53, 'MINUS'): ('reduce', 36), (53, 'PLUS'): ('reduce', 36), (53, 'SLASH'): ('reduce', 36), (53, 'LBRACE'): ('reduce', 36), (53, 'RPAREN'): ('reduce', 36), (53, 'COMMA'): ('reduce', 36), (53, 'RBRACKET'): ('reduce', 36), (53, 'STAR'): ('reduce', 36), (53, 'LT'): ('reduce', 36), (54, 'RETURN'): ('reduce', 21), (54, 'FUN'): ('reduce', 21), (54, 'IF'): ('reduce', 21), (54, 'WHILE'): ('reduce', 21), (54, 'RBRACE'): ('reduce', 21), (54, 'ID'): ('reduce', 21), (54, 'LBRACKET'): ('reduce', 21), (54, 'INT'): ('reduce', 21), (54, 'LPAREN'): ('reduce', 21), (54, '$'): ('reduce', 21), (54, 'LBRACE'): ('reduce', 21), (54, 'CLASS'): ('reduce', 21), (55, 'RETURN'): ('reduce', 9), (55, 'FUN'): ('reduce', 9), (55, 'LBRACE'): ('reduce', 9), (55, 'WHILE'): ('reduce', 9), (55, 'LPAREN'): ('reduce', 9), (55, 'ID'): ('reduce', 9), (55, 'LBRACKET'): ('reduce', 9), (55, 'INT'): ('reduce', 9), (55, 'RBRACE'): ('reduce', 9), (55, 'IF'): ('reduce', 9), (56, 'ID'): ('shift', 65), (56, 'RPAREN'): ('reduce', 14), (57, 'RETURN'): ('reduce', 22), (57, 'FUN'): ('reduce', 22), (57, 'IF'): ('reduce', 22), (57, 'WHILE'): ('reduce', 22), (57, 'RBRACE'): ('reduce', 22), (57, 'ID'): ('reduce', 22), (57, 'LBRACKET'): ('reduce', 22), (57, 'INT'): ('reduce', 22), (57, 'LPAREN'): ('reduce', 22), (57, '$'): ('reduce', 22), (57, 'LBRACE'): ('reduce', 22), (57, 'CLASS'): ('reduce', 22), (58, 'SEMI'): ('reduce', 40), (58, 'EQ'): ('reduce', 40), (58, 'MINUS'): ('reduce', 40), (58, 'PLUS'): ('reduce', 40), (58, 'SLASH'): ('reduce', 40), (58, 'LBRACE'): ('reduce', 40), (58, 'RPAREN'): ('reduce', 40), (58, 'COMMA'): ('reduce', 40), (58, 'RBRACKET'): ('reduce', 40), (58, 'STAR'): ('reduce', 40), (58, 'LT'): ('reduce', 40), (59, 'ID'): ('shift', 29), (59, 'INT'): ('shift', 8), (59, 'LBRACKET'): ('shift', 19), (59, 'LPAREN'): ('shift', 10), (60, 'RETURN'): ('reduce', 17), (60, 'FUN'): ('reduce', 17), (60, 'WHILE'): ('reduce', 17), (60, 'RBRACE'): ('reduce', 17), (60, 'ID'): ('reduce', 17), (60, 'LBRACKET'): ('reduce', 17), (60, 'INT'): ('reduce', 17), (60, 'LBRACE'): ('reduce', 17), (60, 'LPAREN'): ('reduce', 17), (60, '$'): ('reduce', 17), (60, 'IF'): ('reduce', 17), (60, 'CLASS'): ('reduce', 17), (61, 'RETURN'): ('reduce', 18), (61, 'IF'): ('reduce', 18), (61, 'WHILE'): ('reduce', 18), (61, 'LPAREN'): ('reduce', 18), (61, 'ID'): ('reduce', 18), (61, 'LBRACKET'): ('reduce', 18), (61, 'INT'): ('reduce', 18), (61, 'RBRACE'): ('reduce', 18), (61, 'LBRACE'): ('reduce', 18), (62, 'SEMI'): ('reduce', 39), (62, 'EQ'): ('reduce', 39), (62, 'MINUS'): ('reduce', 39), (62, 'PLUS'): ('reduce', 39), (62, 'SLASH'): ('reduce', 39), (62, 'LBRACE'): ('reduce', 39), (62, 'RPAREN'): ('reduce', 39), (62, 'COMMA'): ('reduce', 39), (62, 'RBRACKET'): ('reduce', 39), (62, 'STAR'): ('reduce', 39), (62, 'LT'): ('reduce', 39), (63, 'RETURN'): ('reduce', 23), (63, 'FUN'): ('reduce', 23), (63, 'IF'): ('reduce', 23), (63, 'WHILE'): ('reduce', 23), (63, 'RBRACE'): ('reduce', 23), (63, 'ID'): ('reduce', 23), (63, 'LBRACKET'): ('reduce', 23), (63, 'INT'): ('reduce', 23), (63, 'LPAREN'): ('reduce', 23), (63, '$'): ('reduce', 23), (63, 'LBRACE'): ('reduce', 23), (63, 'CLASS'): ('reduce', 23), (64, 'LPAREN'): ('shift', 10), (64, 'INT'): ('shift', 8), (64, 'FUN'): ('shift', 17), (64, 'LBRACE'): ('shift', 21), (64, 'WHILE'): ('shift', 18), (64, 'LBRACKET'): ('shift', 19), (64, 'IF'): ('shift', 13), (64, 'ID'): ('shift', 4), (64, 'RETURN'): ('shift', 2), (64, 'RBRACE'): ('shift', 72), (65, 'RPAREN'): ('reduce', 16), (65, 'COMMA'): ('reduce', 16), (66, 'RPAREN'): ('reduce', 13), (66, 'COMMA'): ('shift', 73), (67, 'RPAREN'): ('shift', 74), (68, 'MINUS'): ('shift', 25), (68, 'PLUS'): ('shift', 26), (68, 'EQ'): ('shift', 24), (68, 'RPAREN'): ('reduce', 43), (68, 'COMMA'): ('reduce', 43), (68, 'RBRACKET'): ('reduce', 43), (68, 'LT'): ('shift', 27), (69, 'RETURN'): ('reduce', 10), (69, 'FUN'): ('reduce', 10), (69, 'IF'): ('reduce', 10), (69, 'WHILE'): ('reduce', 10), (69, 'LPAREN'): ('reduce', 10), (69, 'ID'): ('reduce', 10), (69, 'LBRACKET'): ('reduce', 10), (69, 'INT'): ('reduce', 10), (69, 'RBRACE'): ('reduce', 10), (69, 'LBRACE'): ('reduce', 10), (70, 'RETURN'): ('reduce', 8), (70, 'FUN'): ('reduce', 8), (70, 'LBRACE'): ('reduce', 8), (70, 'WHILE'): ('reduce', 8), (70, 'LPAREN'): ('reduce', 8), (70, 'ID'): ('reduce', 8), (70, 'LBRACKET'): ('reduce', 8), (70, 'INT'): ('reduce', 8), (70, 'RBRACE'): ('reduce', 8), (70, 'IF'): ('reduce', 8), (71, 'RETURN'): ('reduce', 11), (71, 'FUN'): ('reduce', 11), (71, 'IF'): ('reduce', 11), (71, 'WHILE'): ('reduce', 11), (71, 'LPAREN'): ('reduce', 11), (71, 'ID'): ('reduce', 11), (71, 'LBRACKET'): ('reduce', 11), (71, 'INT'): ('reduce', 11), (71, 'RBRACE'): ('reduce', 11), (71, 'LBRACE'): ('reduce', 11), (72, 'RETURN'): ('reduce', 7), (72, 'FUN'): ('reduce', 7), (72, 'LBRACE'): ('reduce', 7), (72, 'WHILE'): ('reduce', 7), (72, 'LPAREN'): ('reduce', 7), (72, 'ID'): ('reduce', 7), (72, 'LBRACKET'): ('reduce', 7), (72, 'INT'): ('reduce', 7), (72, '$'): ('reduce', 7), (72, 'IF'): ('reduce', 7), (72, 'CLASS'): ('reduce', 7), (73, 'ID'): ('shift', 75), (74, 'LBRACE'): ('shift', 21), (75, 'RPAREN'): ('reduce', 15), (75, 'COMMA'): ('reduce', 15), (76, 'RETURN'): ('reduce', 12), (76, 'FUN'): ('reduce', 12), (76, 'IF'): ('reduce', 12), (76, 'WHILE'): ('reduce', 12), (76, 'RBRACE'): ('reduce', 12), (76, 'ID'): ('reduce', 12), (76, 'LBRACKET'): ('reduce', 12), (76, 'INT'): ('reduce', 12), (76, 'LPAREN'): ('reduce', 12), (76, '$'): ('reduce', 12), (76, 'LBRACE'): ('reduce', 12), (76, 'CLASS'): ('reduce', 12)}
GOTO = {(0, 'factor'): 16, (0, 'block'): 15, (0, 'decl_list'): 7, (0, 'decl'): 5, (0, 'term'): 6, (0, 'stmt'): 20, (0, 'expr'): 1, (0, 'fun_decl'): 9, (0, 'call'): 3, (0, 'list'): 12, (0, 'class_decl'): 22, (0, 'program'): 11, (2, 'expr'): 28, (2, 'term'): 6, (2, 'factor'): 16, (2, 'call'): 3, (2, 'list'): 12, (7, 'factor'): 16, (7, 'block'): 15, (7, 'term'): 6, (7, 'stmt'): 20, (7, 'expr'): 1, (7, 'fun_decl'): 9, (7, 'call'): 3, (7, 'list'): 12, (7, 'class_decl'): 22, (7, 'decl'): 34, (10, 'expr'): 35, (10, 'call'): 3, (10, 'list'): 12, (10, 'term'): 6, (10, 'factor'): 16, (13, 'expr'): 36, (13, 'term'): 6, (13, 'list'): 12, (13, 'call'): 3, (13, 'factor'): 16, (18, 'expr'): 39, (18, 'term'): 6, (18, 'list'): 12, (18, 'call'): 3, (18, 'factor'): 16, (19, 'arg_list'): 40, (19, 'factor'): 16, (19, 'expr'): 41, (19, 'expr_list'): 42, (19, 'term'): 6, (19, 'call'): 3, (19, 'list'): 12, (21, 'stmt_list'): 43, (24, 'term'): 44, (24, 'factor'): 16, (24, 'call'): 3, (24, 'list'): 12, (25, 'term'): 45, (25, 'factor'): 16, (25, 'call'): 3, (25, 'list'): 12, (26, 'term'): 46, (26, 'factor'): 16, (26, 'call'): 3, (26, 'list'): 12, (27, 'term'): 47, (27, 'factor'): 16, (27, 'call'): 3, (27, 'list'): 12, (30, 'expr'): 41, (30, 'term'): 6, (30, 'expr_list'): 42, (30, 'arg_list'): 49, (30, 'factor'): 16, (30, 'call'): 3, (30, 'list'): 12, (31, 'expr'): 50, (31, 'term'): 6, (31, 'factor'): 16, (31, 'call'): 3, (31, 'list'): 12, (32, 'factor'): 51, (32, 'call'): 3, (32, 'list'): 12, (33, 'factor'): 52, (33, 'call'): 3, (33, 'list'): 12, (36, 'block'): 54, (39, 'block'): 57, (43, 'factor'): 16, (43, 'term'): 6, (43, 'expr'): 1, (43, 'call'): 3, (43, 'list'): 12, (43, 'block'): 15, (43, 'stmt'): 61, (55, 'member_list'): 64, (56, 'id_list'): 66, (56, 'param_list'): 67, (59, 'expr'): 68, (59, 'term'): 6, (59, 'factor'): 16, (59, 'call'): 3, (59, 'list'): 12, (64, 'factor'): 16, (64, 'term'): 6, (64, 'expr'): 1, (64, 'call'): 3, (64, 'list'): 12, (64, 'fun_decl'): 69, (64, 'stmt'): 71, (64, 'block'): 15, (64, 'member'): 70, (74, 'block'): 76}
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
