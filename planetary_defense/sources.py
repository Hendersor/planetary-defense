from typing import Protocol

from planetary_defense.asteroid import Asteroid


class AsteroidSource(Protocol):
    def fetch(self) -> list[Asteroid]: ...
