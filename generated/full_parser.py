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
ACTION = {(0, 'INT'): ('shift', 17), (0, 'ID'): ('shift', 12), (0, 'WHILE'): ('shift', 11), (0, 'IF'): ('shift', 7), (0, 'CLASS'): ('shift', 22), (0, 'LBRACE'): ('shift', 16), (0, 'FUN'): ('shift', 20), (0, 'LBRACKET'): ('shift', 3), (0, 'LPAREN'): ('shift', 10), (0, 'RETURN'): ('shift', 8), (1, 'PLUS'): ('reduce', 35), (1, 'EQ'): ('reduce', 35), (1, 'COMMA'): ('reduce', 35), (1, 'STAR'): ('reduce', 35), (1, 'MINUS'): ('reduce', 35), (1, 'LBRACE'): ('reduce', 35), (1, 'RPAREN'): ('reduce', 35), (1, 'LT'): ('reduce', 35), (1, 'SLASH'): ('reduce', 35), (1, 'RBRACKET'): ('reduce', 35), (1, 'SEMI'): ('reduce', 35), (2, 'ID'): ('reduce', 3), (2, 'LBRACE'): ('reduce', 3), (2, 'RETURN'): ('reduce', 3), (2, 'INT'): ('reduce', 3), (2, 'FUN'): ('reduce', 3), (2, '$'): ('reduce', 3), (2, 'CLASS'): ('reduce', 3), (2, 'WHILE'): ('reduce', 3), (2, 'LPAREN'): ('reduce', 3), (2, 'LBRACKET'): ('reduce', 3), (2, 'IF'): ('reduce', 3), (3, 'ID'): ('shift', 23), (3, 'RBRACKET'): ('reduce', 42), (3, 'LBRACKET'): ('shift', 3), (3, 'LPAREN'): ('shift', 10), (3, 'INT'): ('shift', 17), (4, 'ID'): ('reduce', 5), (4, 'LBRACE'): ('reduce', 5), (4, 'RETURN'): ('reduce', 5), (4, 'INT'): ('reduce', 5), (4, 'FUN'): ('reduce', 5), (4, '$'): ('reduce', 5), (4, 'CLASS'): ('reduce', 5), (4, 'WHILE'): ('reduce', 5), (4, 'LPAREN'): ('reduce', 5), (4, 'LBRACKET'): ('reduce', 5), (4, 'IF'): ('reduce', 5), (5, 'ID'): ('reduce', 6), (5, 'LBRACE'): ('reduce', 6), (5, 'RETURN'): ('reduce', 6), (5, 'INT'): ('reduce', 6), (5, 'FUN'): ('reduce', 6), (5, '$'): ('reduce', 6), (5, 'CLASS'): ('reduce', 6), (5, 'WHILE'): ('reduce', 6), (5, 'LPAREN'): ('reduce', 6), (5, 'LBRACKET'): ('reduce', 6), (5, 'IF'): ('reduce', 6), (6, 'INT'): ('shift', 17), (6, 'ID'): ('shift', 12), (6, 'WHILE'): ('shift', 11), (6, 'IF'): ('shift', 7), (6, 'CLASS'): ('shift', 22), (6, 'LBRACE'): ('shift', 16), (6, 'FUN'): ('shift', 20), (6, 'LBRACKET'): ('shift', 3), (6, 'LPAREN'): ('shift', 10), (6, 'RETURN'): ('shift', 8), (6, '$'): ('reduce', 1), (7, 'LBRACKET'): ('shift', 3), (7, 'LPAREN'): ('shift', 10), (7, 'INT'): ('shift', 17), (7, 'ID'): ('shift', 23), (8, 'LPAREN'): ('shift', 10), (8, 'INT'): ('shift', 17), (8, 'ID'): ('shift', 23), (8, 'LBRACKET'): ('shift', 3), (9, 'ID'): ('reduce', 25), (9, '$'): ('reduce', 25), (9, 'LBRACKET'): ('reduce', 25), (9, 'IF'): ('reduce', 25), (9, 'LBRACE'): ('reduce', 25), (9, 'INT'): ('reduce', 25), (9, 'RETURN'): ('reduce', 25), (9, 'RBRACE'): ('reduce', 25), (9, 'FUN'): ('reduce', 25), (9, 'CLASS'): ('reduce', 25), (9, 'WHILE'): ('reduce', 25), (9, 'LPAREN'): ('reduce', 25), (10, 'LPAREN'): ('shift', 10), (10, 'INT'): ('shift', 17), (10, 'ID'): ('shift', 23), (10, 'LBRACKET'): ('shift', 3), (11, 'LBRACKET'): ('shift', 3), (11, 'LPAREN'): ('shift', 10), (11, 'INT'): ('shift', 17), (11, 'ID'): ('shift', 23), (12, 'ASSIGN'): ('shift', 33), (12, 'PLUS'): ('reduce', 37), (12, 'EQ'): ('reduce', 37), (12, 'LT'): ('reduce', 37), (12, 'SLASH'): ('reduce', 37), (12, 'SEMI'): ('reduce', 37), (12, 'STAR'): ('reduce', 37), (12, 'MINUS'): ('reduce', 37), (12, 'LPAREN'): ('shift', 32), (13, 'PLUS'): ('reduce', 33), (13, 'EQ'): ('reduce', 33), (13, 'COMMA'): ('reduce', 33), (13, 'STAR'): ('reduce', 33), (13, 'MINUS'): ('reduce', 33), (13, 'LBRACE'): ('reduce', 33), (13, 'RPAREN'): ('reduce', 33), (13, 'LT'): ('reduce', 33), (13, 'SLASH'): ('reduce', 33), (13, 'RBRACKET'): ('reduce', 33), (13, 'SEMI'): ('reduce', 33), (14, 'ID'): ('reduce', 4), (14, 'LBRACE'): ('reduce', 4), (14, 'RETURN'): ('reduce', 4), (14, 'INT'): ('reduce', 4), (14, 'FUN'): ('reduce', 4), (14, '$'): ('reduce', 4), (14, 'CLASS'): ('reduce', 4), (14, 'WHILE'): ('reduce', 4), (14, 'LPAREN'): ('reduce', 4), (14, 'LBRACKET'): ('reduce', 4), (14, 'IF'): ('reduce', 4), (15, 'LT'): ('shift', 36), (15, 'MINUS'): ('shift', 38), (15, 'SEMI'): ('shift', 37), (15, 'EQ'): ('shift', 35), (15, 'PLUS'): ('shift', 34), (16, 'ID'): ('reduce', 19), (16, 'LBRACE'): ('reduce', 19), (16, 'RETURN'): ('reduce', 19), (16, 'RBRACE'): ('reduce', 19), (16, 'INT'): ('reduce', 19), (16, 'LPAREN'): ('reduce', 19), (16, 'WHILE'): ('reduce', 19), (16, 'LBRACKET'): ('reduce', 19), (16, 'IF'): ('reduce', 19), (17, 'PLUS'): ('reduce', 38), (17, 'EQ'): ('reduce', 38), (17, 'COMMA'): ('reduce', 38), (17, 'STAR'): ('reduce', 38), (17, 'MINUS'): ('reduce', 38), (17, 'LBRACE'): ('reduce', 38), (17, 'RPAREN'): ('reduce', 38), (17, 'LT'): ('reduce', 38), (17, 'SLASH'): ('reduce', 38), (17, 'RBRACKET'): ('reduce', 38), (17, 'SEMI'): ('reduce', 38), (18, 'SLASH'): ('shift', 40), (18, 'STAR'): ('shift', 41), (18, 'LBRACE'): ('reduce', 30), (18, 'PLUS'): ('reduce', 30), (18, 'RPAREN'): ('reduce', 30), (18, 'LT'): ('reduce', 30), (18, 'EQ'): ('reduce', 30), (18, 'RBRACKET'): ('reduce', 30), (18, 'COMMA'): ('reduce', 30), (18, 'SEMI'): ('reduce', 30), (18, 'MINUS'): ('reduce', 30), (19, 'PLUS'): ('reduce', 34), (19, 'EQ'): ('reduce', 34), (19, 'COMMA'): ('reduce', 34), (19, 'STAR'): ('reduce', 34), (19, 'MINUS'): ('reduce', 34), (19, 'LBRACE'): ('reduce', 34), (19, 'RPAREN'): ('reduce', 34), (19, 'LT'): ('reduce', 34), (19, 'SLASH'): ('reduce', 34), (19, 'RBRACKET'): ('reduce', 34), (19, 'SEMI'): ('reduce', 34), (20, 'ID'): ('shift', 42), (21, '$'): ('accept', None), (22, 'ID'): ('shift', 43), (23, 'PLUS'): ('reduce', 37), (23, 'EQ'): ('reduce', 37), (23, 'COMMA'): ('reduce', 37), (23, 'STAR'): ('reduce', 37), (23, 'MINUS'): ('reduce', 37), (23, 'LBRACE'): ('reduce', 37), (23, 'RPAREN'): ('reduce', 37), (23, 'LT'): ('reduce', 37), (23, 'SLASH'): ('reduce', 37), (23, 'RBRACKET'): ('reduce', 37), (23, 'SEMI'): ('reduce', 37), (23, 'LPAREN'): ('shift', 32), (24, 'RBRACKET'): ('shift', 44), (25, 'RBRACKET'): ('reduce', 41), (25, 'RPAREN'): ('reduce', 41), (25, 'COMMA'): ('shift', 45), (26, 'LT'): ('shift', 36), (26, 'RBRACKET'): ('reduce', 44), (26, 'COMMA'): ('reduce', 44), (26, 'RPAREN'): ('reduce', 44), (26, 'MINUS'): ('shift', 38), (26, 'EQ'): ('shift', 35), (26, 'PLUS'): ('shift', 34), (27, 'ID'): ('reduce', 2), (27, 'LBRACE'): ('reduce', 2), (27, 'RETURN'): ('reduce', 2), (27, 'INT'): ('reduce', 2), (27, 'FUN'): ('reduce', 2), (27, '$'): ('reduce', 2), (27, 'CLASS'): ('reduce', 2), (27, 'WHILE'): ('reduce', 2), (27, 'LPAREN'): ('reduce', 2), (27, 'LBRACKET'): ('reduce', 2), (27, 'IF'): ('reduce', 2), (28, 'MINUS'): ('shift', 38), (28, 'LBRACE'): ('shift', 16), (28, 'EQ'): ('shift', 35), (28, 'PLUS'): ('shift', 34), (28, 'LT'): ('shift', 36), (29, 'LT'): ('shift', 36), (29, 'MINUS'): ('shift', 38), (29, 'EQ'): ('shift', 35), (29, 'SEMI'): ('shift', 47), (29, 'PLUS'): ('shift', 34), (30, 'LT'): ('shift', 36), (30, 'MINUS'): ('shift', 38), (30, 'EQ'): ('shift', 35), (30, 'RPAREN'): ('shift', 48), (30, 'PLUS'): ('shift', 34), (31, 'MINUS'): ('shift', 38), (31, 'LBRACE'): ('shift', 16), (31, 'EQ'): ('shift', 35), (31, 'PLUS'): ('shift', 34), (31, 'LT'): ('shift', 36), (32, 'LBRACKET'): ('shift', 3), (32, 'LPAREN'): ('shift', 10), (32, 'ID'): ('shift', 23), (32, 'INT'): ('shift', 17), (32, 'RPAREN'): ('reduce', 42), (33, 'LPAREN'): ('shift', 10), (33, 'INT'): ('shift', 17), (33, 'ID'): ('shift', 23), (33, 'LBRACKET'): ('shift', 3), (34, 'LPAREN'): ('shift', 10), (34, 'INT'): ('shift', 17), (34, 'ID'): ('shift', 23), (34, 'LBRACKET'): ('shift', 3), (35, 'LPAREN'): ('shift', 10), (35, 'INT'): ('shift', 17), (35, 'ID'): ('shift', 23), (35, 'LBRACKET'): ('shift', 3), (36, 'LPAREN'): ('shift', 10), (36, 'INT'): ('shift', 17), (36, 'ID'): ('shift', 23), (36, 'LBRACKET'): ('shift', 3), (37, 'ID'): ('reduce', 24), (37, '$'): ('reduce', 24), (37, 'LBRACKET'): ('reduce', 24), (37, 'IF'): ('reduce', 24), (37, 'LBRACE'): ('reduce', 24), (37, 'INT'): ('reduce', 24), (37, 'RETURN'): ('reduce', 24), (37, 'RBRACE'): ('reduce', 24), (37, 'FUN'): ('reduce', 24), (37, 'CLASS'): ('reduce', 24), (37, 'WHILE'): ('reduce', 24), (37, 'LPAREN'): ('reduce', 24), (38, 'LPAREN'): ('shift', 10), (38, 'INT'): ('shift', 17), (38, 'ID'): ('shift', 23), (38, 'LBRACKET'): ('shift', 3), (39, 'INT'): ('shift', 17), (39, 'ID'): ('shift', 12), (39, 'RETURN'): ('shift', 8), (39, 'WHILE'): ('shift', 11), (39, 'IF'): ('shift', 7), (39, 'LBRACE'): ('shift', 16), (39, 'LBRACKET'): ('shift', 3), (39, 'LPAREN'): ('shift', 10), (39, 'RBRACE'): ('shift', 56), (40, 'LPAREN'): ('shift', 10), (40, 'INT'): ('shift', 17), (40, 'ID'): ('shift', 23), (40, 'LBRACKET'): ('shift', 3), (41, 'LPAREN'): ('shift', 10), (41, 'INT'): ('shift', 17), (41, 'ID'): ('shift', 23), (41, 'LBRACKET'): ('shift', 3), (42, 'LPAREN'): ('shift', 60), (43, 'LBRACE'): ('shift', 61), (44, 'PLUS'): ('reduce', 40), (44, 'EQ'): ('reduce', 40), (44, 'COMMA'): ('reduce', 40), (44, 'STAR'): ('reduce', 40), (44, 'MINUS'): ('reduce', 40), (44, 'LBRACE'): ('reduce', 40), (44, 'RPAREN'): ('reduce', 40), (44, 'LT'): ('reduce', 40), (44, 'SLASH'): ('reduce', 40), (44, 'RBRACKET'): ('reduce', 40), (44, 'SEMI'): ('reduce', 40), (45, 'LBRACKET'): ('shift', 3), (45, 'LPAREN'): ('shift', 10), (45, 'ID'): ('shift', 23), (45, 'INT'): ('shift', 17), (46, 'ID'): ('reduce', 21), (46, '$'): ('reduce', 21), (46, 'LBRACKET'): ('reduce', 21), (46, 'IF'): ('reduce', 21), (46, 'LBRACE'): ('reduce', 21), (46, 'INT'): ('reduce', 21), (46, 'RETURN'): ('reduce', 21), (46, 'RBRACE'): ('reduce', 21), (46, 'FUN'): ('reduce', 21), (46, 'CLASS'): ('reduce', 21), (46, 'WHILE'): ('reduce', 21), (46, 'LPAREN'): ('reduce', 21), (47, 'ID'): ('reduce', 20), (47, '$'): ('reduce', 20), (47, 'LBRACKET'): ('reduce', 20), (47, 'IF'): ('reduce', 20), (47, 'LBRACE'): ('reduce', 20), (47, 'INT'): ('reduce', 20), (47, 'RETURN'): ('reduce', 20), (47, 'RBRACE'): ('reduce', 20), (47, 'FUN'): ('reduce', 20), (47, 'CLASS'): ('reduce', 20), (47, 'WHILE'): ('reduce', 20), (47, 'LPAREN'): ('reduce', 20), (48, 'PLUS'): ('reduce', 36), (48, 'EQ'): ('reduce', 36), (48, 'COMMA'): ('reduce', 36), (48, 'STAR'): ('reduce', 36), (48, 'MINUS'): ('reduce', 36), (48, 'LBRACE'): ('reduce', 36), (48, 'RPAREN'): ('reduce', 36), (48, 'LT'): ('reduce', 36), (48, 'SLASH'): ('reduce', 36), (48, 'RBRACKET'): ('reduce', 36), (48, 'SEMI'): ('reduce', 36), (49, 'ID'): ('reduce', 22), (49, '$'): ('reduce', 22), (49, 'LBRACKET'): ('reduce', 22), (49, 'IF'): ('reduce', 22), (49, 'LBRACE'): ('reduce', 22), (49, 'INT'): ('reduce', 22), (49, 'RETURN'): ('reduce', 22), (49, 'RBRACE'): ('reduce', 22), (49, 'FUN'): ('reduce', 22), (49, 'CLASS'): ('reduce', 22), (49, 'WHILE'): ('reduce', 22), (49, 'LPAREN'): ('reduce', 22), (50, 'RPAREN'): ('shift', 63), (51, 'LT'): ('shift', 36), (51, 'MINUS'): ('shift', 38), (51, 'EQ'): ('shift', 35), (51, 'SEMI'): ('shift', 64), (51, 'PLUS'): ('shift', 34), (52, 'SLASH'): ('shift', 40), (52, 'STAR'): ('shift', 41), (52, 'LBRACE'): ('reduce', 26), (52, 'PLUS'): ('reduce', 26), (52, 'RPAREN'): ('reduce', 26), (52, 'LT'): ('reduce', 26), (52, 'EQ'): ('reduce', 26), (52, 'RBRACKET'): ('reduce', 26), (52, 'COMMA'): ('reduce', 26), (52, 'SEMI'): ('reduce', 26), (52, 'MINUS'): ('reduce', 26), (53, 'SLASH'): ('shift', 40), (53, 'LBRACE'): ('reduce', 29), (53, 'PLUS'): ('reduce', 29), (53, 'RPAREN'): ('reduce', 29), (53, 'LT'): ('reduce', 29), (53, 'EQ'): ('reduce', 29), (53, 'RBRACKET'): ('reduce', 29), (53, 'COMMA'): ('reduce', 29), (53, 'SEMI'): ('reduce', 29), (53, 'MINUS'): ('reduce', 29), (53, 'STAR'): ('shift', 41), (54, 'SLASH'): ('shift', 40), (54, 'LBRACE'): ('reduce', 28), (54, 'PLUS'): ('reduce', 28), (54, 'RPAREN'): ('reduce', 28), (54, 'LT'): ('reduce', 28), (54, 'EQ'): ('reduce', 28), (54, 'RBRACKET'): ('reduce', 28), (54, 'COMMA'): ('reduce', 28), (54, 'SEMI'): ('reduce', 28), (54, 'MINUS'): ('reduce', 28), (54, 'STAR'): ('shift', 41), (55, 'LBRACE'): ('reduce', 27), (55, 'PLUS'): ('reduce', 27), (55, 'RPAREN'): ('reduce', 27), (55, 'LT'): ('reduce', 27), (55, 'EQ'): ('reduce', 27), (55, 'RBRACKET'): ('reduce', 27), (55, 'COMMA'): ('reduce', 27), (55, 'SEMI'): ('reduce', 27), (55, 'MINUS'): ('reduce', 27), (55, 'SLASH'): ('shift', 40), (55, 'STAR'): ('shift', 41), (56, 'ID'): ('reduce', 17), (56, '$'): ('reduce', 17), (56, 'LBRACKET'): ('reduce', 17), (56, 'IF'): ('reduce', 17), (56, 'LBRACE'): ('reduce', 17), (56, 'INT'): ('reduce', 17), (56, 'RETURN'): ('reduce', 17), (56, 'RBRACE'): ('reduce', 17), (56, 'FUN'): ('reduce', 17), (56, 'CLASS'): ('reduce', 17), (56, 'WHILE'): ('reduce', 17), (56, 'LPAREN'): ('reduce', 17), (57, 'ID'): ('reduce', 18), (57, 'LBRACE'): ('reduce', 18), (57, 'RETURN'): ('reduce', 18), (57, 'RBRACE'): ('reduce', 18), (57, 'INT'): ('reduce', 18), (57, 'LPAREN'): ('reduce', 18), (57, 'WHILE'): ('reduce', 18), (57, 'LBRACKET'): ('reduce', 18), (57, 'IF'): ('reduce', 18), (58, 'PLUS'): ('reduce', 32), (58, 'EQ'): ('reduce', 32), (58, 'COMMA'): ('reduce', 32), (58, 'STAR'): ('reduce', 32), (58, 'MINUS'): ('reduce', 32), (58, 'LBRACE'): ('reduce', 32), (58, 'RPAREN'): ('reduce', 32), (58, 'LT'): ('reduce', 32), (58, 'SLASH'): ('reduce', 32), (58, 'RBRACKET'): ('reduce', 32), (58, 'SEMI'): ('reduce', 32), (59, 'PLUS'): ('reduce', 31), (59, 'EQ'): ('reduce', 31), (59, 'COMMA'): ('reduce', 31), (59, 'STAR'): ('reduce', 31), (59, 'MINUS'): ('reduce', 31), (59, 'LBRACE'): ('reduce', 31), (59, 'RPAREN'): ('reduce', 31), (59, 'LT'): ('reduce', 31), (59, 'SLASH'): ('reduce', 31), (59, 'RBRACKET'): ('reduce', 31), (59, 'SEMI'): ('reduce', 31), (60, 'ID'): ('shift', 66), (60, 'RPAREN'): ('reduce', 14), (61, 'ID'): ('reduce', 9), (61, 'LBRACE'): ('reduce', 9), (61, 'RETURN'): ('reduce', 9), (61, 'RBRACE'): ('reduce', 9), (61, 'INT'): ('reduce', 9), (61, 'FUN'): ('reduce', 9), (61, 'LPAREN'): ('reduce', 9), (61, 'WHILE'): ('reduce', 9), (61, 'LBRACKET'): ('reduce', 9), (61, 'IF'): ('reduce', 9), (62, 'RBRACKET'): ('reduce', 43), (62, 'COMMA'): ('reduce', 43), (62, 'RPAREN'): ('reduce', 43), (62, 'LT'): ('shift', 36), (62, 'MINUS'): ('shift', 38), (62, 'EQ'): ('shift', 35), (62, 'PLUS'): ('shift', 34), (63, 'PLUS'): ('reduce', 39), (63, 'EQ'): ('reduce', 39), (63, 'COMMA'): ('reduce', 39), (63, 'STAR'): ('reduce', 39), (63, 'MINUS'): ('reduce', 39), (63, 'LBRACE'): ('reduce', 39), (63, 'RPAREN'): ('reduce', 39), (63, 'LT'): ('reduce', 39), (63, 'SLASH'): ('reduce', 39), (63, 'RBRACKET'): ('reduce', 39), (63, 'SEMI'): ('reduce', 39), (64, 'ID'): ('reduce', 23), (64, '$'): ('reduce', 23), (64, 'LBRACKET'): ('reduce', 23), (64, 'IF'): ('reduce', 23), (64, 'LBRACE'): ('reduce', 23), (64, 'INT'): ('reduce', 23), (64, 'RETURN'): ('reduce', 23), (64, 'RBRACE'): ('reduce', 23), (64, 'FUN'): ('reduce', 23), (64, 'CLASS'): ('reduce', 23), (64, 'WHILE'): ('reduce', 23), (64, 'LPAREN'): ('reduce', 23), (65, 'RPAREN'): ('shift', 69), (66, 'COMMA'): ('reduce', 16), (66, 'RPAREN'): ('reduce', 16), (67, 'COMMA'): ('shift', 70), (67, 'RPAREN'): ('reduce', 13), (68, 'INT'): ('shift', 17), (68, 'ID'): ('shift', 12), (68, 'RETURN'): ('shift', 8), (68, 'RBRACE'): ('shift', 73), (68, 'WHILE'): ('shift', 11), (68, 'IF'): ('shift', 7), (68, 'LBRACKET'): ('shift', 3), (68, 'LPAREN'): ('shift', 10), (68, 'LBRACE'): ('shift', 16), (68, 'FUN'): ('shift', 20), (69, 'LBRACE'): ('shift', 16), (70, 'ID'): ('shift', 76), (71, 'ID'): ('reduce', 10), (71, 'LBRACE'): ('reduce', 10), (71, 'RBRACE'): ('reduce', 10), (71, 'RETURN'): ('reduce', 10), (71, 'INT'): ('reduce', 10), (71, 'FUN'): ('reduce', 10), (71, 'LPAREN'): ('reduce', 10), (71, 'WHILE'): ('reduce', 10), (71, 'LBRACKET'): ('reduce', 10), (71, 'IF'): ('reduce', 10), (72, 'ID'): ('reduce', 11), (72, 'LBRACE'): ('reduce', 11), (72, 'RBRACE'): ('reduce', 11), (72, 'RETURN'): ('reduce', 11), (72, 'INT'): ('reduce', 11), (72, 'FUN'): ('reduce', 11), (72, 'LPAREN'): ('reduce', 11), (72, 'WHILE'): ('reduce', 11), (72, 'LBRACKET'): ('reduce', 11), (72, 'IF'): ('reduce', 11), (73, 'ID'): ('reduce', 7), (73, 'LBRACE'): ('reduce', 7), (73, 'RETURN'): ('reduce', 7), (73, 'INT'): ('reduce', 7), (73, 'FUN'): ('reduce', 7), (73, '$'): ('reduce', 7), (73, 'CLASS'): ('reduce', 7), (73, 'WHILE'): ('reduce', 7), (73, 'LPAREN'): ('reduce', 7), (73, 'LBRACKET'): ('reduce', 7), (73, 'IF'): ('reduce', 7), (74, 'ID'): ('reduce', 8), (74, 'LBRACE'): ('reduce', 8), (74, 'RETURN'): ('reduce', 8), (74, 'RBRACE'): ('reduce', 8), (74, 'INT'): ('reduce', 8), (74, 'FUN'): ('reduce', 8), (74, 'LPAREN'): ('reduce', 8), (74, 'WHILE'): ('reduce', 8), (74, 'LBRACKET'): ('reduce', 8), (74, 'IF'): ('reduce', 8), (75, 'ID'): ('reduce', 12), (75, '$'): ('reduce', 12), (75, 'LBRACKET'): ('reduce', 12), (75, 'IF'): ('reduce', 12), (75, 'LBRACE'): ('reduce', 12), (75, 'INT'): ('reduce', 12), (75, 'RETURN'): ('reduce', 12), (75, 'RBRACE'): ('reduce', 12), (75, 'FUN'): ('reduce', 12), (75, 'CLASS'): ('reduce', 12), (75, 'WHILE'): ('reduce', 12), (75, 'LPAREN'): ('reduce', 12), (76, 'COMMA'): ('reduce', 15), (76, 'RPAREN'): ('reduce', 15)}
GOTO = {(0, 'expr'): 15, (0, 'decl'): 2, (0, 'decl_list'): 6, (0, 'class_decl'): 14, (0, 'call'): 19, (0, 'block'): 9, (0, 'list'): 1, (0, 'term'): 18, (0, 'fun_decl'): 4, (0, 'factor'): 13, (0, 'program'): 21, (0, 'stmt'): 5, (3, 'term'): 18, (3, 'expr'): 26, (3, 'expr_list'): 25, (3, 'call'): 19, (3, 'list'): 1, (3, 'arg_list'): 24, (3, 'factor'): 13, (6, 'expr'): 15, (6, 'class_decl'): 14, (6, 'decl'): 27, (6, 'call'): 19, (6, 'block'): 9, (6, 'list'): 1, (6, 'term'): 18, (6, 'fun_decl'): 4, (6, 'factor'): 13, (6, 'stmt'): 5, (7, 'call'): 19, (7, 'expr'): 28, (7, 'term'): 18, (7, 'list'): 1, (7, 'factor'): 13, (8, 'term'): 18, (8, 'expr'): 29, (8, 'call'): 19, (8, 'list'): 1, (8, 'factor'): 13, (10, 'expr'): 30, (10, 'factor'): 13, (10, 'term'): 18, (10, 'call'): 19, (10, 'list'): 1, (11, 'call'): 19, (11, 'expr'): 31, (11, 'term'): 18, (11, 'list'): 1, (11, 'factor'): 13, (16, 'stmt_list'): 39, (28, 'block'): 46, (31, 'block'): 49, (32, 'arg_list'): 50, (32, 'expr'): 26, (32, 'factor'): 13, (32, 'expr_list'): 25, (32, 'term'): 18, (32, 'call'): 19, (32, 'list'): 1, (33, 'term'): 18, (33, 'expr'): 51, (33, 'call'): 19, (33, 'list'): 1, (33, 'factor'): 13, (34, 'factor'): 13, (34, 'list'): 1, (34, 'term'): 52, (34, 'call'): 19, (35, 'factor'): 13, (35, 'term'): 53, (35, 'call'): 19, (35, 'list'): 1, (36, 'factor'): 13, (36, 'term'): 54, (36, 'call'): 19, (36, 'list'): 1, (38, 'factor'): 13, (38, 'list'): 1, (38, 'term'): 55, (38, 'call'): 19, (39, 'expr'): 15, (39, 'stmt'): 57, (39, 'call'): 19, (39, 'list'): 1, (39, 'term'): 18, (39, 'block'): 9, (39, 'factor'): 13, (40, 'call'): 19, (40, 'factor'): 58, (40, 'list'): 1, (41, 'factor'): 59, (41, 'call'): 19, (41, 'list'): 1, (45, 'call'): 19, (45, 'expr'): 62, (45, 'list'): 1, (45, 'term'): 18, (45, 'factor'): 13, (60, 'id_list'): 67, (60, 'param_list'): 65, (61, 'member_list'): 68, (68, 'expr'): 15, (68, 'stmt'): 72, (68, 'call'): 19, (68, 'list'): 1, (68, 'term'): 18, (68, 'fun_decl'): 71, (68, 'member'): 74, (68, 'factor'): 13, (68, 'block'): 9, (69, 'block'): 75}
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
