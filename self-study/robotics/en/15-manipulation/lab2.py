# English rewrite of the course repository file src/15-manipulation/lab2.py (instructor lab file, commit cf7741d; not in the textbook repository)
"""Answer to the lab of session 2: grip a 0.5 kg box with several forces, lift it 6.5 cm and find the boundary.

Run it in the chapter folder with `uv run python lab2.py`. It ends in about 1 second.
It uses the bench's default settings (cone="elliptic" impratio="10").
"""
from gripper_test_scene import lift, make_bench, run_for

MASS, FRICTION = 0.5, 1.0                   # rubber pads μ = 1.0 (the larger of box 0.5 and pad 1.0)
MIN_FORCE = MASS * 9.81 / (2 * FRICTION)    # 2μN ≥ mg → N ≥ mg / 2μ
print(f"minimum grip force from the formula: {MIN_FORCE:.3f} N, with safety factor 2: {2 * MIN_FORCE:.3f} N")


def try_lift(grip_force: float) -> float:
    """Grip, lift 6.5 cm, and return how far the box slid down inside the fingers (mm).

    Args:
        grip_force: forcerange (N).

    Returns:
        The slip distance (mm). 65 mm means that the box stayed on the table.
    """
    model, data = make_bench(grip_force=grip_force, box_mass=MASS)
    data.ctrl[model.actuator("grip").id] = 0.0
    run_for(model, data, 0.5)
    start_gap = data.site("tcp").xpos[2] - data.body("box").xpos[2]   # TCP height minus box height right after gripping
    lift(model, data, 0.065)
    return (data.site("tcp").xpos[2] - data.body("box").xpos[2] - start_gap) * 1000


for force in [2.0, 2.4, 2.6, 3.0, 5.0]:
    print(f"grip force {force:.1f} N ({force / MIN_FORCE:.2f} times) -> slip {try_lift(force):5.1f} mm")
