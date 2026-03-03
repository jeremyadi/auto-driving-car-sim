from autodrive.model import Car, Direction, Field
from autodrive.sim import Simulation


def test_forward_ignored_when_out_of_bounds():
    sim = Simulation(Field(10, 10))
    sim.add_car(Car("A", 0, 0, Direction.S, "F"))
    sim.run()
    a = sim.cars[0]
    assert (a.x, a.y, a.direction.value) == (0, 0, "S")
    assert sim.collision_events == []