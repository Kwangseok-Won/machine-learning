# English rewrite of the course repository file src/07-hardware/lab21b_wire.py (instructor lab file, untracked in the course repository, file time 2026-11-23; not in the textbook repository)
"""Session 21 hands-on run 2: switch to a thicker wire and lower wire_resistance to 0.05 ohm."""
# Ohm's law: the voltage across a wire = current x the wire's resistance
adapter_voltage = 5.0
wire_resistance = 0.05             # resistance of a thin, long wire, there and back (ohm, example)
computer_min_voltage = 4.75        # say the computer switches off and on again below this (example)

for current in [0.5, 2.0, 6.0, 12.0]:
    end_voltage = adapter_voltage - current * wire_resistance
    status = "[O]" if end_voltage >= computer_min_voltage else "[X] computer reboots"
    print(f"Current {current:4.1f}A -> voltage left at the end {end_voltage:.2f}V {status}")
