# How to run
```bash
python -m venv .venv
.venv/Scripts/activate
pip install pytest
pytest -q
python -c "from autodrive.cli import run_cli; run_cli()"
```

# Tests (pytest)
1) test_forward_ignored_when_out_of_bounds (tests/test_boundaries.py)
- Verifies that an F command that would move the car outside the field is ignored and the car does not move.

2) test_rotation_and_forward (tests/test_movement.py)
- Verifies that L/R rotations and F movements produce the expected final position/direction for the single-car example:
  A at (1,2) facing N with commands FFRFFFFRRL ends at (5,4) facing S.

3) test_sequential_processing_collision_due_to_order (tests/test_sequential_steps.py)
- Verifies that cars are processed sequentially within each step and that execution order can affect collision outcomes.

4) test_prompt_scenario_collision (tests/test_collisions.py)
- Verifies the multi-car prompt scenario where cars A and B collide at (5,4) at step 7.
- Ensures collision event is recorded and both cars are marked collided.

5) test_third_car_collides_with_crash_site
- Verifies that once a collision happens, the collision cell remains occupied, and a third car that later tries to enter that cell also collides.

# Assumptions
1) Coordinate system / boundaries
- The field is width x height with valid coordinates:
  x in [0, width-1], y in [0, height-1].
- If a forward move (F) would take a car out of bounds, that command is ignored and the car remains in place.

2) Commands
- Only three commands are supported: L, R, F.
- Commands are processed one per “global step” per car (if the car still has commands remaining).

3) Sequential execution for multiple cars
- For each step k, cars are processed sequentially in the order they were added:
  step k: Car 1 executes command k (if any), then Car 2 executes command k (if any), etc.
- If a car runs out of commands, it stays put for remaining steps.

4) Collision rules
- A collision occurs when a car successfully moves forward into a grid cell that is already occupied by another car.
- When a collision occurs, all cars occupying that cell (including the mover) are marked as collided.
- Collided cars stop processing further commands and remain at the collision position (the cell stays occupied, i.e., a crash site blocks later cars).
- Rotations (L/R) do not cause collisions by themselves.

5) Input constraints
- Car names must be unique.
- Initial car positions must be within bounds.
- No two cars can be placed on the same initial grid cell.

6) Output determinism
- The simulation results are deterministic because execution order is fixed (order added).

7) Multiple-car collisions
- If multiple cars enter/occupy the same cell over time, each car’s report shows its first collision event.

# Areas to improve
- Explicitly define collision edge-cases (swap/crossing) in requirements.
- Add option to choose car processing order (currently “order added”).
- Add persistence (save/load scenarios).
- Add richer CLI validation (retry prompts, nicer formatting).
- Add a “max steps” safety limit / guardrails for extremely long command strings.
