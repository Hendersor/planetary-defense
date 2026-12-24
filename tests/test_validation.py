import pytest

from planetary_defense.validation import require_non_negative, require_positive


def test_positive_value_passes() -> None:
    require_positive("Speed", 0.1)


@pytest.mark.parametrize("value", [0, -3.5])
def test_zero_or_negative_is_not_positive(value: float) -> None:
    with pytest.raises(ValueError, match=f"Speed must be positive, got {value}"):
        require_positive("Speed", value)


@pytest.mark.parametrize("value", [0, 12.5])
def test_zero_or_positive_is_non_negative(value: float) -> None:
    require_non_negative("Cost", value)


def test_negative_value_is_rejected() -> None:
    with pytest.raises(ValueError, match="Cost cannot be negative, got -1"):
        require_non_negative("Cost", -1)
