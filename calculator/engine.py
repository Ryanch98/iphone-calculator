"""Safe mathematical expression evaluation."""

import ast
import math
import operator

OPERATORS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.Mod: operator.mod, ast.Pow: operator.pow,
    ast.USub: operator.neg, ast.UAdd: operator.pos,
}
MAX_EXPRESSION_LENGTH = 250
MAX_AST_NODES = 100


def _validate_result(value):
    if isinstance(value, complex) or not isinstance(value, (int, float)):
        raise ValueError("Invalid result")
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("Result is not finite")
    return value


def _factorial(value):
    if value < 0 or not float(value).is_integer() or value > 170:
        raise ValueError("Invalid factorial")
    return math.factorial(int(value))


def _functions(degrees):
    def angle(value):
        return math.radians(value) if degrees else value
    def inverse_angle(function, value):
        result = function(value)
        return math.degrees(result) if degrees else result
    return {
        "sin": lambda x: math.sin(angle(x)),
        "cos": lambda x: math.cos(angle(x)),
        "tan": lambda x: math.tan(angle(x)),
        "asin": lambda x: inverse_angle(math.asin, x),
        "acos": lambda x: inverse_angle(math.acos, x),
        "atan": lambda x: inverse_angle(math.atan, x),
        "sqrt": math.sqrt, "cbrt": math.cbrt,
        "log": math.log10, "ln": math.log,
        "factorial": _factorial, "exp": math.exp,
        "tenpow": lambda x: 10 ** x,
        "sinh": math.sinh, "cosh": math.cosh, "tanh": math.tanh,
    }


def _evaluate(node, degrees):
    if isinstance(node, ast.Constant):
        if type(node.value) in (int, float):
            return node.value
        raise ValueError("Only numeric constants are allowed")
    if isinstance(node, ast.Name):
        constants = {"pi": math.pi, "e": math.e}
        if node.id in constants:
            return constants[node.id]
        raise ValueError("Unknown constant")
    if isinstance(node, ast.BinOp):
        operation = OPERATORS.get(type(node.op))
        if operation is None:
            raise ValueError("Unsupported operator")
        left = _evaluate(node.left, degrees)
        right = _evaluate(node.right, degrees)
        if isinstance(node.op, ast.Pow) and abs(right) > 1000:
            raise ValueError("Exponent is too large")
        return _validate_result(operation(left, right))
    if isinstance(node, ast.UnaryOp):
        operation = OPERATORS.get(type(node.op))
        if operation is None:
            raise ValueError("Unsupported operator")
        return _validate_result(operation(_evaluate(node.operand, degrees)))
    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name) or node.keywords or len(node.args) != 1:
            raise ValueError("Invalid function call")
        function = _functions(degrees).get(node.func.id)
        if function is None:
            raise ValueError("Unknown function")
        return _validate_result(function(_evaluate(node.args[0], degrees)))
    raise ValueError("Invalid expression")


def calculate_expression(expression, degrees=True):
    expression = expression.strip()
    if not expression or len(expression) > MAX_EXPRESSION_LENGTH:
        raise ValueError("Invalid expression length")
    normalized = expression.replace("×", "*").replace("÷", "/").replace("^", "**").replace("π", "pi")
    tree = ast.parse(normalized, mode="eval")
    if sum(1 for _ in ast.walk(tree)) > MAX_AST_NODES:
        raise ValueError("Expression is too complex")
    return _validate_result(_evaluate(tree.body, degrees))


def format_result(value):
    return str(round(value, 10)) if isinstance(value, float) else str(value)
