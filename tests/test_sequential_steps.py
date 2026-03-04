from autodrive.model import Car, Direction, Field
from autodrive.sim import Simulation

def test_sequential_processing_collision_due_to_order():
    sim = Simulation(Field(3, 3))
    sim.add_car(Car("B", 0, 0, Direction.E, "F"))
    sim.add_car(Car("A", 1, 0, Direction.N, "F"))

    sim.run()

    assert len(sim.collision_events) == 1
    ev = sim.collision_events[0]
    assert ev.step == 1
    assert ev.position == (1, 0)
    assert set(ev.cars) == {"A", "B"}