"""
Milestone 2: Syntax Analysis (Recursive Descent Parser)

Grammar:
    program     ::= stmt*
    stmt        ::= decl_stmt | assign_stmt
    decl_stmt   ::= TYPE_KW ID ';'
    assign_stmt ::= ID '=' expr ';'
    expr        ::= term ('+' term)*
    term        ::= ID | NUM | STRING | '(' expr ')'
    TYPE_KW     ::= 'int' | 'string'
"""

from lexer import tokenize

# ---------------------------------------------------------------------------
# AST node definitions
# ---------------------------------------------------------------------------

class ASTNode:
    pass


class Program(ASTNode):
    def __init__(self, statements):
        self.statements = statements

    def __repr__(self):
        return f"Program(stmts={self.statements})"


class DeclStmt(ASTNode):
    def __init__(self, var_type, name):
        self.var_type = var_type   # 'int' or 'string'
        self.name = name

    def __repr__(self):
        return f"DeclStmt(type={self.var_type}, name='{self.name}')"


class AssignStmt(ASTNode):
    def __init__(self, name, expr):
        self.name = name
        self.expr = expr

    def __repr__(self):
        return f"AssignStmt(name='{self.name}', expr={self.expr})"


class BinOp(ASTNode):
    def __init__(self, op, left, right):
        self.op = op
        self.left = left
        self.right = right

    def __repr__(self):
        return f"BinOp(op='{self.op}', left={self.left}, right={self.right})"


class Identifier(ASTNode):
    def __init__(self, name):
        self.name = name

    def __repr__(self):
        return f"ID('{self.name}')"


class Number(ASTNode):
    def __init__(self, value):
        self.value = value

    def __repr__(self):
        return f"NUM({self.value})"


class StringLiteral(ASTNode):
    def __init__(self, value):
        self.value = value

    def __repr__(self):
        return f"STR({self.value})"


# ---------------------------------------------------------------------------
# Recursive descent parser
# ---------------------------------------------------------------------------

TYPE_KEYWORDS = {'int', 'string'}


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    # --- token navigation helpers ---

    def _current(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def _peek(self, offset=1):
        idx = self.pos + offset
        return self.tokens[idx] if idx < len(self.tokens) else None

    def _consume(self):
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def _expect(self, type_, value=None):
        tok = self._current()
        if tok is None:
            raise SyntaxError(
                f"Unexpected end of input; expected {type_!r}"
                + (f" '{value}'" if value else "")
            )
        if tok.type != type_:
            raise SyntaxError(
                f"Expected token type {type_!r} but got {tok.type!r} ('{tok.value}')"
            )
        if value is not None and tok.value != value:
            raise SyntaxError(f"Expected '{value}' but got '{tok.value}'")
        return self._consume()

    # --- grammar rules ---

    def parse(self):
        statements = []
        while self._current() is not None:
            statements.append(self._parse_stmt())
        return Program(statements)

    def _parse_stmt(self):
        tok = self._current()
        if tok is None:
            raise SyntaxError("Expected a statement but reached end of input")

        # A declaration starts with a type keyword ('int' or 'string') followed by an identifier
        if tok.type == 'ID' and tok.value in TYPE_KEYWORDS:
            nxt = self._peek()
            if nxt and nxt.type == 'ID':
                return self._parse_decl_stmt()

        # An assignment starts with an identifier
        if tok.type == 'ID':
            return self._parse_assign_stmt()

        raise SyntaxError(f"Unexpected token at start of statement: '{tok.value}'")

    def _parse_decl_stmt(self):
        """decl_stmt ::= TYPE_KW ID ';'"""
        type_tok = self._consume()          # 'int' or 'string'
        name_tok = self._expect('ID')
        self._expect('OP', ';')
        return DeclStmt(type_tok.value, name_tok.value)

    def _parse_assign_stmt(self):
        """assign_stmt ::= ID '=' expr ';'"""
        name_tok = self._expect('ID')
        self._expect('OP', '=')
        expr = self._parse_expr()
        self._expect('OP', ';')
        return AssignStmt(name_tok.value, expr)

    def _parse_expr(self):
        """expr ::= term ('+' term)*"""
        left = self._parse_term()
        while self._current() and self._current().type == 'OP' and self._current().value == '+':
            op = self._consume().value
            right = self._parse_term()
            left = BinOp(op, left, right)
        return left

    def _parse_term(self):
        """term ::= ID | NUM | STRING | '(' expr ')'"""
        tok = self._current()
        if tok is None:
            raise SyntaxError("Expected a term but reached end of input")

        if tok.type == 'NUM':
            self._consume()
            return Number(tok.value)

        if tok.type == 'STRING':
            self._consume()
            return StringLiteral(tok.value)

        if tok.type == 'ID':
            self._consume()
            return Identifier(tok.value)

        if tok.type == 'OP' and tok.value == '(':
            self._consume()             # consume '('
            expr = self._parse_expr()
            self._expect('OP', ')')
            return expr

        raise SyntaxError(f"Unexpected token in expression: '{tok.value}'")


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def parse(source_code):
    tokens = tokenize(source_code)
    return Parser(tokens).parse()


# ---------------------------------------------------------------------------
# Pretty-printer
# ---------------------------------------------------------------------------

def print_ast(node, indent=0, prefix=""):
    pad = "    " * indent
    if isinstance(node, Program):
        print(f"{pad}Program")
        for stmt in node.statements:
            print_ast(stmt, indent + 1)

    elif isinstance(node, DeclStmt):
        print(f"{pad}DeclStmt")
        print(f"{pad}  type : {node.var_type}")
        print(f"{pad}  name : {node.name}")

    elif isinstance(node, AssignStmt):
        print(f"{pad}AssignStmt  ({node.name} = ...)")
        print_ast(node.expr, indent + 1)

    elif isinstance(node, BinOp):
        print(f"{pad}BinOp '{node.op}'")
        print_ast(node.left,  indent + 1)
        print_ast(node.right, indent + 1)

    elif isinstance(node, Identifier):
        print(f"{pad}Identifier '{node.name}'")

    elif isinstance(node, Number):
        print(f"{pad}Number {node.value}")

    elif isinstance(node, StringLiteral):
        print(f"{pad}String {node.value}")


# ---------------------------------------------------------------------------
# Demo / manual test
# ---------------------------------------------------------------------------

def main():
    test_cases = [
        # --- valid programs ---
        ("Basic int declaration",        "int x;"),
        ("Basic string declaration",     "string name;"),
        ("Integer assignment",           "x = 5;"),
        ("Arithmetic expression",        "x = 5 + 2;"),
        ("Chained addition",             "x = 1 + 2 + 3;"),
        ("Variable-to-variable assign",  "x = y;"),
        ("String assignment",            'name = "Alice";'),
        ("String concatenation",         'name = "hello" + " world!";'),
        ("Mixed expression",             "x = a + 5;"),
        (
            "Full program",
            'int x;\nstring name;\nx = 5 + 2;\nname = "Alice";',
        ),
        # --- syntax errors ---
        ("Missing semicolon",            "x = 5"),
        ("Trailing operator",            "x = 5 +;"),
        ("Undeclared type",              "float y;"),
        ("Missing RHS",                  "x = ;"),
    ]

    for label, source in test_cases:
        print("=" * 60)
        print(f"[{label}]")
        print(f"Input: {source!r}")
        try:
            ast = parse(source)
            print_ast(ast)
        except SyntaxError as e:
            print(f"SyntaxError: {e}")
        print()


if __name__ == '__main__':
    main()
