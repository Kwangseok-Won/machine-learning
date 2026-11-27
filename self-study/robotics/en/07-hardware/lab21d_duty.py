# English rewrite of the course repository file src/07-hardware/lab21d_duty.py (instructor lab file, untracked in the course repository, file time 2026-11-23; not in the textbook repository)
"""Session 21, more to try: add 0.9 to the duty list."""
import numpy as np

# DC motor + motor driver: switch 12V on and off very fast and set the strength by the 'fraction of time on (duty)'
supply = 12.0                   # V
pwm_frequency = 20_000          # Hz. 20kHz is a common choice because people cannot hear it
speed_constant = 25.0           # 25rad/s per volt (example)
time_constant = 0.05            # 0.05 s, the same as the DC motor of section 1.3 in chapter 1
dt = 1 / pwm_frequency / 20     # imitate each pulse with 20 slices

for duty in [0.25, 0.5, 0.75, 0.9]:
    speed, history = 0.0, []
    for k in range(round(0.3 / dt)):             # for 0.3 s
        on = (k % 20) < duty * 20                # is this slice in the 'on' part of the pulse
        voltage = supply if on else 0.0
        speed += (speed_constant * voltage - speed) * dt / time_constant
        history.append(speed)
    tail = np.array(history[-2000:])             # the last 0.005 s
    print(f"Duty {duty:.0%}: mean voltage {duty * supply:4.1f}V -> speed {tail.mean():6.1f}rad/s "
          f"(ripple {np.ptp(tail):.2f}rad/s)")
