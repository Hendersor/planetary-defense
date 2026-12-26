class GameError(Exception):
    pass


class InsufficientBudgetError(GameError):
    def __init__(self, needed: int, available: int) -> None:
        super().__init__(f"Not enough budget: {needed} needed, {available} available")
        self.needed = needed
        self.available = available
