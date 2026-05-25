try:
    from shared.tok import Token, EOF_TOKEN
except ImportError:
    from src.shared.tok import Token, EOF_TOKEN


class TokenStream:
    def __init__(self, tokens: list, ignored_types: set = None):
        self.ignored = ignored_types or set()
        self._tokens = [t for t in tokens if t.type not in self.ignored]
        self._pos = 0

    def peek(self) -> Token:
        if self._pos < len(self._tokens):
            return self._tokens[self._pos]
        return EOF_TOKEN

    def consume(self) -> Token:
        tok = self.peek()
        if self._pos < len(self._tokens):
            self._pos += 1
        return tok

    def as_type_list(self) -> list:
        return [t.type for t in self._tokens]

    def remaining(self) -> list:
        return self._tokens[self._pos:]

    def __len__(self):
        return len(self._tokens)

    def __repr__(self):
        return f"TokenStream({[t.type for t in self._tokens]})"


def tokens_from_lexer(lexer_module, source_text: str,
                      ignored_types: set = None) -> TokenStream:
    raw_tokens = lexer_module.tokenize(source_text)
    return TokenStream(raw_tokens, ignored_types)


def tokens_from_file(lexer_module, filepath: str,
                     ignored_types: set = None) -> TokenStream:
    with open(filepath, 'r', encoding='utf-8') as f:
        text = f.read()
    return tokens_from_lexer(lexer_module, text, ignored_types)



def validate_tokens(stream: TokenStream, grammar_terminals: set) -> list:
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


