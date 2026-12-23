"""Safe mathematical expression evaluation, independent from the GUI."""

from __future__ import annotations

import ast
import math
import operator
from dataclasses import dataclass
from typing import Callable


class CalculationError(ValueError):
    """Raised when an expression is invalid or outside supported limits."""


_BINARY_OPERATORS: dict[type[ast.operator], Callable] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_UNARY_OPERATORS: dict[type[ast.unaryop], Callable] = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}
_CONSTANTS = {"pi": math.pi, "e": math.e}


@dataclass
class CalculatorEngine:
    """Evaluate calculator expressions with a restricted AST allow-list."""

    angle_mode: str = "DEG"
    max_expression_length: int = 250
    max_ast_nodes: int = 100
    max_exponent: float = 1000

    def _trig(self, function: Callable[[float], float]) -> Callable[[float], float]:
        if self.angle_mode == "DEG":
            return lambda value: function(math.radians(value))
        return function

    def _functions(self) -> dict[str, Callable[[float], float]]:
        return {
            "sin": self._trig(math.sin),
            "cos": self._trig(math.cos),
            "tan": self._trig(math.tan),
            "asin": lambda x: self._inverse_trig(math.asin, x),
            "acos": lambda x: self._inverse_trig(math.acos, x),
            "atan": lambda x: self._inverse_trig(math.atan, x),
            "sqrt": math.sqrt,
            "cbrt": math.cbrt,
            "log": math.log10,
            "ln": math.log,
            "factorial": self._factorial,
            "exp": math.exp,
            "tenpow": lambda x: 10**x,
            "sinh": math.sinh,
            "cosh": math.cosh,
            "tanh": math.tanh,
        }

    def _inverse_trig(self, function: Callable[[float], float], value: float) -> float:
        result = function(value)
        return math.degrees(result) if self.angle_mode == "DEG" else result

    @staticmethod
    def _factorial(value: float) -> int:
        if value < 0 or not float(value).is_integer():
            raise CalculationError("Factorial requires a non-negative integer")
        if value > 500:
            raise CalculationError("Number is too large")
        return math.factorial(int(value))

    @staticmethod
    def _validate_number(value):
        if isinstance(value, complex) or not isinstance(value, (int, float)):
            raise CalculationError("Invalid result")
        if isinstance(value, float) and not math.isfinite(value):
            raise CalculationError("Result is not finite")
        if isinstance(value, int) and value.bit_length() > 4096:
            raise CalculationError("Result is too large")
        return value

    def _evaluate(self, node: ast.AST):
        if isinstance(node, ast.Constant):
            if type(node.value) not in (int, float):
                raise CalculationError("Only numeric values are allowed")
            return self._validate_number(node.value)

        if isinstance(node, ast.Name):
            if node.id not in _CONSTANTS:
                raise CalculationError("Unknown constant")
            return _CONSTANTS[node.id]

        if isinstance(node, ast.BinOp):
            operation = _BINARY_OPERATORS.get(type(node.op))
            if operation is None:
                raise CalculationError("Unsupported operator")
            left = self._evaluate(node.left)
            right = self._evaluate(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > self.max_exponent:
                raise CalculationError("Exponent is too large")
            return self._validate_number(operation(left, right))

        if isinstance(node, ast.UnaryOp):
            operation = _UNARY_OPERATORS.get(type(node.op))
            if operation is None:
                raise CalculationError("Unsupported unary operator")
            return self._validate_number(operation(self._evaluate(node.operand)))

        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name) or node.keywords or len(node.args) != 1:
                raise CalculationError("Invalid function call")
            function = self._functions().get(node.func.id)
            if function is None:
                raise CalculationError("Unsupported function")
            return self._validate_number(function(self._evaluate(node.args[0])))

        raise CalculationError("Invalid expression")

    def evaluate(self, expression: str):
        expression = expression.strip()
        if not expression or len(expression) > self.max_expression_length:
            raise CalculationError("Expression is empty or too long")
        normalized = (
            expression.replace("×", "*")
            .replace("÷", "/")
            .replace("^", "**")
            .replace("π", "pi")
        )
        try:
            tree = ast.parse(normalized, mode="eval")
            if sum(1 for _ in ast.walk(tree)) > self.max_ast_nodes:
                raise CalculationError("Expression is too complex")
            return self._evaluate(tree.body)
        except CalculationError:
            raise
        except (SyntaxError, ZeroDivisionError, OverflowError, ValueError, TypeError) as error:
            raise CalculationError(str(error) or "Math error") from error

    @staticmethod
    def format_result(value) -> str:
        if isinstance(value, float):
            if value == 0:
                return "0"
            return f"{value:.10g}"
        return str(value)
