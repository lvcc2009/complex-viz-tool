"""
Complex function expression parser.

Parses user-input string expressions into callable complex functions
using restricted eval with a whitelist of allowed mathematical functions.
"""

import cmath
import math
from typing import Callable, Optional, Tuple


class ParseResult:
    """Result of parsing a function expression."""

    def __init__(self, func: Optional[Callable] = None, error: Optional[str] = None,
                 is_parametric: bool = False):
        self.func = func          # Callable: f(z) or f(z, c)
        self.error = error        # Error message if parsing failed
        self.is_parametric = is_parametric

    @property
    def success(self) -> bool:
        return self.func is not None and self.error is None


# --- Safe evaluation namespace ---
_SAFE_FUNCTIONS = {
    # cmath functions (handle complex numbers)
    "exp": cmath.exp,
    "log": cmath.log,
    "sin": cmath.sin,
    "cos": cmath.cos,
    "tan": cmath.tan,
    "sinh": cmath.sinh,
    "cosh": cmath.cosh,
    "tanh": cmath.tanh,
    "sqrt": cmath.sqrt,
    "phase": cmath.phase,   # argument of complex number
    "polar": cmath.polar,
    "rect": cmath.rect,
    # constants
    "pi": math.pi,
    "e": math.e,
    # Python builtins
    "abs": abs,
    "conj": lambda z: complex(z.real, -z.imag),
    "arg": cmath.phase,
    "re": lambda z: z.real,
    "im": lambda z: z.imag,
    "mod": lambda z: abs(z),
}


class FunctionParser:
    """Parse complex function expressions into callables."""

    @staticmethod
    def parse(expr: str) -> ParseResult:
        """
        Parse a complex function expression.

        Supports expressions involving complex variable 'z' and optional parameter 'c'.
        Examples: "z**2 + 1", "exp(z)", "1/z", "z**c", "sin(z) + cos(z)"

        Args:
            expr: A string expression using complex variable 'z'.

        Returns:
            ParseResult with the callable function and metadata.
        """
        if not expr or not expr.strip():
            return ParseResult(error="表达式不能为空")

        expr = expr.strip()

        # Detect parametric functions (contain 'c' as a standalone variable)
        has_c = _has_variable(expr, "c")

        # Build the function
        try:
            if has_c:
                func = _build_parametric(expr)
            else:
                func = _build_simple(expr)

            # Validate by testing with a sample value
            test_z = complex(1.0, 1.0)
            try:
                if has_c:
                    func(test_z, 1.0)
                else:
                    func(test_z)
            except (ValueError, ZeroDivisionError, OverflowError):
                # These are expected for some functions at specific points
                pass
            except Exception as e:
                return ParseResult(
                    error=f"函数验证失败 (z=1+i): {str(e)}"
                )

            return ParseResult(func=func, is_parametric=has_c)

        except SyntaxError as e:
            return ParseResult(error=f"语法错误: {str(e)}")
        except NameError as e:
            return ParseResult(error=f"未识别的变量或函数: {str(e)}")
        except Exception as e:
            return ParseResult(error=f"解析错误: {str(e)}")


def _has_variable(expr: str, var: str) -> bool:
    """Check if a variable appears as a standalone identifier in the expression."""
    import re
    # Match 'c' only when it's a whole word (not part of 'cos', 'conj', etc.)
    pattern = r'(?<![a-zA-Z])' + re.escape(var) + r'(?![a-zA-Z])'
    return bool(re.search(pattern, expr))


def _build_simple(expr: str) -> Callable[[complex], complex]:
    """Build a function f(z) from expression."""
    namespace = dict(_SAFE_FUNCTIONS)
    namespace["__builtins__"] = {}
    code = compile(f"lambda z: ({expr})", "<input>", "eval")
    return eval(code, namespace, {})


def _build_parametric(expr: str) -> Callable[[complex, float], complex]:
    """Build a parametric function f(z, c) from expression."""
    namespace = dict(_SAFE_FUNCTIONS)
    namespace["__builtins__"] = {}
    code = compile(f"lambda z, c: ({expr})", "<input>", "eval")
    return eval(code, namespace, {})
