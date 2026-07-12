"""
nova_ide.py - IDE del compilador Nova.

Entorno integrado para escribir, compilar y ejecutar programas Nova
viendo el resultado de CADA fase del compilador:

  Tokens | AST | Simbolos | TAC | TAC optimizado | Bytecode | Salida | Errores

Caracteristicas:
  * editor con numeros de linea, resaltado de sintaxis y linea actual
  * errores y avisos clicables: saltan a la linea exacta y la marcan
  * indicador de fases (lexico -> ... -> ejecucion) con tiempo
  * ejemplos integrados, optimizador activable, F5 compila y ejecuta
"""

import re
import sys
import time
import tkinter as tk
import tkinter.font as tkfont
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from compiler.pipeline import compile_source  # noqa: E402

EXAMPLES_DIR = PROJECT_ROOT / "examples" / "nova" / "programs"

COLORS = {
    "bg": "#090d12",
    "panel": "#10161f",
    "panel_alt": "#0c1118",
    "surface": "#151d28",
    "line": "#202b3a",
    "text": "#eef3fb",
    "muted": "#8995a8",
    "accent": "#7c5cff",
    "accent_active": "#8f75ff",
    "accent_2": "#19c2ff",
    "ok": "#3ddc97",
    "danger": "#ff6b7a",
    "warning": "#ffc857",
    "editor": "#070b10",
    "gutter": "#0a0f16",
    "selection": "#29395c",
    "current_line": "#0e1620",
    # sintaxis
    "kw": "#c792ea",
    "type": "#19c2ff",
    "lit": "#ff9e64",
    "str": "#9ece6a",
    "comment": "#565f89",
    "builtin": "#7aa2f7",
}

SYNTAX = [
    ("type", r"\b(int|bool|string|void)\b"),
    ("kw", r"\b(if|else|while|return)\b"),
    ("builtin", r"\bprint\b"),
    ("lit", r"\b(true|false|\d+)\b"),
    ("str", r'"[^"\n]*"'),
    ("comment", r"//[^\n]*"),
]

PHASES = [
    ("lexico", "Léxico"), ("sintactico", "Sintáctico"),
    ("semantico", "Semántico"), ("intermedio", "TAC"),
    ("codigo", "Código"), ("ejecucion", "Ejecución"),
]
PHASE_ORDER = [p[0] for p in PHASES]

DEFAULT_PROGRAM = '''\
// Bienvenido al IDE de Nova
// F5 compila y ejecuta; revisa cada fase en las pestañas.

int factorial(int n) {
    if (n <= 1) {
        return 1;
    }
    return n * factorial(n - 1);
}

void main() {
    print("factorial(10):");
    print(factorial(10));
}
'''


def pick_mono_font(root, size=11):
    available = set(tkfont.families(root))
    for family in ("JetBrains Mono", "Fira Code", "Cascadia Code",
                   "Consolas", "DejaVu Sans Mono", "Menlo"):
        if family in available:
            return (family, size)
    return ("TkFixedFont", size)


