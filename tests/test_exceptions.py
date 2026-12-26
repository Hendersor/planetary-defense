from planetary_defense.exceptions import GameError, InsufficientBudgetError


def test_insufficient_budget_is_a_game_error() -> None:
    assert isinstance(InsufficientBudgetError(needed=300, available=250), GameError)


def test_insufficient_budget_keeps_its_numbers_and_message() -> None:
    error = InsufficientBudgetError(needed=300, available=250)

    assert error.needed == 300
    assert error.available == 250
    assert str(error) == "Not enough budget: 300 needed, 250 available"
