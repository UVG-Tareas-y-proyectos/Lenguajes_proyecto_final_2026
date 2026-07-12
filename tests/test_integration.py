"""
Pruebas de integracion para el pipeline YALex + YAPar.

Se ejecutan sin dependencias externas:
    python tests/test_integration.py
"""

from pathlib import Path
import subprocess
import sys
import tempfile


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC = PROJECT_ROOT / "src"

for path in (PROJECT_ROOT, SRC):
    value = str(path)
    if value not in sys.path:
        sys.path.insert(0, value)

from scripts.main import build_tables
from yapar.yapar_parser import YAParParser


def run_command(args):
    completed = subprocess.run(
        [sys.executable, *args],
        cwd=PROJECT_ROOT,
        text=True,
        capture_output=True,
        timeout=30,
        check=False,
    )
    if completed.returncode != 0:
        print(completed.stdout)
        print(completed.stderr, file=sys.stderr)
    assert completed.returncode == 0
    return completed.stdout


def test_basic_pipeline():
    out = run_command([
        "scripts/main.py",
        "--yal", "examples/basic/example.yal",
        "--yalp", "examples/basic/example_ll1.yalp",
        "--input", "examples/basic/input.txt",
    ])
    assert "SLR(1) : 8/11" in out
    assert "LALR(1): 8/11" in out
    assert "LL(1)  : 8/11" in out


def test_full_pipeline():
    out = run_command([
        "scripts/main.py",
        "--yal", "examples/full/full_language.yal",
        "--yalp", "examples/full/full_language.yalp",
        "--input", "examples/full/full_input.txt",
        "--no-ll1",
    ])
    assert "SLR(1) : 4/4" in out
    assert "LALR(1): 4/4" in out


def test_python_like_pipeline():
    out = run_command([
        "scripts/main.py",
        "--yal", "examples/python_like/python_classes.yal",
        "--yalp", "examples/python_like/python_classes.yalp",
        "--input", "examples/python_like/python_classes_input.txt",
        "--no-ll1",
    ])
    assert "SLR(1) : 25/25" in out
    assert "LALR(1): 25/25" in out


def test_yalex_module_execution():
    with tempfile.TemporaryDirectory() as tmp:
        out_path = Path(tmp) / "lexer.py"
        run_command([
            "-m", "src.yalex.yalex_gen",
            "examples/basic/example.yal",
            "-o", str(out_path),
        ])
        assert out_path.exists()


def test_ll1_nullable_start_symbol():
    grammar = YAParParser().parse_string(
        """
        %token A
        %%
        program:
            | A
        ;
        """
    )
    _first, _follow, _automaton, _slr, _lalr, ll1 = build_tables(grammar)

    assert grammar.start_symbol == "program"
    assert grammar.augmented_start == "program'"
    assert ll1 is not None
    assert ll1.parse(["$"])[1]
    assert ll1.parse(["A", "$"])[1]


def main():
    tests = [
        test_basic_pipeline,
        test_full_pipeline,
        test_python_like_pipeline,
        test_yalex_module_execution,
        test_ll1_nullable_start_symbol,
    ]
    for test in tests:
        test()
        print(f"OK {test.__name__}")


if __name__ == "__main__":
    main()
