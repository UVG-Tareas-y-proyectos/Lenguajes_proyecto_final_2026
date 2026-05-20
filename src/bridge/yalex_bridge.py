"""
yalex_bridge.py - Conecta YALex con YAPar

Recibe la lista de Token del lexer y la adapta para que
los analizadores sintácticos (SLR, LALR, LL1) puedan consumirla.
"""

try:
    from shared.tok import Token, EOF_TOKEN
except ImportError:
    from tok import Token, EOF_TOKEN


class TokenStream:
    """
    Flujo de tokens con interfaz de consumo para el parser.
    Filtra automáticamente los tokens ignorados (espacios, saltos, etc).
    """

    def __init__(self, tokens: list, ignored_types: set = None):
        """
        tokens       - lista de Token producida por el lexer
        ignored_types - tipos a ignorar, e.g. {'WS', 'NEWLINE'}
        """
        self.ignored = ignored_types or set()
        self._tokens = [t for t in tokens if t.type not in self.ignored]
        self._pos = 0

    def peek(self) -> Token:
        """Retorna el token actual sin consumirlo."""
        if self._pos < len(self._tokens):
            return self._tokens[self._pos]
        return EOF_TOKEN

    def consume(self) -> Token:
        """Consume y retorna el token actual."""
        tok = self.peek()
        if self._pos < len(self._tokens):
            self._pos += 1
        return tok

    def as_type_list(self) -> list:
        """
        Retorna solo los tipos de token como lista de strings.
        Formato que usan las tablas SLR/LALR/LL1 para el parsing.
        Ejemplo: ['ID', 'IGUAL', 'ID', 'SUMA', 'INT', '$']
        """
        return [t.type for t in self._tokens]

    def remaining(self) -> list:
        """Tokens que aún no se han consumido."""
        return self._tokens[self._pos:]

    def __len__(self):
        return len(self._tokens)

    def __repr__(self):
        return f"TokenStream({[t.type for t in self._tokens]})"


def tokens_from_lexer(lexer_module, source_text: str,
                      ignored_types: set = None) -> TokenStream:
    """
    Ejecuta el lexer sobre el texto fuente y retorna un TokenStream.

    Parámetros:
        lexer_module  - módulo Python generado por YALex (tiene función 'tokenize')
        source_text   - texto a analizar
        ignored_types - tipos de token a descartar (ej: {'WS'})
    """
    raw_tokens = lexer_module.tokenize(source_text)
    return TokenStream(raw_tokens, ignored_types)


def tokens_from_file(lexer_module, filepath: str,
                     ignored_types: set = None) -> TokenStream:
    """Versión que lee el texto desde un archivo."""
    with open(filepath, 'r', encoding='utf-8') as f:
        text = f.read()
    return tokens_from_lexer(lexer_module, text, ignored_types)



def validate_tokens(stream: TokenStream, grammar_terminals: set) -> list:
    """
    Verifica que todos los tokens del stream estén declarados
    en la sección %token del archivo .yalp.

    Retorna lista de advertencias (vacía si todo está bien).
    """
    warnings = []
    for tok in stream._tokens:
        if tok.type == '$':
            continue
        if tok.type not in grammar_terminals:
            warnings.append(
                f"Token '{tok.type}' en línea {tok.line} no declarado "
                f"en la gramática (falta %token {tok.type})"
            )
    return warnings


