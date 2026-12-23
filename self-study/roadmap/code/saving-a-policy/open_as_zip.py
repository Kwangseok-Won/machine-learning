"""The same file opened with Python's zipfile module: PyTorch is not needed for this."""
import os
import zipfile

print("swingup_policy.pt:", f"{os.path.getsize('swingup_policy.pt'):,} bytes")
with zipfile.ZipFile("swingup_policy.pt") as archive:
    for entry in archive.infolist():
        packed = "stored" if entry.compress_type == zipfile.ZIP_STORED else "compressed"
        print(f"  {entry.filename:41s} {entry.file_size:7,d} bytes  {packed}")
    root = archive.namelist()[0].split("/")[0]
    for note in ("byteorder", "version"):
        print(note + ":", archive.read(f"{root}/{note}").decode().strip())
