"""Tests for the Calculator class."""

import unittest
from calculator.pkg.calculator import Calculator


class TestCalculator(unittest.TestCase):
    def setUp(self) -> None:
        self.calculator = Calculator()

    def test_addition(self) -> None:
        result = self.calculator.evaluate("3 + 5")
        self.assertEqual(result, 8)

    def test_subtraction(self) -> None:
        result = self.calculator.evaluate("10 - 4")
        self.assertEqual(result, 6)

    def test_multiplication(self) -> None:
        result = self.calculator.evaluate("3 * 4")
        self.assertEqual(result, 12)

    def test_division(self) -> None:
        result = self.calculator.evaluate("10 / 2")
        self.assertEqual(result, 5)

    def test_nested_expression(self) -> None:
        result = self.calculator.evaluate("3 * 4 + 5")
        self.assertEqual(result, 17)

    def test_complex_expression(self) -> None:
        result = self.calculator.evaluate("2 * 3 - 8 / 2 + 5")
        self.assertEqual(result, 7)

    def test_empty_expression(self) -> None:
        result = self.calculator.evaluate("")
        self.assertIsNone(result)

    def test_invalid_operator(self) -> None:
        with self.assertRaises(ValueError):
            self.calculator.evaluate("$ 3 5")

    def test_not_enough_operands(self) -> None:
        with self.assertRaises(ValueError):
            self.calculator.evaluate("+ 3")

    def test_parentheses(self) -> None:
        result = self.calculator.evaluate("(3 + 5) * 2")
        self.assertEqual(result, 16)

    def test_unary_minus(self) -> None:
        result = self.calculator.evaluate("-5 + 3")
        self.assertEqual(result, -2)

    def test_unary_plus(self) -> None:
        result = self.calculator.evaluate("+5 + 3")
        self.assertEqual(result, 8)

    def test_exponentiation(self) -> None:
        result = self.calculator.evaluate("2 ** 3")
        self.assertEqual(result, 8)

    def test_right_associative_exponentiation(self) -> None:
        # 2 ** 3 ** 2 should be 2 ** (3 ** 2) = 2 ** 9 = 512, not (2 ** 3) ** 2 = 64
        result = self.calculator.evaluate("2 ** 3 ** 2")
        self.assertEqual(result, 512)

    def test_floating_point(self) -> None:
        result = self.calculator.evaluate("3.5 + 2.5")
        self.assertEqual(result, 6)

    def test_mixed_operations(self) -> None:
        result = self.calculator.evaluate("2 + 3 * 4 - 1")
        self.assertEqual(result, 15)

    def test_division_by_zero(self) -> None:
        with self.assertRaises(ValueError):
            self.calculator.evaluate("10 / 0")

    def test_complex_parenthesized(self) -> None:
        result = self.calculator.evaluate("(1 + 2) * (3 + 4) / (5 - 3)")
        self.assertEqual(result, 7)

    def test_spaceship(self) -> None:
        # Test expression with spaces
        result = self.calculator.evaluate("10 - 3")
        self.assertEqual(result, 7)


if __name__ == "__main__":
    unittest.main()