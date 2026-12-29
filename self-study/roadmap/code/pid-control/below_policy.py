import math

J, MGL, DAMPING, STEP = 0.2515, 4.9295, 0.02, 0.001    # the pendulum of this chapter, 1000 Hz
KP, KD, GOAL, POLICY_HZ = 30, 5.7, math.radians(60), 30

def policy(n):
    """The n-th target that the policy sends: 60 degrees in one second along a minimum-jerk curve."""
    s = min(n / POLICY_HZ, 1.0)
    return GOAL * (10 * s**3 - 15 * s**4 + 6 * s**5)

def follow(joined, derivative_of_error):
    angle = speed = old_angle = old_goal = last_torque = jump = 0.0
    for tick in range(2000):
        n, rest = divmod(tick * POLICY_HZ, 1000)       # 33 or 34 ticks for one target
        goal = policy(n)
        if joined:                                     # a line from the last target to the new one
            goal = policy(n - 1) + (goal - policy(n - 1)) * rest / 1000 if n else 0.0
        rate = ((goal - old_goal) if derivative_of_error else 0.0) - (angle - old_angle)
        torque = KP * (goal - angle) + KD * rate / STEP + MGL * math.sin(goal)
        jump = max(jump, abs(torque - last_torque))
        old_angle, old_goal, last_torque = angle, goal, torque
        speed += (torque - MGL * math.sin(angle) - DAMPING * speed) / J * STEP
        angle += speed * STEP
    return jump

largest = max(policy(n + 1) - policy(n) for n in range(POLICY_HZ))
print(f"largest stair between two targets: {math.degrees(largest):.2f} deg")
cases = [("stairs, derivative of the error", 0, 1), ("stairs, derivative of the angle", 0, 0),
         ("lines,  derivative of the error", 1, 1), ("lines,  derivative of the angle", 1, 0)]
for name, joined, of_error in cases:
    print(f"{name}: torque jump {follow(joined, of_error):6.2f} N·m")
