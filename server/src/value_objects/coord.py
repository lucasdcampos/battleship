from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


@dataclass
class Vector:
    x_vector: int
    y_vector: int

    def __mul__(self, d: int) -> Vector:
        return Vector(self.x_vector * d, self.y_vector * d)

    def __rmul__(self, d: int) -> Vector:
        return self.__mul__(d)


class ShipFacingDirection(Enum):
    HORIZONTAL = Vector(1, 0)
    VERTICAL = Vector(0, 1)


@dataclass(frozen=True)
class Coord:
    x: int
    y: int

    def __add__(self, other) -> Coord:
        if isinstance(other, Vector):
            return Coord(self.x + other.x_vector, self.y + other.y_vector)
        raise NotImplementedError

    def __str__(self) -> str:
        return str((self.x, self.y))

    def distance(self, other: Coord) -> int:
        return abs(self.x - other.x) + abs(self.y - other.y)
