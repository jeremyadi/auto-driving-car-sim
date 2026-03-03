from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
from typing import Tuple


class Direction(str, Enum):
    N = "N"
    E = "E"
    S = "S"
    W = "W"

    def left(self) -> "Direction":
        return {
            Direction.N: Direction.W,
            Direction.W: Direction.S,
            Direction.S: Direction.E,
            Direction.E: Direction.N,
        }[self]

    def right(self) -> "Direction":
        return {
            Direction.N: Direction.E,
            Direction.E: Direction.S,
            Direction.S: Direction.W,
            Direction.W: Direction.N,
        }[self]

    def forward_delta(self) -> Tuple[int, int]:
        return {
            Direction.N: (0, 1),
            Direction.E: (1, 0),
            Direction.S: (0, -1),
            Direction.W: (-1, 0),
        }[self]


@dataclass(frozen=True)
class Field:
    width: int
    height: int

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.width and 0 <= y < self.height


@dataclass
class Car:
    name: str
    x: int
    y: int
    direction: Direction
    commands: str
    collided: bool = False

    def pos(self) -> Tuple[int, int]:
        return (self.x, self.y)

    def rotate_left(self) -> None:
        self.direction = self.direction.left()

    def rotate_right(self) -> None:
        self.direction = self.direction.right()