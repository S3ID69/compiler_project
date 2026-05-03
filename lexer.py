import re

# Token types
KEYWORDS = {'if', 'then', 'else'}

TOKEN_PATTERNS = [
    ('NUM',    r'\d+'),
    ('ID',     r'[a-zA-Z_][a-zA-Z0-9_]*'),
    ('OP',     r'[+\-*/=<>!{}();,]'),
    ('STRING', r'"[^"]*"'),
    ('SKIP',   r'[ \t\n\r]+'),
    ('MISMATCH', r'.'),
]

MASTER_PATTERN = re.compile(
    '|'.join(f'(?P<{name}>{pattern})' for name, pattern in TOKEN_PATTERNS)
)


class Token:
    def __init__(self, type_, value):
        self.type = type_
        self.value = value

    def __repr__(self):
        if self.type == 'KW':
            return f"KW('{self.value}')"
        if self.type == 'ID':
            return f"ID('{self.value}')"
        if self.type == 'NUM':
            return f"NUM({self.value})"
        if self.type == 'STRING':
            return f"STR({self.value})"
        return f"'{self.value}'"


def tokenize(source_code):
    tokens = []
    for match in MASTER_PATTERN.finditer(source_code):
        kind = match.lastgroup
        value = match.group()

        if kind == 'SKIP':
            continue
        elif kind == 'MISMATCH':
            raise SyntaxError(f"Unexpected character: {value!r}")
        elif kind == 'NUM':
            tokens.append(Token('NUM', int(value)))
        elif kind == 'ID':
            if value in KEYWORDS:
                tokens.append(Token('KW', value))
            else:
                tokens.append(Token('ID', value))
        elif kind == 'STRING':
            tokens.append(Token('STRING', value))
        elif kind == 'OP':
            tokens.append(Token('OP', value))

    return tokens


def main():
    test_cases = [
        "x = 5 + 2;",
        "z = x * (y - 3);",
        "if a = b then\n    a = a + 1;\nelse\n    b = b - 1;",
        'if x > 10 then { x = x - 1; }',
    ]

    for source in test_cases:
        print(f"Input:\n{source}")
        try:
            tokens = tokenize(source)
            print(f"Output:\n{tokens}\n")
        except SyntaxError as e:
            print(f"Error: {e}\n")


if __name__ == '__main__':
    main()
