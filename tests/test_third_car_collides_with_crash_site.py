from autodrive.model import Car, Direction, Field
from autodrive.sim import Simulation

def test_third_car_collides_with_crash_site():
    sim = Simulation(Field(5, 1))
    # Step 1: A moves into (1,0)
    sim.add_car(Car("A", 0, 0, Direction.E, "F"))
    # Step 1: B moves into (1,0) -> collides with A at step 1
    sim.add_car(Car("B", 2, 0, Direction.W, "F"))
    # Step 1: C moves into (1,0) as well -> must collide too (same step, after A and B)
    sim.add_car(Car("C", 4, 0, Direction.W, "FFF"))

    sim.run()

    a = next(c for c in sim.cars if c.name == "A")
    b = next(c for c in sim.cars if c.name == "B")
    c = next(c for c in sim.cars if c.name == "C")

    assert a.collided and b.collided and c.collided