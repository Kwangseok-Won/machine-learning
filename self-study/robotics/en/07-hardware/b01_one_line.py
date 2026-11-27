# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c07/b01_one_line.py
import numpy as np

# In a simulation this is one line: data.ctrl[0] = np.deg2rad(30)
angle_rad = np.deg2rad(30)

# For a real servo: turn the angle into the servo's ticks (one turn = 4096 ticks, center = 2047)
ticks = round(2047 + angle_rad * 4096 / (2 * np.pi))
# Write 'servo 1, put this value in slot 42 (goal position)' as bytes
body = bytes([1, 5, 0x03, 42]) + ticks.to_bytes(2, "little")
packet = b"\xff\xff" + body + bytes([~sum(body) & 0xFF])

print("Ticks:", ticks)
print("Bytes going out on the wire:", packet.hex(" "), f"({len(packet)} bytes)")
