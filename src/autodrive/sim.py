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
        if any((c.x, c.y) == (car.x, car.y) for c in self.cars):
            raise ValueError("Another car already occupies that position")

        self._car_index[car.name] = len(self.cars)
        self.cars.append(car)

    def _occupancy(self) -> Dict[Tuple[int, int], List[Car]]:
        occ: Dict[Tuple[int, int], List[Car]] = {}
        for c in self.cars:
            occ.setdefault(c.pos(), []).append(c)  # include collided cars
        return occ

    def run(self) -> None:
        # max command length across all cars
        max_len = max((len(c.commands) for c in self.cars), default=0)

        for step in range(1, max_len + 1):
            for car in self.cars:
                if car.collided:
                    continue
                
                # no command this step
                if step - 1 >= len(car.commands):
                    continue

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

                # before move, build occupancy (includes collided cars)
                occ_before = self._occupancy()

                target = (nx, ny)

                # If target is occupied by ANY car, moving into it causes collision
                if target in occ_before and len(occ_before[target]) >= 1:
                    # Move into target (optional: keep mover at target or revert; spec implies they collide at that location)
                    car.x, car.y = nx, ny

                    # Everyone in the target cell + mover collide
                    involved = occ_before[target] + [car]

                    # Deduplicate in case car was already counted (unlikely here)
                    involved_unique = {c.name: c for c in involved}.values()

                    collided_names = tuple(sorted(c.name for c in involved_unique))
                    for c in involved_unique:
                        c.collided = True

                    self.collision_events.append(
                        CollisionEvent(step=step, position=target, cars=collided_names)
                    )
                    continue

                # Otherwise, cell is empty -> move succeeds
                car.x, car.y = nx, ny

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