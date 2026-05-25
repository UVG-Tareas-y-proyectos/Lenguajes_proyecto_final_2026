# Proyecto 2 - YALex y YAPar

Generador de analizadores lexicos y sintacticos. El flujo principal lee una
especificacion YALex, una gramatica YAPar y un archivo de entrada; luego genera
tokens, FIRST/FOLLOW, automatas LR y tablas SLR(1), LALR(1) y LL(1).

## Estructura

- `src/yalex/`: lector YALex, regex, NFA, DFA y generacion de lexer.
- `src/yapar/`: lector YAPar, gramatica, FIRST/FOLLOW, LR(0), SLR, LALR y LL(1).
- `src/bridge/` y `src/shared/`: adaptadores y clase `Token`.
- `scripts/`: consola principal, interfaz grafica y generador YAPar.
- `examples/basic/`: ejemplo pequeno para probar SLR/LALR/LL(1).
- `examples/full/`: ejemplo con clases, funciones, recursion y listas.
- `generated/`: lexers, parsers y arboles generados.
- `tests/`: pruebas de integracion.

## Requisitos

Python 3.10 o superior. En Windows no se necesita instalar nada extra para la
interfaz porque usa `tkinter`.

## Ejecutar

Desde la carpeta raiz del proyecto:

```bash
python scripts\main.py --yal examples\basic\example.yal --yalp examples\basic\example_ll1.yalp --input examples\basic\input.txt
```

Si Windows no reconoce `python`, usa `py` en los mismos comandos.

Ejemplo completo:

```bash
python scripts\main.py --yal examples\full\full_language.yal --yalp examples\full\full_language.yalp --input examples\full\full_input.txt --no-ll1
```

Opciones utiles:

```bash
python scripts\main.py --yal examples\basic\example.yal --yalp examples\basic\example_ll1.yalp --input examples\basic\input.txt -t
python scripts\main.py --yal examples\basic\example.yal --yalp examples\basic\example_ll1.yalp --input examples\basic\input.txt -v
```

`-t` muestra tokens y `-v` muestra informacion extra del automata y las tablas.

## Generar Lexer

```bash
python src\yalex\yalex_gen.py examples\full\full_language.yal -o generated\full_lexer.py --tree generated\full_regex_tree.svg --dot generated\full_regex_tree.dot
```

## Generar Parser

```bash
python scripts\yapar_cli.py examples\full\full_language.yalp -l examples\full\full_language.yal -o generated\full_parser.py
python generated\full_parser.py examples\full\full_input.txt
```

El comando genera tambien `generated\full_parser_lexer.py`.

## Interfaz

```bash
python scripts\ide.py
```

La interfaz carga los ejemplos basicos por defecto y permite ejecutar el
analisis, revisar tablas, exportar el arbol regex y generar el parser fuente.

## Pruebas

```bash
python tests\test_integration.py
```

Verificacion rapida de sintaxis:

```bash
python -m py_compile scripts\main.py scripts\ide.py scripts\yapar_cli.py tests\test_integration.py src\yalex\*.py src\yapar\*.py src\bridge\*.py src\shared\*.py
```

## Alcance Implementado

- Lectura de archivos `.yal` y `.yalp`.
- Generacion de lexer Python desde YALex.
- Prioridad por lexema mas largo y orden de regla.
- Arbol de expresiones regulares en SVG y DOT.
- Tokens declarados con `%token` e ignorados con `IGNORE`.
- FIRST, FOLLOW, automata LR(0), tablas SLR(1), LALR(1) y LL(1).
- Parser Python independiente generado desde YAPar.
- Ejecucion por consola e interfaz grafica.
- Ejemplos para asignaciones, expresiones, clases, funciones, recursion y listas.
