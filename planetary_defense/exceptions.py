class GameError(Exception):
    pass


class InsufficientBudgetError(GameError):
    def __init__(self, needed: int, available: int) -> None:
        super().__init__(f"Not enough budget: {needed} needed, {available} available")
        self.needed = needed
        self.available = available


class InvalidChoiceError(GameError):
    def __init__(self, choice: str) -> None:
        super().__init__(f"Invalid choice: {choice!r}")
        self.choice = choice


class SourceUnavailableError(GameError):
    pass


class SaveFileError(GameError):
    pass
