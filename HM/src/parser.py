"""Parser and evaluator for the educational configuration language."""

from lark import Lark, Transformer


GRAMMAR = r"""
    start: statement*
    
    ?statement: dict_expr ";"?
              | const_decl
              | const_eval
              
    dict_expr: "@{" pair* "}"
    pair: name "=" value ";"
    
    const_decl: name "=" value
    const_eval: "?[" expression "]"
    
    ?expression: expression "+" term -> add
               | expression "-" term -> sub
               | term
               
    ?term: term "mod" atom -> mod
         | atom
         
    ?atom: HEX_NUMBER -> hex_number
         | DEC_NUMBER -> dec_number
         | name -> var
         | "(" expression ")"
         
    value: HEX_NUMBER -> hex_number
         | DEC_NUMBER -> dec_number
         | dict_expr
         | const_eval
         
    name: NAME
    HEX_NUMBER: /0[xX][0-9a-fA-F]+/
    DEC_NUMBER: /[0-9]+/
    NAME: /[a-z_]+/
    
    COMMENT: /REM[^\n]*/
    
    %import common.WS
    %ignore WS
    %ignore COMMENT
"""


class ConfigTransformer(Transformer):
    """Transforms the parse tree into Python objects and evaluates expressions."""

    def __init__(self):
        super().__init__()
        self.constants = {}

    def hex_number(self, items):
        """Convert hex string to integer."""
        return int(items[0], 16)

    def dec_number(self, items):
        """Convert decimal string to integer."""
        return int(items[0])

    def name(self, items):
        """Extract name from tree."""
        return str(items[0])

    def value(self, items):
        """Extract the actual value from the value rule."""
        return items[0]

    def var(self, items):
        """Get variable value."""
        name = items[0]
        if name not in self.constants:
            raise ValueError(f"Undefined variable: {name}")
        return self.constants[name]

    def add(self, items):
        """Addition operation."""
        return items[0] + items[1]

    def sub(self, items):
        """Subtraction operation."""
        return items[0] - items[1]

    def mod(self, items):
        """Modulo operation."""
        return items[0] % items[1]

    def pair(self, items):
        """Process key-value pair and save constants immediately."""
        name = str(items[0])
        value = items[1]

        if isinstance(value, int):
            self.constants[name] = value

        return (name, value)

    def dict_expr(self, items):
        """Process dictionary."""
        return dict(items)

    def const_decl(self, items):
        """Process constant declaration."""
        name = str(items[0])
        value = items[1]
        self.constants[name] = value
        return None

    def const_eval(self, items):
        """Process constant evaluation."""
        return items[0]

    def start(self, items):
        """Return the root result."""
        result = {}
        for item in items:
            if isinstance(item, dict):
                result.update(item)
            elif isinstance(item, int):
                result["expression_result"] = item
        return result


def parse_text(text):
    """Parse the input text and return the result dictionary."""
    parser = Lark(GRAMMAR, parser="lalr")
    tree = parser.parse(text)
    transformer = ConfigTransformer()
    return transformer.transform(tree)