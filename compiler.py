"""
Full compiler pipeline:  source code → tokens → AST → semantic analysis

Usage:
    python compiler.py                  # interactive prompt
    python compiler.py program.txt      # compile a file
    echo "int x; x = 1;" | python compiler.py
"""

import sys

from lexer    import tokenize
from parser   import parse, print_ast
from semantic import analyze, SemanticError


def compile_source(source, verbose=True):
    """
    Run the full pipeline on *source*.
    Returns the AST and symbol table on success, raises on error.
    """
    # ---- Stage 1: Lexical analysis ----
    if verbose:
        print("--- Stage 1: Lexical Analysis ---")
    tokens = tokenize(source)
    if verbose:
        print(tokens)
        print()

    # ---- Stage 2: Syntax analysis ----
    if verbose:
        print("--- Stage 2: Syntax Analysis (AST) ---")
    ast = parse(source)
    if verbose:
        print_ast(ast)
        print()

    # ---- Stage 3: Semantic analysis ----
    if verbose:
        print("--- Stage 3: Semantic Analysis ---")
    symbol_table = analyze(ast)
    if verbose:
        print("Passed. Symbol table:")
        print(symbol_table)
        print()

    return ast, symbol_table


def main():
    if len(sys.argv) > 1:
        # Read from file
        path = sys.argv[1]
        try:
            with open(path) as f:
                source = f.read()
        except FileNotFoundError:
            print(f"Error: file '{path}' not found.")
            sys.exit(1)
        print(f"Compiling '{path}'...\n")
        _run(source)

    elif not sys.stdin.isatty():
        # Piped input
        source = sys.stdin.read()
        _run(source)

    else:
        # Interactive REPL
        print("Mini-compiler REPL  (blank line to compile, Ctrl-C to quit)\n")
        while True:
            lines = []
            try:
                while True:
                    line = input(">>> " if not lines else "... ")
                    if line == "" and lines:
                        break
                    lines.append(line)
            except (KeyboardInterrupt, EOFError):
                print("\nBye.")
                break

            if not lines:
                continue

            source = "\n".join(lines)
            _run(source)
            print()


def _run(source):
    try:
        compile_source(source)
        print("Compilation successful.")
    except SyntaxError as e:
        print(f"SyntaxError: {e}")
    except SemanticError as e:
        print(f"SemanticError:\n{e}")


if __name__ == '__main__':
    main()
