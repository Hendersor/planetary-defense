import math


def require_finite(label: str, value: float) -> None:
    if not math.isfinite(value):
        raise ValueError(f"{label} must be a finite number, got {value}")


def require_positive(label: str, value: float) -> None:
    require_finite(label, value)
    if value <= 0:
        raise ValueError(f"{label} must be positive, got {value}")


def require_non_negative(label: str, value: float) -> None:
    require_finite(label, value)
    if value < 0:
        raise ValueError(f"{label} cannot be negative, got {value}")
