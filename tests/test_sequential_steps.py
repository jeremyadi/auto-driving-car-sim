from autodrive.model import Car, Direction, Field
from autodrive.sim import Simulation


def test_sequential_processing_same_step():
    # A moves first into (1,0), then B attempts to move into (1,0) in same step -> collision at step 1
    sim = Simulation(Field(3, 3))
    sim.add_car(Car("A", 0, 0, Direction.E, "F"))
    sim.add_car(Car("B", 2, 0, Direction.W, "F"))
    sim.run()

    assert len(sim.collision_events) == 1
    ev = sim.collision_events[0]
    assert ev.step == 1
    assert ev.position == (1, 0)
    assert ev.cars == ("A", "B")