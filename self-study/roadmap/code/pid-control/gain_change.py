import math

J, MGL, DAMPING, PERIOD = 0.2515, 4.9295, 0.02, 0.01   # the pendulum of this chapter, 100 Hz
KP, KD, TARGET = 30, 5.7, math.radians(60)

def run(keep_product):
    angle = speed = stored = 0.0
    previous, highest = 0.0, 0.0
    for tick in range(800):
        ki = 30 if tick < 400 else 60                  # the gain is doubled after 4 s
        error = TARGET - angle
        stored += (ki if keep_product else 1) * error * PERIOD
        i_term = stored if keep_product else ki * stored
        if tick in (399, 400):
            print(f"  {tick * PERIOD:.2f} s  ki {ki}  I term {i_term:.2f} N·m")
        torque = KP * error + i_term - KD * (angle - previous) / PERIOD
        previous = angle
        for _ in range(10):                            # the torque is held for ten steps of 1 ms
            speed += (torque - MGL * math.sin(angle) - DAMPING * speed) / J * 0.001
            angle += speed * 0.001
        if tick >= 400:
            highest = max(highest, angle)
    print(f"  highest angle after the change: {math.degrees(highest):.1f} deg")

print("sum of the error, multiplied by ki at the end")
run(keep_product=False)
print("sum of ki times the error")
run(keep_product=True)
