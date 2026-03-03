from autodrive.model import Car, Direction, Field
from autodrive.sim import Simulation


def test_rotation_and_forward():
    sim = Simulation(Field(10, 10))
    sim.add_car(Car("A", 1, 2, Direction.N, "FFRFFFFRRL"))
    sim.run()
    a = sim.cars[0]
    assert (a.x, a.y, a.direction.value) == (5, 4, "S")