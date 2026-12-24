def require_positive(label: str, value: float) -> None:
    if value <= 0:
        raise ValueError(f"{label} must be positive, got {value}")


def require_non_negative(label: str, value: float) -> None:
    if value < 0:
        raise ValueError(f"{label} cannot be negative, got {value}")
