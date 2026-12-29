"""Move one joint from rest to rest with a jerk limit, and see how far a springy tool still swings after the stop."""
import math

DISTANCE, V_MAX, A_MAX = 2.0, 1.0, 2.0          # rad, rad/s, rad/s^2
ARM, FREQUENCY, DAMPING = 0.7, 3.0, 0.02        # tip radius (m), natural frequency (Hz) and damping ratio of the tool
DT = 0.0005                                     # s


def phases(distance, v_max, a_max, j_max):
    """(time to change the acceleration, time at full acceleration, time at full speed)."""
    if j_max == math.inf:
        speed = min(v_max, math.sqrt(a_max * distance))
        return 0.0, speed / a_max, distance / speed - speed / a_max
    ramp = min(a_max / j_max, math.sqrt(v_max / j_max), (distance / (2 * j_max)) ** (1 / 3))
    peak = j_max * ramp                         # the acceleration that is reached
    # the speed that is reached: speed * (speed / peak + ramp) = distance when there is no time at full speed
    speed = min(v_max, (-ramp + math.sqrt(ramp * ramp + 4 * distance / peak)) * peak / 2)
    return ramp, max(0.0, speed / peak - ramp), max(0.0, distance / speed - speed / peak - ramp)


def acceleration(t, ramp, hold, cruise, peak):
    """Acceleration of the joint at time t: up, hold, down, zero, and the mirror image to stop."""
    half = 2 * ramp + hold
    if t > half + cruise:
        t, peak = t - half - cruise, -peak
    if t >= half:
        return 0.0
    if t < ramp:
        return peak * t / ramp
    if t > ramp + hold:
        return peak * (half - t) / ramp
    return peak


def swing_after_stop(ramp, hold, cruise, peak):
    """Largest distance (mm) between the tool and the place where the joint has stopped."""
    omega = 2 * math.pi * FREQUENCY
    total = 2 * (2 * ramp + hold) + cruise
    bend = bend_rate = largest = 0.0            # angle of the tool relative to the joint
    for i in range(int((total + 1.0) / DT)):
        pull = -acceleration(i * DT, ramp, hold, cruise, peak)
        bend_rate += (pull - omega**2 * bend - 2 * DAMPING * omega * bend_rate) * DT
        bend += bend_rate * DT
        if i * DT > total:
            largest = max(largest, abs(bend))
    return largest * ARM * 1000


if __name__ == "__main__":
    print(f"{DISTANCE} rad, at most {V_MAX} rad/s and {A_MAX} rad/s^2")
    print("jerk limit (rad/s^3)  time (s)  swing after the stop (mm)")
    for j_max in (math.inf, 20.0, 10.0, 5.0):
        ramp, hold, cruise = phases(DISTANCE, V_MAX, A_MAX, j_max)
        peak = A_MAX if j_max == math.inf else j_max * ramp
        total = 2 * (2 * ramp + hold) + cruise
        name = "none" if j_max == math.inf else f"{j_max:.0f}"
        print(f"{name:>20} {total:9.3f} {swing_after_stop(ramp, hold, cruise, peak):26.2f}")
