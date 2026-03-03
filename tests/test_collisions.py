from autodrive.model import Car, Direction, Field
from autodrive.sim import Simulation


def test_prompt_scenario_collision():
    sim = Simulation(Field(10, 10))
    sim.add_car(Car("A", 1, 2, Direction.N, "FFRFFFFRRL"))
    sim.add_car(Car("B", 7, 8, Direction.W, "FFLFFFFFFF"))
    sim.run()

    # Expected collision at (5,4) at step 7 based on prompt narrative
    assert len(sim.collision_events) >= 1
    first = sim.collision_events[0]
    assert first.step == 7
    assert first.position == (5, 4)
    assert first.cars == ("A", "B")

    # both should be marked collided
    a = next(c for c in sim.cars if c.name == "A")
    b = next(c for c in sim.cars if c.name == "B")
    assert a.collided and b.collided