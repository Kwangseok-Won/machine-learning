"""Compare the outputs of run_all.sh and run_setting.sh with the verified ones in R/en/slam12/outputs (the learner's PC).

usage: python compare.py <scratch folder with A, B and, if they were run, C and D> [<folder to copy the differing outputs into>]

Prints one line per script: the first 12 hex digits of the SHA-256 of the PC's text and of the text of every setting, and
the settings that print the PC's text; then the SHA-256 of the drive log of period 12. With a second argument, the
outputs that differ from the PC's are copied there as <setting>/<name>.txt.
"""

import hashlib
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PC = HERE.parent.parent.parent / "en" / "slam12" / "outputs"
# The drive log that the class version and the English version wrote on the PC (R/en/slam12/README.md, "주행 기록").
# NumPy writes an .npz with fixed time stamps, so equal arrays give equal bytes on one operating system. Python notes the
# system in the file, so the PC's file never has the SHA-256 of a file written on Linux: npz_as_windows.py allows for that.
PC_DRIVE_LOG = "c6e863a3d5cb1db3838dbab17d494ab098a484206a8e103beaa55d50694ca1d3"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def main() -> None:
    scratch = Path(sys.argv[1])
    keep = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    settings = [name for name in "ABCD" if (scratch / name).is_dir()]
    names = sorted(p.stem for p in (scratch / settings[0]).glob("*.txt"))
    counts = dict.fromkeys(settings, 0)
    print(f"{'script':22} | {'PC':12} | " + " | ".join(f"{name:12}" for name in settings) + " | same text as the PC")
    for name in names:
        pc = PC / f"{name}.txt"
        same = []
        for setting in settings:
            text = scratch / setting / f"{name}.txt"
            if text.read_bytes() == pc.read_bytes():
                same.append(setting)
                counts[setting] += 1
            elif keep is not None:
                (keep / setting).mkdir(parents=True, exist_ok=True)
                shutil.copyfile(text, keep / setting / f"{name}.txt")
        digests = " | ".join(digest(scratch / setting / f"{name}.txt") for setting in settings)
        print(f"{name:22} | {digest(pc)} | {digests} | {' '.join(same) or 'none'}")
    print(f"{len(names)} scripts. The PC's text in " + ", ".join(f"{name}: {counts[name]}" for name in settings))
    print(f"drive_log.npz of make_drive_log.py, SHA-256: PC {PC_DRIVE_LOG[:12]} (R/en/slam12/README.md)", end="")
    for setting in settings:
        record = scratch / setting / "drive_log.npz.sha256"
        print(f", {setting} {record.read_text().strip()[:12] if record.exists() else 'not run'}", end="")
    print()


if __name__ == "__main__":
    main()
