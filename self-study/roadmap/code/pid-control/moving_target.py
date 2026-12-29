import math

J, MGL, DAMPING, PERIOD = 0.2515, 4.9295, 0.02, 0.01   # the pendulum of this chapter, 100 Hz
KP, KD, GOAL, MOVE_TIME = 30, 5.7, math.radians(60), 1.0

def ramp(t):
    return (GOAL * t / MOVE_TIME, GOAL / MOVE_TIME, 0.0) if t < MOVE_TIME else (GOAL, 0.0, 0.0)

def minimum_jerk(t):
    s = min(t / MOVE_TIME, 1.0)
    return (GOAL * (10 * s**3 - 15 * s**4 + 6 * s**5),
            GOAL * 30 * s**2 * (1 - s)**2 / MOVE_TIME,
            GOAL * 60 * s * (1 - s) * (1 - 2 * s) / MOVE_TIME**2)

def follow(target, gravity, velocity, acceleration):
    angle = speed = previous = last_torque = worst = jump = 0.0
    for tick in range(300):
        goal, goal_speed, goal_acceleration = target(tick * PERIOD)
        torque = KP * (goal - angle) - KD * (angle - previous) / PERIOD
        torque += gravity * MGL * math.sin(goal)
        torque += velocity * KD * goal_speed + acceleration * J * goal_acceleration
        worst = max(worst, abs(goal - angle))
        jump = max(jump, abs(torque - last_torque))    # the largest change from one tick to the next
        previous, last_torque = angle, torque
        for _ in range(10):
            speed += (torque - MGL * math.sin(angle) - DAMPING * speed) / J * 0.001
            angle += speed * 0.001
    return math.degrees(worst), math.degrees(goal - angle), jump

terms = [("PD", 0, 0, 0), ("+ gravity", 1, 0, 0), ("+ target speed", 1, 1, 0),
         ("+ target acceleration", 1, 1, 1)]
for target in (ramp, minimum_jerk):
    print(target.__name__)
    for name, *used in terms:
        worst, end, jump = follow(target, *used)
        print(f"  {name:22} furthest behind {worst:5.2f}  end {abs(end):4.2f} deg",
              f" torque jump {jump:4.2f} N·m")
