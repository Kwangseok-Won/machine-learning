"""Write the UART waveform figure of the 9-byte packet (content/add/fig-uart-wave.html of the chapter-7 page).

The figure is computed from the UART bit rule, as the 11-23 deck's appendix A2 says it was: every byte goes as a
start bit (0), its 8 data bits from the least significant one, and a stop bit (1); at 1,000,000 bps one bit lasts
1 us and one byte 10 us. One row per byte.
"""
import sys

PACKET = bytes.fromhex("ffff0105032a54096f")
ROLES = ["머리", "머리", "ID 1", "길이 5", "명령 WRITE", "주소 42", "2388 아랫자리", "2388 윗자리", "체크섬"]
X0, CELL, TOP, ROW = 116, 35, 26, 46
HIGH, LOW = 8, 26          # waveform levels inside a row (offsets from the row top)


def bits_of(byte: int) -> list:
    return [0] + [(byte >> i) & 1 for i in range(8)] + [1]


def row_path(top: int, bits: list) -> str:
    level = lambda b: top + (HIGH if b else LOW)   # noqa: E731
    x = X0 - 10
    y = level(1)                                   # the line rests high (idle or the previous stop bit)
    parts = [f"M{x} {y}"]
    for i, b in enumerate(bits):
        bx = X0 + i * CELL
        ny = level(b)
        if ny != y:
            parts.append(f"H{bx} V{ny}")
            y = ny
        parts.append(f"H{bx + CELL}")
    return " ".join(parts)


def main(out_path: str) -> None:
    height = TOP + ROW * len(PACKET) + 4
    bottom = TOP + ROW * len(PACKET)
    lines = []
    lines.append('<figure class="sfig wave" id="uart-wave">')
    label = ("9바이트 패킷 ff ff 01 05 03 2a 54 09 6f를 1,000,000bps UART로 보낼 때 선 위의 신호. 바이트마다 한 줄이고, "
             "한 칸이 1μs입니다. 바이트마다 시작 비트 0, 데이터 8비트(가장 낮은 비트부터), 정지 비트 1이 지나갑니다. "
             + " ".join(f"{b:02x}의 비트는 {''.join(str(x) for x in bits_of(b))}입니다." for b in PACKET))
    lines.append(f'  <svg viewBox="0 0 480 {height}" role="img" aria-label="{label}">')
    lines.append(f'    <rect class="cell-start" x="{X0}" y="{TOP}" width="{CELL}" height="{bottom - TOP}"/>')
    lines.append(f'    <rect class="cell-stop" x="{X0 + 9 * CELL}" y="{TOP}" width="{CELL}" height="{bottom - TOP}"/>')
    for i in range(11):
        x = X0 + i * CELL
        lines.append(f'    <line class="grid" x1="{x}" y1="{TOP}" x2="{x}" y2="{bottom}"/>')
    for r in range(1, len(PACKET)):
        y = TOP + r * ROW
        lines.append(f'    <line class="grid" x1="8" y1="{y}" x2="{X0 + 10 * CELL}" y2="{y}"/>')
    lines.append('    <text class="t2" x="8" y="17">바이트, 시간</text>')
    heads = ["시작"] + [str(i) for i in range(8)] + ["정지"]
    for i, h in enumerate(heads):
        cls = "tag mid" if i in (0, 9) else "t2 mid"
        lines.append(f'    <text class="{cls}" x="{X0 + i * CELL + CELL // 2}" y="17">{h}</text>')
    for r, (byte, role) in enumerate(zip(PACKET, ROLES, strict=True)):
        top = TOP + r * ROW
        bits = bits_of(byte)
        lines.append(f'    <text class="num mono" x="8" y="{top + 18}">{byte:02x}</text>'
                     f'<text class="t2" x="34" y="{top + 18}">{r * 10}~{r * 10 + 10}μs</text>')
        lines.append(f'    <text class="t2" x="8" y="{top + 37}">{role}</text>')
        lines.append(f'    <path class="wave" d="{row_path(top, bits)}"/>')
        for i, b in enumerate(bits):
            lines.append(f'    <text class="bit mid" x="{X0 + i * CELL + CELL // 2}" y="{top + 41}">{b}</text>')
    lines.append("  </svg>")
    lines.append("  <figcaption>21차시 들어가며의 9바이트 <code>ff ff 01 05 03 2a 54 09 6f</code>를 1,000,000bps UART로 보낼 때 "
                 "90μs 동안 선 위를 지나가는 신호입니다. 바이트마다 한 줄이고 한 칸이 1μs라서, 한 줄이 10μs입니다. "
                 "왼쪽 띠가 시작 비트(0), 오른쪽 띠가 정지 비트(1)이고, 그 사이의 0~7은 데이터 비트의 자리입니다. "
                 "가장 낮은 비트(0번)가 먼저 나가므로 <code>2a</code>(0010 1010)는 0, 1, 0, 1, 0, 1, 0, 0 순서로 지나갑니다. "
                 "선은 쉴 때 1(높음)에 머물고, 시작 비트에서 0으로 내려가 바이트의 시작을 알립니다. "
                 "11-23판 부록 A2(80쪽)의 그림을 같은 규칙으로 다시 그렸습니다. 교안의 그림도 이 그림도 비트 규칙으로 계산한 모양입니다. "
                 "교안은 실제 선을 로직 분석기(logic analyzer)나 오실로스코프(oscilloscope)로 재면 이 모양이 보인다고 적었습니다.</figcaption>")
    lines.append("</figure>")
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print(f"wrote {out_path}: height {height}, {len(PACKET)} rows")


if __name__ == "__main__":
    main(sys.argv[1])
