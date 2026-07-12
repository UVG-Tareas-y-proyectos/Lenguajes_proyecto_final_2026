"""
pipeline.py - Orquestador del compilador Nova: ejecuta todas las fases
en orden y recolecta los artefactos de cada una (para la CLI y el IDE).

    codigo fuente
      -> lexico (YALex/DFA)         tokens
      -> sintactico (YAPar/LALR)    AST
      -> semantico                  tabla de simbolos + tipos      [Fase 1]
      -> TAC                        codigo intermedio              [Fase 2]
      -> optimizador                TAC optimizado                 [Fase 2]
      -> codegen                    bytecode                       [Fase 3]
      -> VM                         salida del programa            [Fase 3]
"""

from dataclasses import dataclass, field
from typing import List, Optional

try:
    from .frontend import NovaFrontend
    from .semantic import SemanticAnalyzer
    from .tac import TACGenerator, render
    from .optimizer import Optimizer
    from .codegen import CodeGenerator, render_bytecode
    from .vm import VM
    from .ast_nodes import dump_ast
    from .errors import CompilerError
except ImportError:
    from frontend import NovaFrontend
    from semantic import SemanticAnalyzer
    from tac import TACGenerator, render
    from optimizer import Optimizer
    from codegen import CodeGenerator, render_bytecode
    from vm import VM
    from ast_nodes import dump_ast
    from errors import CompilerError


@dataclass
class CompilationResult:
    tokens: list = field(default_factory=list)
    ast: object = None
    ast_text: str = ""
    errors: List[CompilerError] = field(default_factory=list)
    warnings: List[CompilerError] = field(default_factory=list)
    symbol_rows: list = field(default_factory=list)
    tac_text: str = ""
    opt_text: str = ""
    opt_stats: dict = field(default_factory=dict)
    bytecode_text: str = ""
    output: List[str] = field(default_factory=list)
    runtime_error: Optional[CompilerError] = None
    phase_reached: str = "lexico"

    @property
    def ok(self):
        return not self.errors

    def all_issues(self):
        issues = self.errors + self.warnings
        if self.runtime_error:
            issues = issues + [self.runtime_error]
        return issues


_frontend = None


def get_frontend():
    global _frontend
    if _frontend is None:
        _frontend = NovaFrontend()
    return _frontend


def compile_source(source, optimize=True, run=True, step_limit=5_000_000):
    result = CompilationResult()
    fe = get_frontend()

    # Fases lexica y sintactica (herramientas del curso anterior)
    ast, tokens, errors = fe.parse(source)
    result.tokens = tokens
    if errors:
        result.errors = errors
        return result
    result.ast = ast
    result.ast_text = "\n".join(dump_ast(ast))
    result.phase_reached = "sintactico"

    # Fase 1: analisis semantico
    analyzer = SemanticAnalyzer()
    issues = analyzer.analyze(ast)
    result.symbol_rows = analyzer.symbol_table_rows()
    result.errors = [e for e in issues if e.severity == "error"]
    result.warnings = [e for e in issues if e.severity == "warning"]
    if result.errors:
        return result
    result.phase_reached = "semantico"

    # Fase 2: codigo intermedio + optimizacion
    tac_code, globals_set = TACGenerator().generate(ast)
    result.tac_text = render(tac_code)
    final_tac = tac_code
    if optimize:
        final_tac, stats = Optimizer(globals_set).optimize(tac_code)
        result.opt_text = render(final_tac)
        result.opt_stats = stats
    result.phase_reached = "intermedio"

    # Fase 3: generacion de codigo y ejecucion
    program = CodeGenerator().generate(final_tac, globals_set)
    result.bytecode_text = render_bytecode(program)
    result.phase_reached = "codigo"

    if run:
        output, error = VM(step_limit).run(program)
        result.output = output
        result.runtime_error = error
        result.phase_reached = "ejecucion"
    return result