class NovaIDE(tk.Tk):
    def __init__(self):
        super().__init__()
        self.geometry("1360x820")
        self.minsize(1080, 660)
        self.file_path = None
        self.modified = False
        self.result = None
        self.c = COLORS

        self.mono = pick_mono_font(self, 11)
        self.mono_small = (self.mono[0], 10)
        self.ui_font = ("Segoe UI", 10)

        self._style()
        self._build()
        self._bind_keys()
        self._load_source(DEFAULT_PROGRAM, path=None)
        self._set_title()
        self.after(120, self.compile_run)

    # ------------------------------------------------------------- estilo

    def _style(self):
        c = self.c
        self.configure(bg=c["bg"])
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure(".", background=c["bg"], foreground=c["text"],
                        bordercolor=c["line"], font=self.ui_font)
        style.configure("TFrame", background=c["bg"])
        style.configure("Panel.TFrame", background=c["panel"])
        style.configure("TNotebook", background=c["panel"], borderwidth=0,
                        tabmargins=(8, 6, 8, 0))
        style.configure("TNotebook.Tab", background=c["panel_alt"],
                        foreground=c["muted"], padding=(14, 7), borderwidth=0)
        style.map("TNotebook.Tab",
                  background=[("selected", c["surface"])],
                  foreground=[("selected", c["text"])])
        style.configure("Treeview", background=c["editor"],
                        fieldbackground=c["editor"], foreground=c["text"],
                        rowheight=26, borderwidth=0, font=self.mono_small)
        style.configure("Treeview.Heading", background=c["surface"],
                        foreground=c["muted"], borderwidth=0,
                        font=("Segoe UI Semibold", 9))
        style.map("Treeview", background=[("selected", c["selection"])])
        style.configure("Vertical.TScrollbar", background=c["line"],
                        troughcolor=c["editor"], borderwidth=0,
                        arrowcolor=c["muted"])
        style.configure("Horizontal.TScrollbar", background=c["line"],
                        troughcolor=c["editor"], borderwidth=0,
                        arrowcolor=c["muted"])
        style.configure("TCheckbutton", background=c["bg"],
                        foreground=c["muted"])
        style.map("TCheckbutton", background=[("active", c["bg"])],
                  foreground=[("active", c["text"])])
        style.configure("TCombobox", fieldbackground=c["surface"],
                        background=c["surface"], foreground=c["text"],
                        arrowcolor=c["muted"], borderwidth=0)
        self.option_add("*TCombobox*Listbox.background", c["surface"])
        self.option_add("*TCombobox*Listbox.foreground", c["text"])
        self.option_add("*TCombobox*Listbox.selectBackground", c["selection"])

    def _button(self, parent, text, command, primary=False):
        c = self.c
        btn = tk.Label(parent, text=text, cursor="hand2", padx=14, pady=7,
                       font=("Segoe UI Semibold", 9) if primary else ("Segoe UI", 9),
                       bg=c["accent"] if primary else c["surface"],
                       fg="#ffffff" if primary else c["muted"])
        hover = c["accent_active"] if primary else c["line"]
        normal = c["accent"] if primary else c["surface"]
        btn.bind("<Enter>", lambda e: btn.configure(bg=hover))
        btn.bind("<Leave>", lambda e: btn.configure(bg=normal))
        btn.bind("<Button-1>", lambda e: command())
        return btn

    # ------------------------------------------------------------- layout

    def _build(self):
        c = self.c
        root = tk.Frame(self, bg=c["bg"], padx=14, pady=10)
        root.pack(fill="both", expand=True)

        # --- barra superior ---
        top = tk.Frame(root, bg=c["bg"])
        top.pack(fill="x", pady=(0, 10))
        tk.Label(top, text="Nova IDE", bg=c["bg"], fg=c["text"],
                 font=("Segoe UI Semibold", 15)).pack(side="left")
        tk.Label(top, text="  compilador: léxico · sintáctico · semántico · "
                           "TAC · optimización · código · VM",
                 bg=c["bg"], fg=c["muted"],
                 font=("Segoe UI", 9)).pack(side="left", padx=(4, 0), pady=(4, 0))

        self._button(top, "▶  Compilar y ejecutar (F5)", self.compile_run,
                     primary=True).pack(side="right")
        self.optimize_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(top, text="Optimizar", variable=self.optimize_var,
                        command=self.compile_run).pack(side="right", padx=10)

        self.example_var = tk.StringVar()
        examples = sorted(p.stem for p in EXAMPLES_DIR.glob("*.nova"))
        combo = ttk.Combobox(top, textvariable=self.example_var,
                             values=examples, state="readonly", width=14)
        combo.set("ejemplos…")
        combo.bind("<<ComboboxSelected>>", self._load_example)
        combo.pack(side="right", padx=(0, 10))

        self._button(top, "Guardar", self.save_file).pack(side="right", padx=4)
        self._button(top, "Abrir", self.open_file).pack(side="right", padx=4)
        self._button(top, "Nuevo", self.new_file).pack(side="right", padx=4)

        # --- panel principal ---
        main = tk.PanedWindow(root, orient="horizontal", bg=c["bg"],
                              sashwidth=6, bd=0, relief="flat")
        main.pack(fill="both", expand=True)

        editor_frame = tk.Frame(main, bg=c["panel"])
        main.add(editor_frame, minsize=420, stretch="always")
        self._build_editor(editor_frame)

        right = tk.Frame(main, bg=c["panel"])
        main.add(right, minsize=420, stretch="always")
        self._build_outputs(right)

        # --- barra de estado ---
        status = tk.Frame(root, bg=c["panel_alt"], padx=12, pady=6)
        status.pack(fill="x", pady=(10, 0))
        self.phase_label = tk.Label(status, text="Listo", bg=c["panel_alt"],
                                    fg=c["muted"], font=self.mono_small)
        self.phase_label.pack(side="left")
        self.pos_label = tk.Label(status, text="Ln 1, Col 1",
                                  bg=c["panel_alt"], fg=c["muted"],
                                  font=("Segoe UI", 9))
        self.pos_label.pack(side="right")
        self.file_label = tk.Label(status, text="sin archivo",
                                   bg=c["panel_alt"], fg=c["muted"],
                                   font=("Segoe UI", 9))
        self.file_label.pack(side="right", padx=(0, 18))

    def _build_editor(self, parent):
        c = self.c
        frame = tk.Frame(parent, bg=c["panel"], padx=8, pady=8)
        frame.pack(fill="both", expand=True)

        self.gutter = tk.Canvas(frame, width=52, bg=c["gutter"],
                                highlightthickness=0, bd=0)
        self.gutter.pack(side="left", fill="y")

        yscroll = ttk.Scrollbar(frame, orient="vertical")
        yscroll.pack(side="right", fill="y")

        self.editor = tk.Text(
            frame, wrap="none", undo=True, font=self.mono,
            bg=c["editor"], fg=c["text"], insertbackground=c["accent_2"],
            selectbackground=c["selection"], selectforeground=c["text"],
            inactiveselectbackground=c["selection"], relief="flat",
            padx=12, pady=10, borderwidth=0, highlightthickness=0,
            tabs=self.mono[1] * 4,
        )
        self.editor.pack(side="left", fill="both", expand=True)

        def on_scroll(first, last):
            yscroll.set(first, last)
            self._draw_gutter()

        self.editor.configure(yscrollcommand=on_scroll)
        yscroll.configure(command=lambda *a: (self.editor.yview(*a),
                                              self._draw_gutter()))

        for tag in ("type", "kw", "builtin", "lit", "str", "comment"):
            self.editor.tag_configure(tag, foreground=c[tag])
        self.editor.tag_configure("current_line", background=c["current_line"])
        self.editor.tag_configure("error_line", background="#33151c")
        self.editor.tag_configure("warning_line", background="#2e2712")
        self.editor.tag_lower("current_line")
        self.editor.tag_lower("error_line")
        self.editor.tag_lower("warning_line")

        self.editor.bind("<KeyRelease>", self._on_edit)
        self.editor.bind("<ButtonRelease-1>", lambda e: self._on_move())
        self.editor.bind("<Configure>", lambda e: self._draw_gutter())
        self.editor.bind("<MouseWheel>", lambda e: self.after_idle(self._draw_gutter))
        self.editor.bind("<Button-4>", lambda e: self.after_idle(self._draw_gutter))
        self.editor.bind("<Button-5>", lambda e: self.after_idle(self._draw_gutter))

    def _build_outputs(self, parent):
        self.notebook = ttk.Notebook(parent)
        self.notebook.pack(fill="both", expand=True, padx=8, pady=8)
        self.texts = {}
        self.trees = {}

        self._tab_text("salida", "Salida")
        self._tab_errors()
        self._tab_tree("tokens", "Tokens",
                       ("#", "Línea", "Col", "Tipo", "Lexema"),
                       (40, 60, 50, 110, 200))
        self._tab_ast()
        self._tab_tree("simbolos", "Símbolos",
                       ("Ámbito", "Nivel", "Nombre", "Clase", "Tipo", "Línea"),
                       (150, 50, 110, 90, 170, 60))
        self._tab_text("tac", "TAC")
        self._tab_text("opt", "TAC optimizado")
        self._tab_text("bytecode", "Bytecode")

    def _tab_text(self, key, title):
        frame = tk.Frame(self.notebook, bg=self.c["panel"])
        self.notebook.add(frame, text=title)
        yscroll = ttk.Scrollbar(frame, orient="vertical")
        xscroll = ttk.Scrollbar(frame, orient="horizontal")
        text = tk.Text(frame, wrap="none", font=self.mono_small,
                       bg=self.c["editor"], fg=self.c["text"], relief="flat",
                       padx=12, pady=10, borderwidth=0, highlightthickness=0,
                       state="disabled", yscrollcommand=yscroll.set,
                       xscrollcommand=xscroll.set,
                       selectbackground=self.c["selection"])
        yscroll.configure(command=text.yview)
        xscroll.configure(command=text.xview)
        text.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll.grid(row=1, column=0, sticky="ew")
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)
        text.tag_configure("ok", foreground=self.c["ok"])
        text.tag_configure("err", foreground=self.c["danger"])
        text.tag_configure("dim", foreground=self.c["muted"])
        self.texts[key] = text

    def _tab_tree(self, key, title, columns, widths):
        frame = tk.Frame(self.notebook, bg=self.c["panel"])
        self.notebook.add(frame, text=title)
        yscroll = ttk.Scrollbar(frame, orient="vertical")
        tree = ttk.Treeview(frame, columns=columns, show="headings",
                            yscrollcommand=yscroll.set)
        for col, width in zip(columns, widths):
            tree.heading(col, text=col)
            tree.column(col, width=width, anchor="w", stretch=(width >= 150))
        yscroll.configure(command=tree.yview)
        tree.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)
        self.trees[key] = tree

    def _tab_ast(self):
        frame = tk.Frame(self.notebook, bg=self.c["panel"])
        self.notebook.add(frame, text="AST")
        yscroll = ttk.Scrollbar(frame, orient="vertical")
        tree = ttk.Treeview(frame, show="tree", yscrollcommand=yscroll.set)
        yscroll.configure(command=tree.yview)
        tree.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)
        self.trees["ast"] = tree

    def _tab_errors(self):
        frame = tk.Frame(self.notebook, bg=self.c["panel"])
        self.notebook.add(frame, text="Errores")
        yscroll = ttk.Scrollbar(frame, orient="vertical")
        columns = ("Fase", "Tipo", "Línea", "Col", "Mensaje")
        tree = ttk.Treeview(frame, columns=columns, show="headings",
                            yscrollcommand=yscroll.set)
        for col, width in zip(columns, (90, 70, 60, 50, 480)):
            tree.heading(col, text=col)
            tree.column(col, width=width, anchor="w", stretch=(width > 400))
        tree.tag_configure("error", foreground=self.c["danger"])
        tree.tag_configure("warning", foreground=self.c["warning"])
        tree.bind("<<TreeviewSelect>>", self._goto_error)
        yscroll.configure(command=tree.yview)
        tree.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)
        self.trees["errores"] = tree

    # ------------------------------------------------------------- editor

    def _bind_keys(self):
        self.bind("<F5>", lambda e: self.compile_run())
        self.bind("<Control-s>", lambda e: self.save_file())
        self.bind("<Control-o>", lambda e: self.open_file())
        self.bind("<Control-n>", lambda e: self.new_file())

    def _on_edit(self, _event=None):
        if not self.modified:
            self.modified = True
            self._set_title()
        self._highlight()
        self._on_move()

    def _on_move(self):
        line, col = self.editor.index("insert").split(".")
        self.pos_label.configure(text=f"Ln {line}, Col {int(col) + 1}")
        self.editor.tag_remove("current_line", "1.0", "end")
        self.editor.tag_add("current_line", f"{line}.0", f"{int(line) + 1}.0")
        self._draw_gutter()

    def _highlight(self):
        text = self.editor.get("1.0", "end-1c")
        for tag, _ in SYNTAX:
            self.editor.tag_remove(tag, "1.0", "end")
        for tag, pattern in SYNTAX:
            for m in re.finditer(pattern, text):
                start = f"1.0+{m.start()}c"
                end = f"1.0+{m.end()}c"
                self.editor.tag_add(tag, start, end)

    def _draw_gutter(self):
        self.gutter.delete("all")
        index = self.editor.index("@0,0")
        current = int(self.editor.index("insert").split(".")[0])
        while True:
            info = self.editor.dlineinfo(index)
            if info is None:
                break
            number = int(index.split(".")[0])
            color = self.c["text"] if number == current else self.c["muted"]
            self.gutter.create_text(46, info[1] + 12, text=str(number),
                                    anchor="e", fill=color,
                                    font=self.mono_small)
            index = self.editor.index(f"{index}+1line")

    def _mark_issue_lines(self, issues):
        self.editor.tag_remove("error_line", "1.0", "end")
        self.editor.tag_remove("warning_line", "1.0", "end")
        for issue in issues:
            if not issue.line:
                continue
            tag = "warning_line" if issue.severity == "warning" else "error_line"
            self.editor.tag_add(tag, f"{issue.line}.0", f"{issue.line + 1}.0")

    def _goto_error(self, _event=None):
        tree = self.trees["errores"]
        selection = tree.selection()
        if not selection:
            return
        values = tree.item(selection[0], "values")
        if values and values[2]:
            line = int(values[2])
            col = max(int(values[3] or 1) - 1, 0)
            self.editor.mark_set("insert", f"{line}.{col}")
            self.editor.see(f"{line}.0")
            self.editor.focus_set()
            self._on_move()

    # ------------------------------------------------------------- archivos

    def _set_title(self):
        name = self.file_path.name if self.file_path else "sin título"
        star = " ●" if self.modified else ""
        self.title(f"Nova IDE — {name}{star}")
        if hasattr(self, "file_label"):
            self.file_label.configure(text=name)

    def _load_source(self, source, path):
        self.editor.delete("1.0", "end")
        self.editor.insert("1.0", source)
        self.file_path = path
        self.modified = False
        self._set_title()
        self._highlight()
        self._on_move()

    def _load_example(self, _event=None):
        name = self.example_var.get()
        path = EXAMPLES_DIR / f"{name}.nova"
        if path.exists():
            self._load_source(path.read_text(encoding="utf-8"), path)
            self.compile_run()

    def new_file(self):
        self._load_source("void main() {\n    \n}\n", None)

    def open_file(self):
        path = filedialog.askopenfilename(
            filetypes=[("Nova", "*.nova"), ("Todos", "*.*")],
            initialdir=EXAMPLES_DIR)
        if path:
            self._load_source(Path(path).read_text(encoding="utf-8"),
                              Path(path))
            self.compile_run()

    def save_file(self):
        if self.file_path is None:
            path = filedialog.asksaveasfilename(
                defaultextension=".nova",
                filetypes=[("Nova", "*.nova"), ("Todos", "*.*")])
            if not path:
                return
            self.file_path = Path(path)
        self.file_path.write_text(self.editor.get("1.0", "end-1c"),
                                  encoding="utf-8")
        self.modified = False
        self._set_title()

    # ------------------------------------------------------------- compilar

    def compile_run(self):
        source = self.editor.get("1.0", "end-1c")
        started = time.perf_counter()
        try:
            result = compile_source(source, optimize=self.optimize_var.get(),
                                    run=True, step_limit=2_000_000)
        except Exception as exc:
            messagebox.showerror("Error interno del compilador", str(exc))
            raise
        elapsed = time.perf_counter() - started
        self.result = result

        self._show_phases(result, elapsed)
        self._show_output(result)
        self._show_errors(result)
        self._show_tokens(result)
        self._show_ast(result)
        self._show_symbols(result)
        self._set_text("tac", result.tac_text or "(no disponible)")
        self._show_opt(result)
        self._set_text("bytecode", result.bytecode_text or "(no disponible)")
        self._mark_issue_lines(result.all_issues())

        if result.errors:
            self.notebook.select(1)      # Errores
        else:
            self.notebook.select(0)      # Salida

    def _show_phases(self, result, elapsed):
        reached = PHASE_ORDER.index(result.phase_reached)
        parts = []
        failed = bool(result.errors)
        for i, (key, label) in enumerate(PHASES):
            if i < reached or (i == reached and not failed):
                mark = "✓"
            elif i == reached or (i == reached + 1 and failed):
                mark = "✗" if failed else "·"
            else:
                mark = "·"
            parts.append(f"{label} {mark}")
        if result.runtime_error:
            parts[-1] = "Ejecución ✗"
        self.phase_label.configure(
            text="   ".join(parts) + f"    ({elapsed * 1000:.0f} ms)",
            fg=self.c["danger"] if (failed or result.runtime_error)
            else self.c["ok"])

    def _set_text(self, key, value, tags=None):
        widget = self.texts[key]
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", value, tags or ())
        widget.configure(state="disabled")

    def _show_output(self, result):
        widget = self.texts["salida"]
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        if result.errors:
            widget.insert("end", "La compilación falló; revisa la pestaña "
                                 "Errores.\n", "err")
        else:
            if result.output:
                widget.insert("end", "\n".join(result.output) + "\n")
            else:
                widget.insert("end", "(el programa no imprimió nada)\n", "dim")
            if result.runtime_error:
                widget.insert("end", f"\n{result.runtime_error}\n", "err")
            else:
                widget.insert("end", "\n— programa terminado —\n", "dim")
        widget.configure(state="disabled")

    def _show_errors(self, result):
        tree = self.trees["errores"]
        tree.delete(*tree.get_children())
        issues = result.all_issues()
        for issue in issues:
            kind = "aviso" if issue.severity == "warning" else "error"
            tree.insert("", "end", values=(issue.phase, kind,
                                           issue.line or "", issue.col or "",
                                           issue.message),
                        tags=(issue.severity,))
        count_e = sum(1 for i in issues if i.severity == "error")
        count_w = len(issues) - count_e
        self.notebook.tab(1, text=f"Errores ({count_e}+{count_w})"
                          if issues else "Errores")

    def _show_tokens(self, result):
        tree = self.trees["tokens"]
        tree.delete(*tree.get_children())
        for i, t in enumerate(result.tokens, 1):
            tree.insert("", "end",
                        values=(i, t.line, t.col, t.type, t.value))

    def _show_ast(self, result):
        tree = self.trees["ast"]
        tree.delete(*tree.get_children())
        if not result.ast_text:
            return
        stack = {}
        for line in result.ast_text.splitlines():
            depth = (len(line) - len(line.lstrip())) // 2
            parent = stack.get(depth - 1, "")
            item = tree.insert(parent, "end", text=line.strip(), open=True)
            stack[depth] = item

    def _show_symbols(self, result):
        tree = self.trees["simbolos"]
        tree.delete(*tree.get_children())
        for row in result.symbol_rows:
            tree.insert("", "end", values=row)

    def _show_opt(self, result):
        if not result.opt_text:
            self._set_text("opt", "(optimizador desactivado)")
            return
        widget = self.texts["opt"]
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        if result.opt_stats:
            total = sum(result.opt_stats.values())
            widget.insert("end", f"; {total} optimizaciones aplicadas:\n", "ok")
            for k, v in sorted(result.opt_stats.items()):
                widget.insert("end", f";   {k}: {v}\n", "dim")
            widget.insert("end", "\n")
        else:
            widget.insert("end", "; no hubo nada que optimizar\n\n", "dim")
        widget.insert("end", result.opt_text)
        widget.configure(state="disabled")


if __name__ == "__main__":
    NovaIDE().mainloop()
