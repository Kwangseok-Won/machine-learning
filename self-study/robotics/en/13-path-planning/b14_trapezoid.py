# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/b14_trapezoid.py
import matplotlib.pyplot as plt
import numpy as np

from time_parameterization import trapezoidal_profile

plt.rcParams["axes.unicode_minus"] = False

V_MAX, A_MAX = 1.0, 2.0                       # rad/s, rad/s²
fig, (top, bottom) = plt.subplots(2, 1, figsize=(6.5, 4.6), sharex=True)
for distance, color in [(2.0, "tab:blue"), (0.3, "tab:orange")]:
    total_time, distance_at = trapezoidal_profile(distance, V_MAX, A_MAX)
    t = np.linspace(0, total_time, 2001)
    s = distance_at(t)
    v = np.gradient(s, t)
    a = np.gradient(v, t)
    print(f"Distance {distance} rad: {total_time:.3f} s, top speed {v.max():.3f} rad/s, largest acceleration {np.abs(a).max():.2f} rad/s²")
    top.plot(t, s, color=color, label=f"{distance} rad")
    bottom.plot(t, v, color=color)
top.set_ylabel("Distance covered (rad)")
top.legend(fontsize=8)
bottom.axhline(V_MAX, color="gray", linestyle=":")
bottom.set_ylabel("Velocity (rad/s)")
bottom.set_xlabel("Time (s)")
fig.tight_layout()
fig.savefig("trapezoid.png", dpi=200)
print("Saved: trapezoid.png")
