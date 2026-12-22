"""SHA-256 of an .npz file as it is, and as Python on Windows would have written the same arrays.

usage: python npz_as_windows.py <file.npz> [...]

NumPy writes an .npz with fixed time stamps, but Python's zipfile notes the operating system in the central directory
(create_system: 3 on Linux, 0 on Windows). So equal arrays give files that differ in one byte per array.
"""

import hashlib
import sys
import zipfile
from pathlib import Path

PC = "c6e863a3d5cb1db3838dbab17d494ab098a484206a8e103beaa55d50694ca1d3"        # R/en/slam12/README.md, the PC's drive log


def with_windows_mark(data: bytearray, n_members: int) -> bytes:
    position = data.rindex(b"PK\x05\x06")                                       # end of central directory
    position = int.from_bytes(data[position + 16:position + 20], "little")      # start of the central directory
    for _ in range(n_members):
        assert data[position:position + 4] == b"PK\x01\x02" and data[position + 5] == 3
        data[position + 5] = 0
        lengths = [int.from_bytes(data[position + k:position + k + 2], "little") for k in (28, 30, 32)]
        position += 46 + sum(lengths)
    return bytes(data)


for name in sys.argv[1:]:
    raw = Path(name).read_bytes()
    with zipfile.ZipFile(name) as archive:
        members = len(archive.infolist())
    marked = hashlib.sha256(with_windows_mark(bytearray(raw), members)).hexdigest()
    print(f"{name}: {hashlib.sha256(raw).hexdigest()[:12]}, with the mark of Windows {marked[:12]}"
          + (" = the PC's file" if marked == PC else ""))
print(f"the PC's file: {PC[:12]}")
