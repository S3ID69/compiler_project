"""
Milestone 3: Semantic Analysis

Checks performed on the AST:
  - No duplicate declarations
  - Variables must be declared before use (in assignments and expressions)
  - Type compatibility in assignments (int var must receive an int expression)
  - Type compatibility in binary operations (both operands must share a type)
"""

from parser import (
    Program, DeclStmt, AssignStmt,
    BinOp, Identifier, Number, StringLiteral,
)


# ---------------------------------------------------------------------------
# Errors
# ---------------------------------------------------------------------------

class SemanticError(Exception):
    pass


# ---------------------------------------------------------------------------
# Symbol table
# ---------------------------------------------------------------------------

class SymbolTable:
    def __init__(self):
        self._table = {}

    def declare(self, name, var_type):
        if name in self._table:
            raise SemanticError(f"Variable '{name}' is already declared")
        self._table[name] = var_type

    def lookup(self, name):
        if name not in self._table:
            raise SemanticError(f"Variable '{name}' used before declaration")
        return self._table[name]

    def all_vars(self):
        return dict(self._table)

    def __repr__(self):
        rows = [f"  {k}: {v}" for k, v in self._table.items()]
        return "SymbolTable:\n" + ("\n".join(rows) if rows else "  (empty)")


# ---------------------------------------------------------------------------
# Semantic analyzer
# ---------------------------------------------------------------------------

class SemanticAnalyzer:
    def __init__(self):
        self.symbol_table = SymbolTable()
        self.errors = []

    def analyze(self, program):
        for stmt in program.statements:
            self._check_stmt(stmt)
        if self.errors:
            raise SemanticError("\n".join(self.errors))
        return self.symbol_table

    # --- statement checks ---

    def _check_stmt(self, stmt):
        if isinstance(stmt, DeclStmt):
            self._check_decl(stmt)
        elif isinstance(stmt, AssignStmt):
            self._check_assign(stmt)

    def _check_decl(self, stmt):
        try:
            self.symbol_table.declare(stmt.name, stmt.var_type)
        except SemanticError as e:
            self.errors.append(str(e))

    def _check_assign(self, stmt):
        # Variable must be declared
        try:
            declared_type = self.symbol_table.lookup(stmt.name)
        except SemanticError as e:
            self.errors.append(str(e))
            # Still try to type-check the RHS so we catch more errors in one pass
            self._infer_type(stmt.expr)
            return

        expr_type = self._infer_type(stmt.expr)
        if expr_type and declared_type != expr_type:
            self.errors.append(
                f"Type mismatch: '{stmt.name}' is declared as '{declared_type}' "
                f"but the assigned expression is of type '{expr_type}'"
            )

    # --- type inference ---

    def _infer_type(self, node):
        """Return the inferred type string ('int' or 'string'), or None on error."""
        if isinstance(node, Number):
            return 'int'

        if isinstance(node, StringLiteral):
            return 'string'

        if isinstance(node, Identifier):
            try:
                return self.symbol_table.lookup(node.name)
            except SemanticError as e:
                self.errors.append(str(e))
                return None

        if isinstance(node, BinOp):
            left_type  = self._infer_type(node.left)
            right_type = self._infer_type(node.right)
            if left_type is None or right_type is None:
                return None          # error already recorded
            if left_type != right_type:
                self.errors.append(
                    f"Type mismatch in '{node.op}' expression: "
                    f"left is '{left_type}', right is '{right_type}'"
                )
                return None
            return left_type

        self.errors.append(f"Unknown AST node type: {type(node).__name__}")
        return None


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def analyze(ast):
    """Run semantic analysis on a parsed AST. Returns the SymbolTable."""
    return SemanticAnalyzer().analyze(ast)


# ---------------------------------------------------------------------------
# Demo / manual tests
# ---------------------------------------------------------------------------

def main():
    from parser import parse

    test_cases = [
        # --- valid ---
        ("All valid",
         'int x;\nstring name;\nx = 5 + 2;\nname = "Alice";'),

        ("Chained int addition",
         'int a;\nint b;\na = 1 + 2 + 3;\nb = a + 10;'),

        ("String concat",
         'string s;\ns = "hello" + " world!";'),

        # --- semantic errors ---
        ("Assign string to int",
         'int x;\nx = "hello";'),

        ("Assign int to string",
         'string s;\ns = 42;'),

        ("Use before declaration",
         'x = 5;'),

        ("Mixed types in expression",
         'int x;\nstring s;\nint result;\nresult = x + s;'),

        ("Duplicate declaration",
         'int x;\nint x;'),

        ("Undeclared var in expression",
         'int x;\nx = y + 1;'),

        ("Multiple errors at once",
         'int x;\nx = "oops";\nz = 99;'),
    ]

    for label, source in test_cases:
        print("=" * 60)
        print(f"[{label}]")
        print(f"Source:\n{source}\n")
        try:
            ast = parse(source)
            sym = analyze(ast)
            print("Semantic analysis passed.")
            print(sym)
        except SemanticError as e:
            print(f"SemanticError:\n{e}")
        print()


if __name__ == '__main__':
    main()
