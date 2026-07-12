"""
Interfaz grafica sencilla para el pipeline YALex + YAPar.

La ventana permite editar los tres archivos de entrada, ejecutar el analisis
y revisar resultados, automata LR(0) y tablas de parseo sin salir del IDE.
"""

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

from yapar.yapar_parser import YAParParser
from yapar.first_follow import compute_first, compute_follow
from yapar.lr0_automaton import LR0Automaton
from yapar.slr1_table import SLRTable
from yapar.lalr_table import LALRTable
from yapar.ll1_table import LL1Table
from yalex.yalex_gen import YALexEngine
from yapar_cli import build_parser


def _rounded_rect(canvas, x1, y1, x2, y2, radius, **kwargs):
    radius = min(radius, (x2 - x1) / 2, (y2 - y1) / 2)
    points = [
        x1 + radius, y1,
        x2 - radius, y1,
        x2, y1,
        x2, y1 + radius,
        x2, y2 - radius,
        x2, y2,
        x2 - radius, y2,
        x1 + radius, y2,
        x1, y2,
        x1, y2 - radius,
        x1, y1 + radius,
        x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, splinesteps=18, **kwargs)


class RoundedPanel(tk.Frame):
    def __init__(self, parent, colors, radius=14, border=True):
        super().__init__(parent, bg=colors["bg"], highlightthickness=0, bd=0)
        self.colors = colors
        self.radius = radius
        self.border = border
        self.canvas = tk.Canvas(self, bg=colors["bg"], highlightthickness=0, bd=0)
        self.canvas.place(x=0, y=0, relwidth=1, relheight=1)
        self.content = tk.Frame(self, bg=colors["panel"], highlightthickness=0, bd=0)
        self.content.place(x=2, y=2, relwidth=1, relheight=1, width=-4, height=-4)
        self.bind("<Configure>", self._draw)

    def _draw(self, _event=None):
        self.canvas.delete("panel")
        width = max(self.winfo_width(), 2)
        height = max(self.winfo_height(), 2)
        outline = self.colors["line_soft"] if self.border else self.colors["panel"]
        _rounded_rect(
            self.canvas,
            1,
            1,
            width - 1,
            height - 1,
            self.radius,
            fill=self.colors["panel"],
            outline=outline,
            width=1,
            tags="panel",
        )


class RoundedButton(tk.Canvas):
    def __init__(self, parent, text, command, colors, variant="ghost", font=None, padx=18, height=36):
        self.colors = colors
        self.variant = variant
        self.command = command
        self.text = text
        self.padx = padx
        self.height = height
        self.font = font or ("Segoe UI", 9)
        self.bg_color, self.fg_color, self.hover_color = self._palette(variant)
        width = max(70, len(text) * 8 + padx * 2)
        super().__init__(
            parent,
            width=width,
            height=height,
            bg=parent.cget("bg"),
            highlightthickness=0,
            bd=0,
            cursor="hand2",
        )
        self.rect = None
        self.label = None
        self._draw(self.bg_color)
        self.bind("<Enter>", lambda _event: self._draw(self.hover_color))
        self.bind("<Leave>", lambda _event: self._draw(self.bg_color))
        self.bind("<Button-1>", lambda _event: self.command())

    def _palette(self, variant):
        if variant == "primary":
            return self.colors["accent"], "#ffffff", self.colors["accent_active"]
        if variant == "panel":
            return self.colors["panel"], self.colors["muted"], self.colors["surface_hover"]
        return self.colors["bg"], self.colors["muted"], self.colors["surface_hover"]

    def _draw(self, fill):
        self.delete("all")
        width = int(self.cget("width"))
        height = int(self.cget("height"))
        _rounded_rect(self, 1, 1, width - 1, height - 1, 11, fill=fill, outline=fill)
        self.create_text(width / 2, height / 2, text=self.text, fill=self.fg_color, font=self.font)

    def set_style(self, bg, fg, hover=None, font=None):
        self.bg_color = bg
        self.fg_color = fg
        self.hover_color = hover or bg
        if font:
            self.font = font
        self._draw(self.bg_color)


