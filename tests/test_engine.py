import math
import unittest

from calculator.engine import CalculatorEngine, CalculationError


class CalculatorEngineTests(unittest.TestCase):
    def setUp(self):
        self.engine = CalculatorEngine()

    def test_basic_arithmetic(self):
        self.assertEqual(self.engine.evaluate("2+3*4"), 14)

    def test_display_symbols_and_constants(self):
        self.assertAlmostEqual(self.engine.evaluate("π×2"), math.pi * 2)

    def test_degree_trigonometry(self):
        self.assertAlmostEqual(self.engine.evaluate("sin(90)"), 1)

    def test_radian_trigonometry(self):
        self.engine.angle_mode = "RAD"
        self.assertAlmostEqual(self.engine.evaluate("sin(pi/2)"), 1)

    def test_scientific_functions(self):
        self.assertEqual(self.engine.evaluate("factorial(5)"), 120)
        self.assertEqual(self.engine.evaluate("sqrt(81)"), 9)

    def test_rejects_python_execution(self):
        with self.assertRaises(CalculationError):
            self.engine.evaluate("__import__('os')")

    def test_rejects_unsupported_syntax(self):
        with self.assertRaises(CalculationError):
            self.engine.evaluate("[1, 2, 3]")

    def test_rejects_division_by_zero(self):
        with self.assertRaises(CalculationError):
            self.engine.evaluate("1/0")


if __name__ == "__main__":
    unittest.main()
