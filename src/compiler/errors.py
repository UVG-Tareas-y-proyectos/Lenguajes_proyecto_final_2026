"""Errores del compilador, con fase, severidad y ubicacion."""

from dataclasses import dataclass


@dataclass
class CompilerError:
    phase: str            # 'lexico' | 'sintactico' | 'semantico' | 'ejecucion'
    message: str
    line: int = 0
    col: int = 0
    severity: str = "error"   # 'error' | 'warning'

    def __str__(self):
        tag = "aviso" if self.severity == "warning" else "error"
        where = f" linea {self.line}, col {self.col}:" if self.line else ""
        return f"[{self.phase}] {tag}{where} {self.message}"
