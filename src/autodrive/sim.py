from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from autodrive.model import Car, Field


@dataclass(frozen=True)
class CollisionEvent:
    step: int
    position: Tuple[int, int]
    cars: Tuple[str, ...]  # names


class Simulation:
    """
    Runs cars sequentially step-by-step.
    At each step, each car processes at most one command (if available).
    Collided cars stop moving and stop processing commands.
    """

    def __init__(self, field: Field):
        self.field = field
        self.cars: List[Car] = []
        self._car_index: Dict[str, int] = {}
        self.collision_events: List[CollisionEvent] = []

    def add_car(self, car: Car) -> None:
        if car.name in self._car_index:
            raise ValueError(f"Duplicate car name: {car.name}")
        if not self.field.in_bounds(car.x, car.y):
            raise ValueError("Car position out of bounds")
        self._car_index[car.name] = len(self.cars)
        self.cars.append(car)

    def _occupancy(self) -> Dict[Tuple[int, int], List[Car]]:
        occ: Dict[Tuple[int, int], List[Car]] = {}
        for c in self.cars:
            if c.collided:
                continue
            occ.setdefault(c.pos(), []).append(c)
        return occ

    def run(self) -> None:
        # max command length across all cars
        max_len = max((len(c.commands) for c in self.cars), default=0)

        for step in range(1, max_len + 1):
            for car in self.cars:
                if car.collided:
                    continue

                if step - 1 >= len(car.commands):
                    continue  # no command this step

                cmd = car.commands[step - 1]

                if cmd == "L":
                    car.rotate_left()
                    continue
                if cmd == "R":
                    car.rotate_right()
                    continue
                if cmd != "F":
                    raise ValueError(f"Invalid command in run(): {cmd}")

                # Move forward if possible
                dx, dy = car.direction.forward_delta()
                nx, ny = car.x + dx, car.y + dy

                if not self.field.in_bounds(nx, ny):
                    # ignore command
                    continue

                # perform the move
                car.x, car.y = nx, ny

                # collision check AFTER move
                occ = self._occupancy()
                cell = (nx, ny)
                if cell in occ and len(occ[cell]) >= 2:
                    # all cars in this cell collide (including the mover)
                    collided_names = tuple(sorted(c.name for c in occ[cell]))
                    for c in occ[cell]:
                        c.collided = True
                    self.collision_events.append(
                        CollisionEvent(step=step, position=cell, cars=collided_names)
                    )

    def results_summary(self) -> List[str]:
        """
        Human-readable results similar to prompt:
        - A, (5,4) S
        - A, collides with B at (5,4) at step 7
        """
        lines: List[str] = []
        # Create a lookup for first collision event per car (if any)
        first_collision: Dict[str, CollisionEvent] = {}
        for ev in self.collision_events:
            for name in ev.cars:
                first_collision.setdefault(name, ev)

        for c in self.cars:
            if c.name in first_collision:
                ev = first_collision[c.name]
                others = [n for n in ev.cars if n != c.name]
                # spec examples show pairwise, but we support multi-collisions too
                if len(others) == 1:
                    lines.append(
                        f"- {c.name}, collides with {others[0]} at ({ev.position[0]},{ev.position[1]}) at step {ev.step}"
                    )
                else:
                    lines.append(
                        f"- {c.name}, collides with {', '.join(others)} at ({ev.position[0]},{ev.position[1]}) at step {ev.step}"
                    )
            else:
                lines.append(f"- {c.name}, ({c.x},{c.y}) {c.direction.value}")
        return lines