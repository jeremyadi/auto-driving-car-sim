from __future__ import annotations
from typing import Optional

from autodrive.model import Car, Direction, Field
from autodrive.sim import Simulation


def _read_int_pair(prompt: str) -> tuple[int, int]:
    while True:
        raw = input(prompt).strip()
        try:
            x_str, y_str = raw.split()
            x, y = int(x_str), int(y_str)
            if x <= 0 or y <= 0:
                print("Width and height must be positive integers.")
                continue
            return x, y
        except Exception:
            print("Invalid input. Please enter in 'x y' format.")


def _read_direction(d: str) -> Optional[Direction]:
    try:
        return Direction(d.upper())
    except Exception:
        return None


def run_cli() -> None:
    while True:
        print("Welcome to Auto Driving Car Simulation!\n")
        w, h = _read_int_pair("Please enter the width and height of the simulation field in x y format:\n")
        field = Field(width=w, height=h)
        sim = Simulation(field)
        print(f"\nYou have created a field of {w} x {h}.\n")

        while True:
            print("Please choose from the following options:\n")
            print("[1] Add a car to field\n")
            print("[2] Run simulation\n")
            choice = input().strip()

            if choice == "1":
                name = input("\nPlease enter the name of the car:\n").strip()
                if not name:
                    print("Car name cannot be empty.\n")
                    continue

                if any(c.name == name for c in sim.cars):
                    print(f"Car name '{name}' already exists. Please choose a unique name.\n")
                    continue

                pos_raw = input(f"\nPlease enter initial position of car {name} in x y Direction format:\n").strip()
                try:
                    x_str, y_str, d_str = pos_raw.split()
                    x, y = int(x_str), int(y_str)
                except Exception:
                    print("Invalid input. Please enter in 'x y D' format (e.g. '1 2 N').\n")
                    continue

                direction = _read_direction(d_str)
                if direction is None:
                    print("Invalid direction. Only N, S, E, W allowed.\n")
                    continue

                if not field.in_bounds(x, y):
                    print(
                        f"Invalid position ({x},{y}). Must be within "
                        f"x=[0..{field.width-1}], y=[0..{field.height-1}].\n"
                    )
                    continue

                commands = input(f"\nPlease enter the commands for car {name}:\n").strip().upper()
                if any(c not in ("L", "R", "F") for c in commands):
                    print("Invalid commands. Only L, R, F are allowed.\n")
                    continue

                try:
                    sim.add_car(Car(name=name, x=x, y=y, direction=direction, commands=commands))
                except Exception as e:
                    print(f"Unable to add car: {e}\n")
                    continue

                print("\nYour current list of cars are:\n")
                for c in sim.cars:
                    print(f"- {c.name}, ({c.x},{c.y}) {c.direction.value}, {c.commands}")
                print()

            elif choice == "2":
                print("\nYour current list of cars are:\n")
                for c in sim.cars:
                    print(f"- {c.name}, ({c.x},{c.y}) {c.direction.value}, {c.commands}")
                print("\nRunning simulation...\n")
                sim.run()
                print("After simulation, the result is:\n")
                for line in sim.results_summary():
                    print(line)
                print("\nPlease choose from the following options:\n")
                print("[1] Start over\n")
                print("[2] Exit\n")
                end_choice = input().strip()
                if end_choice == "1":
                    print()
                    break
                print("\nThank you for running the simulation. Goodbye!")
                return
            else:
                print("\nInvalid option. Please choose 1 or 2.\n")