# Compilador Nova — CC3032 Construcción de Compiladores

Compilador completo de un lenguaje imperativo tipado (**Nova**), construido
sobre las herramientas del curso anterior (**YALex** y **YAPar**), con IDE
propio que visualiza todas las fases.

```
fuente .nova
  │  YALex: regex → NFA (Thompson) → DFA (subconjuntos) → DFA mínimo
  ▼
tokens ──► YAPar: gramática → LALR(1) ──► AST (acciones semánticas)
  ▼
análisis semántico (tabla de símbolos + tipos)          ← Proyecto Fase 1
  ▼
código intermedio TAC → optimizador                     ← Proyecto Fase 2
  ▼
bytecode (máquina de pila) → VM: ejecución              ← Proyecto Fase 3
```

## El lenguaje Nova

Tipos `int`, `bool`, `string`, `void`; funciones con recursión; `if/else`
(incluye `else if`), `while`, `print`; operadores aritméticos, relacionales
y lógicos con cortocircuito; variables globales y locales con ámbitos
anidados; comentarios `//`.

```c
int fib(int n) {
    if (n <= 1) { return n; }
    return fib(n - 1) + fib(n - 2);
}

void main() {
    print("fib(10):");
    print(fib(10));
}
```

La especificación léxica está en `examples/nova/nova.yal` (procesada por
YALex) y la gramática LALR(1) —0 conflictos, 124 estados— en
`examples/nova/nova.yalp` (procesada por YAPar).

## Ejecutar

**IDE** (recomendado):

```bash
python scripts/nova_ide.py
```

Editor con números de línea y resaltado; pestañas por fase: Tokens, AST,
Símbolos, TAC, TAC optimizado, Bytecode, Salida y Errores (clicables:
saltan a la línea). `F5` compila y ejecuta; incluye los ejemplos y un
interruptor del optimizador.

**Línea de comandos:**

```bash
python scripts/novac.py examples/nova/programs/fibonacci.nova
python scripts/novac.py examples/nova/programs/optimiza.nova --tac --opt
python scripts/novac.py programa.nova --tokens --ast --simbolos --bytecode
python scripts/novac.py programa.nova --no-opt --no-run
```

**Pruebas:**

```bash
python tests/test_compiler.py      # compilador Nova (3 fases, 13 pruebas)
python tests/test_integration.py   # pipeline YALex/YAPar del curso anterior
```

## Fases del proyecto

### Fase 1 — Análisis semántico (`src/compiler/semantic.py`)

Tabla de símbolos con ámbitos anidados (global → función → bloques).
Verifica: declaración antes de uso, redeclaración, tipos en operadores,
asignaciones y condiciones, aridad y tipos de argumentos, `return`
compatible con la función, retorno en **todos** los caminos, `main()`
obligatorio. Reporta *todos* los errores con línea y columna, más avisos
(variable sin usar, código inalcanzable). Anota cada expresión del AST con
su tipo estático.

### Fase 2 — Código intermedio y optimización (`src/compiler/tac.py`, `optimizer.py`)

Generación de código de tres direcciones con temporales y etiquetas;
`&&`/`||` con cortocircuito. El optimizador itera hasta punto fijo:
plegado de constantes, propagación de constantes y copias, simplificación
algebraica (`x*1`, `x+0`, `x*0`, `x/1`), saltos con condición constante,
eliminación de código inalcanzable y de asignaciones muertas, limpieza de
saltos/etiquetas. El IDE muestra el TAC antes y después con estadísticas.

### Fase 3 — Generación de código y ejecución (`src/compiler/codegen.py`, `vm.py`)

El TAC se traduce a bytecode de una máquina virtual de pila (backpatching
de etiquetas). La VM ejecuta con frames por llamada, globales compartidas,
errores en tiempo de ejecución (división entre cero) y límite de pasos
contra bucles infinitos.

## Estructura

```
src/yalex/        generador de lexers (regex, NFA, DFA, minimización)
src/yapar/        generador de parsers (FIRST/FOLLOW, LR(0), SLR, LALR, LL(1))
src/compiler/     el compilador Nova:
    frontend.py      lexer YALex + parser LALR con acciones semánticas (AST)
    semantic.py      Fase 1: tabla de símbolos y verificación de tipos
    tac.py           Fase 2: código intermedio de tres direcciones
    optimizer.py     Fase 2: optimizador de TAC
    codegen.py       Fase 3: TAC → bytecode
    vm.py            Fase 3: máquina virtual de pila
    pipeline.py      orquestador de fases
scripts/
    nova_ide.py      IDE del compilador
    novac.py         compilador por consola
    ide.py, main.py  herramientas del curso anterior (YALex/YAPar)
examples/nova/
    nova.yal, nova.yalp          especificación del lenguaje
    programs/*.nova              fibonacci, primos, strings, errores, optimiza
generated/        lexers, tablas cacheadas y artefactos generados
tests/            pruebas de integración de ambos proyectos
```

`examples/nova/programs/errores.nova` es una demo de la Fase 1 (8 errores
semánticos que el compilador reporta con ubicación exacta) y
`optimiza.nova` una demo de la Fase 2 (el optimizador reduce `main` de 25
a 6 instrucciones y evalúa `print(x + y)` en tiempo de compilación).

## Requisitos

Python 3.10+. La interfaz usa `tkinter` (incluido en Python estándar).
