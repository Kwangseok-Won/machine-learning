"""Compare the outputs of run_all.sh with the verified outputs of R/en/slam12/outputs (made on the learner's PC).

usage: python compare.py <scratch folder of run_all.sh> [<folder to copy the differing outputs into>]

Prints one line per script: whether run A and run B print the same text as the PC, and the first 12 hex digits of
the SHA-256 of each text; then the SHA-256 of the drive log of period 12. With a second argument, the outputs that
differ from the PC's are copied there as A/<name>.txt and B/<name>.txt.
"""

import hashlib
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PC = HERE.parent.parent.parent / "en" / "slam12" / "outputs"
# The drive log that the class version and the English version wrote on the PC (R/en/slam12/README.md, "주행 기록").
# NumPy writes an .npz with fixed time stamps, so equal arrays give equal bytes.
PC_DRIVE_LOG = "c6e863a3d5cb1db3838dbab17d494ab098a484206a8e103beaa55d50694ca1d3"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def main() -> None:
    scratch = Path(sys.argv[1])
    keep = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    names = sorted(p.stem for p in (scratch / "A").glob("*.txt"))
    counts = {"A": 0, "B": 0}
    print(f"{'script':22} | {'PC':12} | {'A':12} | {'B':12} | A vs PC | B vs PC | A vs B")
    for name in names:
        pc = PC / f"{name}.txt"
        texts = {cfg: scratch / cfg / f"{name}.txt" for cfg in ("A", "B")}
        same = {cfg: texts[cfg].read_bytes() == pc.read_bytes() for cfg in texts}
        a_is_b = texts["A"].read_bytes() == texts["B"].read_bytes()
        for cfg, text in texts.items():
            counts[cfg] += same[cfg]
            if keep is not None and not same[cfg]:
                (keep / cfg).mkdir(parents=True, exist_ok=True)
                shutil.copyfile(text, keep / cfg / f"{name}.txt")
        print(f"{name:22} | {digest(pc)} | {digest(texts['A'])} | {digest(texts['B'])} | "
              f"{'same' if same['A'] else 'DIFFERS':7} | {'same' if same['B'] else 'DIFFERS':7} | "
              f"{'same' if a_is_b else 'DIFFERS'}")
    print(f"{len(names)} scripts: A prints the PC's text for {counts['A']}, B for {counts['B']}")
    print(f"drive_log.npz of make_drive_log.py, SHA-256: PC {PC_DRIVE_LOG[:12]} (R/en/slam12/README.md)", end="")
    for cfg in ("A", "B"):
        record = scratch / cfg / "drive_log.npz.sha256"
        print(f", {cfg} {record.read_text().strip()[:12] if record.exists() else 'not run'}", end="")
    print()


if __name__ == "__main__":
    main()
