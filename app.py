"""
Web interface for the Mini Compiler.
Run:  python app.py
Then open http://127.0.0.1:5000 in your browser.
"""

import threading
import webbrowser
from flask import Flask, render_template, request, jsonify

from lexer    import tokenize
from parser   import (
    parse,
    Program, DeclStmt, AssignStmt,
    BinOp, Identifier, Number, StringLiteral,
)
from semantic import analyze, SemanticError

app = Flask(__name__)


# ---------------------------------------------------------------------------
# Helpers: convert internal structures to JSON-serialisable dicts
# ---------------------------------------------------------------------------

def _tok_json(tok):
    return {"type": tok.type, "value": str(tok.value), "repr": repr(tok)}


def _ast_json(node):
    if isinstance(node, Program):
        return {"kind": "Program",    "children": [_ast_json(s) for s in node.statements]}
    if isinstance(node, DeclStmt):
        return {"kind": "DeclStmt",   "var_type": node.var_type, "name": node.name}
    if isinstance(node, AssignStmt):
        return {"kind": "AssignStmt", "name": node.name, "expr": _ast_json(node.expr)}
    if isinstance(node, BinOp):
        return {"kind": "BinOp",      "op": node.op,
                "left": _ast_json(node.left), "right": _ast_json(node.right)}
    if isinstance(node, Identifier):
        return {"kind": "Identifier", "name": node.name}
    if isinstance(node, Number):
        return {"kind": "Number",     "value": node.value}
    if isinstance(node, StringLiteral):
        return {"kind": "String",     "value": node.value}
    return {"kind": "Unknown"}


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/compile", methods=["POST"])
def compile_route():
    source = (request.get_json() or {}).get("source", "").strip()
    out = {"tokens": None, "ast": None, "symbols": None, "stage": 0, "error": None}

    if not source:
        out["error"] = {"stage": "Input", "message": "Please enter some source code."}
        return jsonify(out)

    # Stage 1 — Lexer
    try:
        tokens = tokenize(source)
        out["tokens"] = [_tok_json(t) for t in tokens]
        out["stage"] = 1
    except SyntaxError as e:
        out["error"] = {"stage": "Lexer", "message": str(e)}
        return jsonify(out)

    # Stage 2 — Parser
    try:
        ast = parse(source)
        out["ast"] = _ast_json(ast)
        out["stage"] = 2
    except SyntaxError as e:
        out["error"] = {"stage": "Parser", "message": str(e)}
        return jsonify(out)

    # Stage 3 — Semantic Analyzer
    try:
        sym = analyze(ast)
        out["symbols"] = sym.all_vars()
        out["stage"] = 3
    except SemanticError as e:
        out["error"] = {"stage": "Semantic Analyzer", "message": str(e)}
        return jsonify(out)

    return jsonify(out)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    url = "http://127.0.0.1:5000"
    threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    print(f"Starting Mini Compiler at {url}")
    app.run(debug=False)
