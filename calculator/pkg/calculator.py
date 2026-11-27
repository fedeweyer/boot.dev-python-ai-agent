"""Calculator package with expression evaluation."""

from collections.abc import Callable
from decimal import Decimal, getcontext
import re

getcontext().prec = 50


class Calculator:
    """A calculator that evaluates mathematical expressions with proper operator precedence."""

    # Operator definitions: (precedence, associativity, function)
    # Higher precedence means evaluated first
    _operators: dict[str, tuple[int, str, Callable[[Decimal, Decimal], Decimal]]] = {
        "+": (2, "left", lambda a, b: a + b),
        "-": (2, "left", lambda a, b: a - b),
        "*": (3, "left", lambda a, b: a * b),
        "/": (3, "left", lambda a, b: a / b),
        "**": (4, "right", lambda a, b: a ** b),
        "^": (4, "right", lambda a, b: a ** b),
    }

    _functions: dict[str, Callable[..., Decimal]] = {}

    def __init__(self) -> None:
        """Initialize the calculator with standard operators."""
        self._operators = dict(self._operators)

    def evaluate(self, expression: str) -> Decimal | None:
        """
        Evaluate a mathematical expression.

        Supports:
        - Basic arithmetic: +, -, *, /
        - Operator precedence
        - Parentheses for grouping
        - Unary plus and minus
        - Exponentiation (** or ^)
        - Decimal numbers

        Args:
            expression: The mathematical expression to evaluate.

        Returns:
            The result as a Decimal, or None if the expression is empty/whitespace.
        """
        if not expression or expression.isspace():
            return None

        # Tokenize the expression
        tokens = self._tokenize(expression)

        if not tokens:
            return None

        # Convert to postfix notation using Shunting-yard algorithm
        postfix = self._to_postfix(tokens)

        # Evaluate the postfix expression
        result = self._evaluate_postfix(postfix)

        return result if result is not None else None

    def _tokenize(self, expression: str) -> list[str]:
        """
        Tokenize the expression into numbers and operators.

        Handles:
        - Decimal numbers (including negative)
        - Parentheses
        - All operators
        - Whitespace

        Returns:
            A list of tokens.
        """
        # Remove all whitespace for tokenization
        expr = expression.replace(" ", "")

        # Token pattern: numbers (including decimals and negatives), operators, parentheses
        # The pattern captures:
        #   - Numbers: digits with optional decimal part
        #   - Operators: +, -, *, /, **, ^
        #   - Parentheses: (, )
        token_pattern = r"(\d+\.?\d*|[-+*/^()])"
        tokens = re.findall(token_pattern, expr)

        # Post-process to handle unary operators
        tokens = self._handle_unary_operators(tokens)

        return tokens

    def _handle_unary_operators(self, tokens: list[str]) -> list[str]:
        """
        Handle unary plus and minus operators.

        Converts expressions like:
        - "5 * -3" -> "5 * -3" (keep as is, -3 is a negative number)
        - "-5 + 3" -> "(-5) + 3" (wrap negative number)
        - "5 * (-3 + 2)" -> handle inside parentheses

        Returns:
            A list of tokens with unary operators properly handled.
        """
        if not tokens:
            return tokens

        result: list[str] = []
        i = 0
        while i < len(tokens):
            token = tokens[i]

            # Check if this is a unary minus
            is_unary_minus = (
                token == "-"
                and (i == 0 or tokens[i - 1] in "(*+-/^")
                and (i + 1 < len(tokens) and (tokens[i + 1].lstrip("-").isdigit() or tokens[i + 1] == "("))
            )

            # Check if this is a unary plus
            is_unary_plus = (
                token == "+"
                and (i == 0 or tokens[i - 1] in "(*+-/^")
            )

            if is_unary_minus:
                # Look ahead to see if the next token is a number or parenthesis
                if i + 1 < len(tokens):
                    next_token = tokens[i + 1]
                    if next_token == "(":
                        # Unary minus before parenthesis: -(expr)
                        # We'll handle this in the shunting-yard algorithm
                        result.append(token)
                    elif next_token.lstrip("-").isdigit():
                        # Negative number: -5
                        # Combine the minus with the number
                        # Find the full number (could be like -12.34)
                        j = i + 1
                        num_str = next_token
                        while j < len(tokens) and (tokens[j].lstrip("-").isdigit() or tokens[j] == "."):
                            num_str += tokens[j]
                            j += 1
                        # Replace the minus and number with a negative number token
                        result.append(f"-{num_str}")
                        i = j - 1  # Adjust index
                    else:
                        result.append(token)
                else:
                    result.append(token)
            elif is_unary_plus:
                # Unary plus: just skip it, as +5 == 5
                if i + 1 < len(tokens) and tokens[i + 1] == "(":
                    # +(... ) - we still need the parentheses
                    result.append(token)
                # Otherwise just skip the unary plus
            else:
                result.append(token)

            i += 1

        return result

    def _to_postfix(self, tokens: list[str]) -> list[str]:
        """
        Convert infix expression to postfix notation using the Shunting-yard algorithm.

        Handles operator precedence and associativity.

        Returns:
            A list of tokens in postfix notation.
        """
        output: list[str] = []
        operators: list[str] = []

        for token in tokens:
            # If the token is a number, add it to output
            if self._is_number(token):
                output.append(token)
            # If the token is a left parenthesis, push it onto the operator stack
            elif token == "(":
                operators.append(token)
            # If the token is a right parenthesis, pop operators until left parenthesis
            elif token == ")":
                while operators and operators[-1] != "(":
                    output.append(operators.pop())
                if not operators or operators[-1] != "(":
                    raise ValueError("Mismatched parentheses: unexpected ')'")
                operators.pop()  # Discard the "("
            # If the token is an operator
            elif token in self._operators:
                precedence, associativity = self._operators[token][0], self._operators[token][1]
                # While there is an operator at the top of the operator stack with greater precedence,
                # or equal precedence and left associativity, pop operators from the stack to the output
                while (
                    operators
                    and operators[-1] != "("
                    and self._should_pop_operator(
                        self._operators.get(operators[-1], (0, ""))[0],
                        precedence,
                        associativity,
                    )
                ):
                    output.append(operators.pop())
                operators.append(token)
            else:
                raise ValueError(f"Invalid token: {token}")

        # Pop any remaining operators to the output
        while operators:
            if operators[-1] == "(":
                raise ValueError("Mismatched parentheses: unexpected '('")
            output.append(operators.pop())

        return output

    def _should_pop_operator(
        self, top_precedence: int, current_precedence: int, associativity: str
    ) -> bool:
        """
        Determine whether to pop an operator from the stack.

        For left-associative operators: pop if top >= current
        For right-associative operators: pop if top > current
        """
        if associativity == "left":
            return top_precedence >= current_precedence
        else:  # right-associative
            return top_precedence > current_precedence

    def _is_number(self, token: str) -> bool:
        """Check if a token is a number."""
        # Allow negative numbers (the minus is part of the number)
        stripped = token.lstrip("-")
        return stripped.replace(".", "").isdigit()

    def _evaluate_postfix(self, postfix: list[str]) -> Decimal | None:
        """
        Evaluate a postfix (Reverse Polish Notation) expression.

        Returns:
            The result as a Decimal, or None if evaluation fails.
        """
        values: list[Decimal] = []

        for token in postfix:
            if self._is_number(token):
                # Parse the number (handles negative numbers)
                try:
                    values.append(Decimal(token))
                except Exception:
                    raise ValueError(f"Invalid number: {token}")
            elif token in self._operators:
                if len(values) < 2:
                    raise ValueError("Not enough operands for operator")

                # For binary operators, pop two values
                b = values.pop()
                a = values.pop()

                # Get the operator function
                op_info = self._operators[token]
                func = op_info[2]

                try:
                    result = func(a, b)
                    values.append(result)
                except Exception as e:
                    raise ValueError(f"Error applying operator {token}: {e}")
            else:
                raise ValueError(f"Unexpected token in postfix: {token}")

        if len(values) != 1:
            raise ValueError("Invalid expression: remaining values after evaluation")

        return values[0]