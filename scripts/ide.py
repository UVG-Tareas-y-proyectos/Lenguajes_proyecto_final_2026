import contextlib
import importlib.util
import io
import sys
import tempfile
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC = PROJECT_ROOT / "src"

for path in (SRC, SRC / "yapar", SRC / "yalex", SRC / "shared", SRC / "bridge", Path(__file__).resolve().parent):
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
from yapar_cli import build_parser


class ParserIDE(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("YALex + YAPar IDE")
        self.geometry("1180x760")
        self.minsize(980, 620)

        self.paths = {"yal": None, "yalp": None, "input": None}
        self.editors = {}
        self.outputs = {}

        self._build_ui()
        self._load_examples()

    def _build_ui(self):
        toolbar = ttk.Frame(self, padding=(8, 6))
        toolbar.pack(fill="x")

        ttk.Button(toolbar, text="Cargar YALex", command=lambda: self._load_file("yal")).pack(side="left")
        ttk.Button(toolbar, text="Guardar YALex", command=lambda: self._save_file("yal")).pack(side="left", padx=(4, 12))
        ttk.Button(toolbar, text="Cargar YAPar", command=lambda: self._load_file("yalp")).pack(side="left")
        ttk.Button(toolbar, text="Guardar YAPar", command=lambda: self._save_file("yalp")).pack(side="left", padx=(4, 12))
        ttk.Button(toolbar, text="Cargar Entrada", command=lambda: self._load_file("input")).pack(side="left")
        ttk.Button(toolbar, text="Guardar Entrada", command=lambda: self._save_file("input")).pack(side="left", padx=(4, 12))
        ttk.Button(toolbar, text="Arbol Regex", command=self._export_regex_tree).pack(side="left")
        ttk.Button(toolbar, text="Generar Parser", command=self._export_parser).pack(side="left", padx=(4, 12))
        ttk.Button(toolbar, text="Ejecutar", command=self._run).pack(side="right")

        paned = ttk.PanedWindow(self, orient="horizontal")
        paned.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        left = ttk.Frame(paned)
        right = ttk.Frame(paned)
        paned.add(left, weight=1)
        paned.add(right, weight=1)

        editor_tabs = ttk.Notebook(left)
        editor_tabs.pack(fill="both", expand=True)
        for key, title in (("yal", "YALex"), ("yalp", "YAPar"), ("input", "Entrada")):
            frame = ttk.Frame(editor_tabs)
            editor_tabs.add(frame, text=title)
            self.editors[key] = self._text_widget(frame)

        output_tabs = ttk.Notebook(right)
        output_tabs.pack(fill="both", expand=True)
        for key, title in (("results", "Resultados"), ("automaton", "Automata LR(0)"), ("tables", "Tablas")):
            frame = ttk.Frame(output_tabs)
            output_tabs.add(frame, text=title)
            self.outputs[key] = self._text_widget(frame)

    def _text_widget(self, parent):
        frame = ttk.Frame(parent)
        frame.pack(fill="both", expand=True)

        yscroll = ttk.Scrollbar(frame, orient="vertical")
        xscroll = ttk.Scrollbar(frame, orient="horizontal")
        text = tk.Text(
            frame,
            wrap="none",
            undo=True,
            font=("Consolas", 10),
            yscrollcommand=yscroll.set,
            xscrollcommand=xscroll.set,
        )
        yscroll.config(command=text.yview)
        xscroll.config(command=text.xview)

        text.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll.grid(row=1, column=0, sticky="ew")
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)
        return text

    def _load_examples(self):
        examples = {
            "yal": PROJECT_ROOT / "examples" / "basic" / "example.yal",
            "yalp": PROJECT_ROOT / "examples" / "basic" / "example_ll1.yalp",
            "input": PROJECT_ROOT / "examples" / "basic" / "input.txt",
        }
        for key, path in examples.items():
            if path.exists():
                self.paths[key] = path
                self._set_text(self.editors[key], path.read_text(encoding="utf-8"))

    def _load_file(self, key):
        filetypes = {
            "yal": [("YALex", "*.yal *.yalex"), ("Todos", "*.*")],
            "yalp": [("YAPar", "*.yalp *.yapar"), ("Todos", "*.*")],
            "input": [("Texto", "*.txt"), ("Todos", "*.*")],
        }[key]
        path = filedialog.askopenfilename(filetypes=filetypes)
        if not path:
            return
        self.paths[key] = Path(path)
        self._set_text(self.editors[key], Path(path).read_text(encoding="utf-8"))

    def _save_file(self, key):
        path = self.paths[key]
        if path is None:
            path = filedialog.asksaveasfilename()
            if not path:
                return
            self.paths[key] = Path(path)
        Path(path).write_text(self._get_text(self.editors[key]), encoding="utf-8")

    def _run(self):
        try:
            yal_text = self._get_text(self.editors["yal"])
            yalp_text = self._get_text(self.editors["yalp"])
            input_text = self._get_text(self.editors["input"])
            if not yal_text.strip() or not yalp_text.strip():
                raise ValueError("Debe cargar o escribir una especificacion YALex y una gramatica YAPar.")

            with tempfile.TemporaryDirectory() as tmp:
                tmpdir = Path(tmp)
                yal_path = tmpdir / "lexer.yal"
                yalp_path = tmpdir / "parser.yalp"
                lexer_path = tmpdir / "generated_lexer.py"
                yal_path.write_text(yal_text, encoding="utf-8")
                yalp_path.write_text(yalp_text, encoding="utf-8")

                with contextlib.redirect_stdout(io.StringIO()):
                    YALexEngine().compile(str(yal_path), str(lexer_path))
                lexer = self._load_generated_lexer(lexer_path)

                grammar = YAParParser().parse_file(str(yalp_path))
                first = compute_first(grammar)
                follow = compute_follow(grammar, first)
                automaton = LR0Automaton(grammar)

                slr = SLRTable(grammar)
                slr.build_slr(automaton, first, follow)

                lalr = LALRTable(grammar)
                lalr.build_lalr_full(first)

                ll1 = LL1Table(grammar)
                ll1.build(first, follow)

                self._show_analysis(grammar, first, follow, lexer, input_text, slr, lalr, ll1)
                self._set_text(self.outputs["automaton"], self._automaton_text(automaton))
                self._set_text(self.outputs["tables"], self._tables_text(slr, lalr, ll1))
        except Exception as exc:
            self._set_text(self.outputs["results"], f"ERROR: {exc}")
            messagebox.showerror("Error", str(exc))

    def _export_regex_tree(self):
        path = filedialog.asksaveasfilename(
            title="Guardar arbol de expresiones",
            defaultextension=".svg",
            filetypes=[("SVG", "*.svg"), ("Todos", "*.*")],
        )
        if not path:
            return
        try:
            with tempfile.TemporaryDirectory() as tmp:
                tmpdir = Path(tmp)
                yal_path = tmpdir / "lexer.yal"
                yal_path.write_text(self._get_text(self.editors["yal"]), encoding="utf-8")
                lexer_out = tmpdir / "lexer.py"
                dot_path = Path(path).with_suffix(".dot")
                YALexEngine().compile(str(yal_path), str(lexer_out), path, str(dot_path))
            messagebox.showinfo("Arbol Regex", f"Archivos generados:\n{path}\n{dot_path}")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def _export_parser(self):
        path = filedialog.asksaveasfilename(
            title="Guardar parser generado",
            defaultextension=".py",
            filetypes=[("Python", "*.py"), ("Todos", "*.*")],
        )
        if not path:
            return
        try:
            with tempfile.TemporaryDirectory() as tmp:
                tmpdir = Path(tmp)
                yal_path = tmpdir / "lexer.yal"
                yalp_path = tmpdir / "parser.yalp"
                yal_path.write_text(self._get_text(self.editors["yal"]), encoding="utf-8")
                yalp_path.write_text(self._get_text(self.editors["yalp"]), encoding="utf-8")
                out, lexer_out = build_parser(yalp_path, yal_path, Path(path), method="lalr")
            messagebox.showinfo("Parser generado", f"Parser: {out}\nLexer: {lexer_out}")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def _show_analysis(self, grammar, first, follow, lexer, input_text, slr, lalr, ll1):
        lines = [
            f"Simbolo inicial: {grammar.start_symbol}",
            f"Terminales: {', '.join(sorted(grammar.terminals))}",
            f"No terminales: {', '.join(sorted(grammar.non_terminals))}",
            f"Producciones: {len(grammar.productions)}",
            "",
            "FIRST",
        ]
        for nt in sorted(grammar.non_terminals):
            lines.append(f"  FIRST({nt}) = {{ {self._format_set(first.get(nt, set()))} }}")
        lines.append("")
        lines.append("FOLLOW")
        for nt in sorted(grammar.non_terminals):
            lines.append(f"  FOLLOW({nt}) = {{ {self._format_set(follow.get(nt, set()))} }}")
        lines.append("")

        if slr.conflicts:
            lines.append(f"SLR(1): {len(slr.conflicts)} conflicto(s)")
        if lalr.conflicts:
            lines.append(f"LALR(1): {len(lalr.conflicts)} conflicto(s)")
        if ll1.conflicts:
            lines.append(f"LL(1): {len(ll1.conflicts)} conflicto(s); se omite su parsing.")
        lines.append("")
        lines.append("Cadenas")

        ignored = grammar.ignored_tokens
        total = accepted_slr = accepted_lalr = accepted_ll1 = 0
        for number, raw_line in enumerate(input_text.splitlines(), 1):
            line = raw_line.rstrip("\n")
            if not line.strip():
                continue
            total += 1
            lines.append(f"\n{number}. {line}")
            try:
                raw_tokens = lexer.tokenize(line)
                tokens = [t.type for t in raw_tokens if t.type not in ignored and t.type != "$"]
                lines.append(f"   tokens: {tokens}")
            except Exception as exc:
                lines.append(f"   lex error: {exc}")
                continue

            steps_slr, ok_slr = slr.parse(tokens + ["$"])
            steps_lalr, ok_lalr = lalr.parse(tokens + ["$"])
            lines.append(f"   SLR(1):  {'ACEPTADA' if ok_slr else 'RECHAZADA'}")
            if not ok_slr:
                lines.append(f"     error: {self._syntax_error_location(steps_slr, raw_tokens)}")
            lines.append(f"   LALR(1): {'ACEPTADA' if ok_lalr else 'RECHAZADA'}")
            if not ok_lalr:
                lines.append(f"     error: {self._syntax_error_location(steps_lalr, raw_tokens)}")
            accepted_slr += int(ok_slr)
            accepted_lalr += int(ok_lalr)

            if not ll1.conflicts:
                steps_ll1, ok_ll1 = ll1.parse(tokens + ["$"])
                lines.append(f"   LL(1):   {'ACEPTADA' if ok_ll1 else 'RECHAZADA'}")
                if not ok_ll1:
                    lines.append(f"     error: {self._syntax_error_location(steps_ll1, raw_tokens)}")
                accepted_ll1 += int(ok_ll1)

        lines.append("")
        lines.append(f"Resumen: {total} cadena(s)")
        lines.append(f"  SLR(1):  {accepted_slr}/{total}")
        lines.append(f"  LALR(1): {accepted_lalr}/{total}")
        if not ll1.conflicts:
            lines.append(f"  LL(1):   {accepted_ll1}/{total}")

        self._set_text(self.outputs["results"], "\n".join(lines))

    def _automaton_text(self, automaton):
        lines = []
        for index, state in enumerate(automaton.states):
            lines.append(f"Estado I{index}:")
            for item in sorted(state, key=str):
                lines.append(f"  {item}")
            lines.append("")

        lines.append("Transiciones:")
        for (origin, symbol), target in sorted(automaton.transitions.items()):
            lines.append(f"  goto(I{origin}, {symbol}) = I{target}")
        return "\n".join(lines)

    def _tables_text(self, slr, lalr, ll1):
        chunks = []
        for title, table in (("SLR(1)", slr), ("LALR(1)", lalr), ("LL(1)", ll1)):
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                table.print_table()
            chunks.append(f"{title}\n{'=' * len(title)}\n{buffer.getvalue()}")
        return "\n\n".join(chunks)

    def _load_generated_lexer(self, path):
        module_name = f"_yalex_gui_{id(self)}"
        spec = importlib.util.spec_from_file_location(module_name, str(path))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def _get_text(self, widget):
        return widget.get("1.0", "end-1c")

    def _set_text(self, widget, value):
        widget.delete("1.0", "end")
        widget.insert("1.0", value)

    def _format_set(self, values):
        return ", ".join(sorted("epsilon" if v == "ε" else v for v in values))

    def _syntax_error_location(self, steps, tokens):
        for step in reversed(steps):
            if "input" not in step or not step["input"]:
                continue
            consumed = len(tokens) + 1 - len(step["input"])
            if 0 <= consumed < len(tokens):
                tok = tokens[consumed]
                return f"linea {tok.line}, columna {tok.col}, token {tok.type!r}"
            return "fin de entrada"
        return "ubicacion no disponible"


if __name__ == "__main__":
    ParserIDE().mainloop()
