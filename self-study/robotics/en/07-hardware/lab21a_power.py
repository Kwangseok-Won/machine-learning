# English rewrite of the course repository file src/07-hardware/lab21a_power.py (instructor lab file, untracked in the course repository, file time 2026-11-23; not in the textbook repository)
"""Session 21 hands-on run 1: add 6.0A to the adapter list of b02_power.py."""
# Power (W) = voltage (V) x current (A)
voltage = 5.0                      # voltage of the servo power adapter (V)

# The currents below are examples for practice. Check the real values in the servo's datasheet
idle_current = 0.15                # one servo moving lightly (A)
stall_current = 2.0                # one servo blocked and holding hard (stall, A)
servo_count = 6

print(f"Normal: {servo_count * idle_current:.1f}A, {voltage * servo_count * idle_current:.1f}W")
print(f"All stalled: {servo_count * stall_current:.1f}A, {voltage * servo_count * stall_current:.0f}W")

for adapter_current in [2.0, 4.0, 6.0, 10.0]:
    servos_held = int(adapter_current // stall_current)
    print(f"{adapter_current:4.1f}A adapter: servos it can hold even when they stall together: {servos_held}")

# How long does it run on a battery: capacity (mAh) / mean current (mA)
capacity_mah = 2200
mean_current_ma = 1500             # say this is the mean while the arm keeps moving without a rest
print(f"{capacity_mah}mAh battery: about {capacity_mah / mean_current_ma * 60:.0f} min")