class ParserIDE(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("YALex / YAPar")
        self.geometry("1280x780")
        self.minsize(1040, 640)

        self.paths = {"yal": None, "yalp": None, "input": None}
        self.editors = {}
        self.outputs = {}
        self.file_labels = {}
        self.editor_pages = {}
        self.output_pages = {}
        self.editor_tab_buttons = {}
        self.output_tab_buttons = {}
        self.active_editor_tab = None
        self.active_output_tab = None
        self.status_var = tk.StringVar(value="Listo")

        self._apply_dark_theme()
        self._build_ui()
        self._load_examples()

    def _apply_dark_theme(self):
        """Aplica un tema oscuro minimalista a nivel de elementos TTK y raiz."""
        self.colors = {
            "bg": "#090d12",
            "panel": "#10161f",
            "panel_alt": "#0c1118",
            "surface": "#151d28",
            "surface_hover": "#1a2431",
            "line": "#202b3a",
            "line_soft": "#17202c",
            "text": "#eef3fb",
            "muted": "#8995a8",
            "accent": "#7c5cff",
            "accent_2": "#19c2ff",
            "accent_active": "#8f75ff",
            "danger": "#ff6b7a",
            "editor": "#070b10",
            "selection": "#29395c",
        }
        self.configure(bg=self.colors["bg"])
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except Exception:
            pass

        c = self.colors
        style.configure(
            ".",
            background=c["bg"],
            foreground=c["text"],
            bordercolor=c["line"],
            lightcolor=c["line"],
            darkcolor=c["line"],
            font=("Segoe UI", 10),
        )
        style.configure("TFrame", background=c["bg"])
        style.configure("App.TFrame", background=c["bg"])
        style.configure("Panel.TFrame", background=c["panel"])
        style.configure("Header.TFrame", background=c["bg"])
        style.configure("Status.TFrame", background=c["panel_alt"])
        style.configure("Title.TLabel", background=c["bg"], foreground=c["text"], font=("Segoe UI Semibold", 15))
        style.configure("Muted.TLabel", background=c["bg"], foreground=c["muted"], font=("Segoe UI", 9))
        style.configure("PanelTitle.TLabel", background=c["panel"], foreground=c["text"], font=("Segoe UI Semibold", 10))
        style.configure("Path.TLabel", background=c["panel"], foreground=c["muted"], font=("Segoe UI", 9))
        style.configure("Status.TLabel", background=c["panel_alt"], foreground=c["muted"], font=("Segoe UI", 9))
        style.configure("TButton", background=c["panel_alt"], foreground=c["text"], borderwidth=0, padding=(12, 7))
        style.map("TButton", background=[("active", c["line_soft"])], foreground=[("disabled", c["muted"])])
        style.configure("Accent.TButton", background=c["accent"], foreground="#ffffff", padding=(16, 8))
        style.map("Accent.TButton", background=[("active", c["accent_active"])])
        style.configure("Ghost.TButton", background=c["bg"], foreground=c["muted"], padding=(10, 7))
        style.map("Ghost.TButton", background=[("active", c["line_soft"])], foreground=[("active", c["text"])])
        style.configure("PanelGhost.TButton", background=c["panel"], foreground=c["muted"], padding=(10, 7))
        style.map("PanelGhost.TButton", background=[("active", c["line_soft"])], foreground=[("active", c["text"])])
        style.configure("Horizontal.TScrollbar", background=c["line_soft"], troughcolor=c["editor"], arrowcolor=c["muted"], borderwidth=0)
        style.configure("Vertical.TScrollbar", background=c["line_soft"], troughcolor=c["editor"], arrowcolor=c["muted"], borderwidth=0)

    def _panel(self, parent):
        return RoundedPanel(parent, self.colors, radius=16)

    def _button(self, parent, text, command, variant="ghost"):
        return RoundedButton(
            parent,
            text,
            command,
            self.colors,
            variant=variant,
            font=("Segoe UI Semibold", 9) if variant == "primary" else ("Segoe UI", 9),
        )

    def _tab_button(self, parent, text, command):
        return RoundedButton(
            parent,
            text,
            command,
            self.colors,
            variant="panel",
            font=("Segoe UI", 9),
            padx=16,
            height=36,
        )

    def _select_editor_tab(self, key):
        if self.active_editor_tab == key:
            return
        for page in self.editor_pages.values():
            page.pack_forget()
        self.editor_pages[key].pack(fill="both", expand=True)
        self.active_editor_tab = key
        self._paint_tabs(self.editor_tab_buttons, key)

    def _select_output_tab(self, key):
        if self.active_output_tab == key:
            return
        for page in self.output_pages.values():
            page.pack_forget()
        self.output_pages[key].pack(fill="both", expand=True)
        self.active_output_tab = key
        self._paint_tabs(self.output_tab_buttons, key)

    def _paint_tabs(self, buttons, active_key):
        for key, button in buttons.items():
            if key == active_key:
                button.set_style(
                    self.colors["surface"],
                    self.colors["text"],
                    self.colors["surface"],
                    font=("Segoe UI Semibold", 9),
                )
            else:
                button.set_style(
                    self.colors["panel"],
                    self.colors["muted"],
                    self.colors["surface_hover"],
                    font=("Segoe UI", 9),
                )

    def _build_ui(self):
        root = tk.Frame(self, bg=self.colors["bg"], padx=18, pady=14)
        root.pack(fill="both", expand=True)

        header = tk.Frame(root, bg=self.colors["bg"])
        header.pack(fill="x", pady=(0, 14))

        title_area = tk.Frame(header, bg=self.colors["bg"])
        title_area.pack(side="left")
        tk.Label(
            title_area,
            text="YALex / YAPar",
            bg=self.colors["bg"],
            fg=self.colors["text"],
            font=("Segoe UI Semibold", 16),
        ).pack(anchor="w")

        actions = tk.Frame(header, bg=self.colors["bg"])
        actions.pack(side="right")
        self._button(actions, "Arbol regex", self._export_regex_tree, "ghost").pack(side="left", padx=(0, 8))
        self._button(actions, "Generar parser", self._export_parser, "ghost").pack(side="left", padx=(0, 10))
        self._button(actions, "Ejecutar", self._run, "primary").pack(side="left")

        body = tk.Frame(root, bg=self.colors["bg"])
        body.pack(fill="both", expand=True)
        body.grid_columnconfigure(0, weight=1, uniform="main")
        body.grid_columnconfigure(1, weight=1, uniform="main")
        body.grid_rowconfigure(0, weight=1)

        left_panel = self._panel(body)
        right_panel = self._panel(body)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        right_panel.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        left = left_panel.content
        right = right_panel.content

        editor_tabs = tk.Frame(left, bg=self.colors["panel"], padx=10, pady=10)
        editor_tabs.pack(fill="x")
        for key, title in (("yal", "YALex"), ("yalp", "YAPar"), ("input", "Entrada")):
            self.editor_tab_buttons[key] = self._tab_button(
                editor_tabs, title, lambda selected=key: self._select_editor_tab(selected)
            )
            self.editor_tab_buttons[key].pack(side="left", padx=(0, 6))

        editor_stack = tk.Frame(left, bg=self.colors["panel"])
        editor_stack.pack(fill="both", expand=True)
        for key, title in (("yal", "YALex"), ("yalp", "YAPar"), ("input", "Entrada")):
            frame = tk.Frame(editor_stack, bg=self.colors["panel"])
            self.editor_pages[key] = frame
            self.editors[key] = self._editor_panel(frame, key)

        output_tabs = tk.Frame(right, bg=self.colors["panel"], padx=10, pady=10)
        output_tabs.pack(fill="x")
        for key, title in (("results", "Resultados"), ("automaton", "Automata LR(0)"), ("tables", "Tablas")):
            self.output_tab_buttons[key] = self._tab_button(
                output_tabs, title, lambda selected=key: self._select_output_tab(selected)
            )
            self.output_tab_buttons[key].pack(side="left", padx=(0, 6))

        output_stack = tk.Frame(right, bg=self.colors["panel"])
        output_stack.pack(fill="both", expand=True)
        for key, title in (("results", "Resultados"), ("automaton", "Automata LR(0)"), ("tables", "Tablas")):
            frame = tk.Frame(output_stack, bg=self.colors["panel"])
            self.output_pages[key] = frame
            self.outputs[key] = self._text_widget(frame, readonly=True)

        self._select_editor_tab("yal")
        self._select_output_tab("results")

        status_shell = RoundedPanel(root, {**self.colors, "panel": self.colors["panel_alt"]}, radius=12, border=False)
        status_shell.pack(fill="x", pady=(12, 0))
        status = status_shell.content
        status.configure(bg=self.colors["panel_alt"], padx=12, pady=8)
        tk.Label(
            status,
            textvariable=self.status_var,
            bg=self.colors["panel_alt"],
            fg=self.colors["muted"],
            font=("Segoe UI", 9),
        ).pack(side="left")

    def _editor_panel(self, parent, key):
        header = tk.Frame(parent, bg=self.colors["panel"], padx=12, pady=8)
        header.pack(fill="x")

        self.file_labels[key] = tk.Label(
            header,
            text="Sin archivo",
            bg=self.colors["panel"],
            fg=self.colors["muted"],
            font=("Segoe UI", 9),
        )
        self.file_labels[key].pack(side="left", padx=(10, 0))

        self._button(header, "Abrir", lambda: self._load_file(key), "panel").pack(side="right", padx=(8, 0))
        self._button(header, "Guardar", lambda: self._save_file(key), "panel").pack(side="right")

        return self._text_widget(parent)

    def _text_widget(self, parent, readonly=False):
        frame = tk.Frame(parent, bg=self.colors["panel"], padx=12, pady=12)
        frame.pack(fill="both", expand=True)

        yscroll = tk.Scrollbar(
            frame,
            orient="vertical",
            bg=self.colors["line_soft"],
            troughcolor=self.colors["editor"],
            activebackground=self.colors["surface_hover"],
            relief="flat",
            bd=0,
            width=9,
        )
        xscroll = tk.Scrollbar(
            frame,
            orient="horizontal",
            bg=self.colors["line_soft"],
            troughcolor=self.colors["editor"],
            activebackground=self.colors["surface_hover"],
            relief="flat",
            bd=0,
            width=9,
        )
        text = tk.Text(
            frame,
            wrap="none",
            undo=True,
            font=("Consolas", 10),
            bg=self.colors["editor"],
            fg=self.colors["text"],
            insertbackground=self.colors["accent"],
            selectbackground=self.colors["selection"],
            inactiveselectbackground=self.colors["selection"],
            selectforeground=self.colors["text"],
            relief="flat",
            padx=14,
            pady=12,
            borderwidth=0,
            highlightthickness=1,
            highlightbackground=self.colors["editor"],
            highlightcolor=self.colors["accent_2"],
            yscrollcommand=yscroll.set,
            xscrollcommand=xscroll.set,
        )
        if readonly:
            text.configure(cursor="arrow")
        text._readonly = readonly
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
                self._refresh_file_label(key)
        self.status_var.set("Ejemplos cargados")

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
        self._refresh_file_label(key)
        self.status_var.set(f"Archivo cargado: {Path(path).name}")

    def _save_file(self, key):
        path = self.paths[key]
        if path is None:
            path = filedialog.asksaveasfilename()
            if not path:
                return
            self.paths[key] = Path(path)
        Path(path).write_text(self._get_text(self.editors[key]), encoding="utf-8")
        self._refresh_file_label(key)
        self.status_var.set(f"Guardado: {Path(path).name}")

    def _run(self):
        try:
            self.status_var.set("Ejecutando analisis...")
            self.update_idletasks()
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
                self._select_output_tab("results")
                self.status_var.set("Analisis completado")
        except Exception as exc:
            self._set_text(self.outputs["results"], f"ERROR: {exc}")
            self._select_output_tab("results")
            self.status_var.set("Error en el analisis")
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
            self.status_var.set(f"Arbol exportado: {Path(path).name}")
            messagebox.showinfo("Arbol Regex", f"Archivos generados:\n{path}\n{dot_path}")
        except Exception as exc:
            self.status_var.set("No se pudo exportar el arbol")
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
            self.status_var.set(f"Parser generado: {Path(out).name}")
            messagebox.showinfo("Parser generado", f"Parser: {out}\nLexer: {lexer_out}")
        except Exception as exc:
            self.status_var.set("No se pudo generar el parser")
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
        readonly = bool(getattr(widget, "_readonly", False))
        if readonly:
            widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", value)
        if readonly:
            widget.configure(state="disabled")

    def _refresh_file_label(self, key):
        label = self.file_labels.get(key)
        if not label:
            return
        path = self.paths.get(key)
        label.configure(text=self._short_path(path) if path else "Sin archivo")

    def _short_path(self, path):
        path = Path(path)
        try:
            return str(path.relative_to(PROJECT_ROOT))
        except ValueError:
            return path.name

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
