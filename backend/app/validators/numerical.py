import re
from decimal import Decimal, InvalidOperation


NUMBER = r"\d[\d,]*(?:\.\d+)?"


def calculate(a, b, p):
    try:
        a, b, p = (
            Decimal(str(x).replace(",", ""))
            for x in (a, b, p)
        )

        if b == 0:
            return "fail", "Division by zero.", {}

        actual = a / b * 100
        difference = abs(actual - p)
        ok = difference <= Decimal("0.05")

        return (
            "pass" if ok else "fail",
            f"Calculated {actual:.4g}% versus reported {p}%.",
            {
                "numerator": str(a),
                "denominator": str(b),
                "calculated": str(actual),
                "reported": str(p),
                "difference": str(difference),
                "suggested_correction": f"{actual:.4g}%"
            }
        )

    except (InvalidOperation, ValueError):
        return "error", "Invalid numerical values.", {}


def check(text):
    pattern = (
        rf"({NUMBER})\s*(?:out of|/)\s*"
        rf"({NUMBER})[^.!?\n%]{{0,100}}?"
        rf"({NUMBER})\s*%"
    )

    match = re.search(pattern, text, re.I)

    if match:
        return calculate(*match.groups())

    return (
        "not_applicable",
        "No supported explicit ratio found.",
        {}
    )