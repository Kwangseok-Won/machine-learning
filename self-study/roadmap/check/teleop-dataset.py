"""Every number of the lesson teleop-dataset computed again, and the disputed statements by a second way.

    python check/teleop-dataset.py                  standard library only; last line OK, or the values that differ
    python check/teleop-dataset.py --data <folder>  also the numbers taken from the dataset lerobot/svla_so101_pickplace,
                                                    from its own files. Needs pyarrow and numpy. <folder> holds the files
                                                    data/chunk-000/file-000.parquet and meta/episodes/chunk-000/file-000.parquet
                                                    of https://huggingface.co/datasets/lerobot/svla_so101_pickplace

The values named "written" are those of our text. Numbers taken from papers, documentation and LeRobot's code are not
computed here: check/teleop-dataset.md names the place of each.
"""
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from statistics import median

FIGURES = Path(__file__).resolve().parent.parent / "figures" / "teleop-dataset"
SVG = "{http://www.w3.org/2000/svg}"
failed: list[str] = []


def expect(what: str, value: float, want: float, tolerance: float = 1e-9) -> None:
    good = abs(value - want) <= tolerance
    print(f"{'ok ' if good else 'BAD'} {what}: {value:.6g} (written {want:g})")
    if not good:
        failed.append(what)


def section(name: str) -> None:
    print(f"\n[{name}]")


def shapes(name: str, tag: str) -> list[ET.Element]:
    return list(ET.parse(FIGURES / f"{name}.svg").iter(SVG + tag))


# ------------------------------------------------------------------ keys, arcs, degrees
section("입력 장치")
per_degree = 2 * math.pi * 300 / 360
expect("a key, 5 mm 30 times a second", 5 * 30, 150)
expect("circumference at 300 mm", 2 * math.pi * 300, 1885, 0.5)
expect("millimetres per degree at 300 mm", per_degree, 5.236, 5e-4)
expect("5 mm in degrees", 5 / per_degree, 0.95, 0.005)
expect("3 seconds of the key", 5 * 30 * 3, 450)
expect("first joint after 450 mm straight to the side from 300 mm ahead", math.degrees(math.atan2(450, 300)), 56, 0.5)
expect("first joint after 450 mm on the circle", math.degrees(450 / 300), 86, 0.5)
steps = [math.degrees(math.atan2(5 * (k + 1), 300) - math.atan2(5 * k, 300)) for k in range(90)]        # second way: key by key
expect("the same, key by key", sum(steps), 56, 0.5)
expect("a later key turns the joint less", float(steps[-1] < steps[0]), 1)
expect("the gripper holds the block from 170/30 s", 170 / 30, 5.7, 0.05)
expect("the gripper holds the block to 210/30 s", 210 / 30, 7.0)

# ------------------------------------------------------------------ frames, timestamps, the loop
section("프레임과 루프")
expect("milliseconds between frames at 30 fps", 1000 / 30, 33.3, 0.05)
expect("timestamp of frame 57", 57 / 30, 1.9)
expect("check question: frames in 8 s at 20 fps", 8 * 20, 160)
expect("check question: timestamp of frame 30", 30 / 20, 1.5)
expect("class: 60,222 steps in 250 episodes, seconds each", 60222 / 250 * 0.02, 4.82, 0.005)
expect("class: the loss on new episodes against the mixed validation", 0.028 / 0.008, 3.5)
expect("4 frames in milliseconds", 4 * 1000 / 30, 133, 0.5)
expect("4.14 of a range of 200, percent", 4.14 / 200 * 100, 2, 0.1)
expect("0.26 of a range of 200, percent", 0.26 / 200 * 100, 0.13)
durations = [1000 / 30, 50, 1000 / 30, 50]
real = [sum(durations[:k]) for k in range(5)]
late = [r - k * 1000 / 30 for k, r in enumerate(real)]
for k, (r, gap) in enumerate(zip((0, 33.3, 83.3, 116.7, 166.7), (0, 0, 16.7, 16.7, 33.3), strict=True)):
    expect(f"frame {k}: real time", real[k], r, 0.05)
    expect(f"frame {k}: behind the timestamp", late[k], gap, 0.05)
expect("5 ms steps in a frame of 30 fps", 1000 / 30 / 5, 6.67, 0.005)
expect("300 frames as written, seconds", 300 / 30, 10)
expect("300 frames of 6 steps, milliseconds", 300 * 6 * 5, 9000)
expect("steps in a frame of 25 fps", 1000 / 25 / 5, 8)
expect("steps in a frame of 40 fps", 1000 / 40 / 5, 5)
expect("the class: 2 ms steps in 20 ms", 20 / 2, 10)

# ------------------------------------------------------------------ sensors with other rates
section("시각 맞추기")
photos = [k * 1000 / 30 for k in range(5)]
nearest = [min(range(0, 140, 10), key=lambda t, p=p: abs(t - p)) for p in photos]
expect("joint values nearest to the photos: the figure's pairs", sum(a != b for a, b in zip(nearest, (0, 30, 70, 100, 130), strict=True)), 0)
gaps = [min(abs(t * 10 - k * 1000 / 29.97) for t in range(int(k * 100 / 29.97) - 1, int(k * 100 / 29.97) + 3)) for k in range(30000)]   # two clocks that drift
expect("the nearest joint value is never more than 5 ms away", float(max(gaps) <= 5), 1)
expect("and nearly 5 ms at worst", max(gaps), 5, 0.01)
expect("mean age of the newest photo", sum((i + 0.5) / 1000 * 1000 / 30 for i in range(1000)) / 1000, 17, 0.5)
for ms, degrees, mm in ((1000 / 60, 1, 5), (1000 / 30, 2, 10), (100, 6, 31)):
    expect(f"{ms:.1f} ms at 60 degrees per second, degrees", 0.06 * ms, degrees, 0.01)
    expect(f"{ms:.1f} ms, millimetres at 300 mm", 0.06 * ms * per_degree, mm, 0.5)
expect("a camera of 60 fps, milliseconds between photos", 1000 / 60, 16.7, 0.05)


def closing_error(record_delay: float, run_delay: float, speed: float = 60.0) -> float:
    """The hand turns at `speed` degrees per second towards the block at 0. The demonstration closes the gripper at 0.
    The policy learns the distance that the photo shows then, and closes when the photo shows it. Degrees it is short."""
    learned = speed * record_delay                                          # the photo is record_delay seconds old
    dt, t = 1e-5, -1.0
    while -speed * (t - run_delay) > learned:                                # distance in the photo at time t of the run
        t += dt
    return -speed * t                                                       # distance left when the gripper closes


for record, run, want in ((0.1, 0.1, 0.0), (0.1, 0.0, 31.4), (0.1, 0.05, 15.7), (0.0, 0.1, -31.4)):
    expect(f"delay {record * 1000:.0f} ms in the record, {run * 1000:.0f} ms in the run: short by (mm)", closing_error(record, run) * per_degree, want, 0.05)
expect("UMI: 105 of 120, percent", 105 / 120 * 100, 87.5)
expect("UMI without latency matching: 69 of 120, percent", 69 / 120 * 100, 57.5)

# ------------------------------------------------------------------ units, files, statistics
section("형식과 통계")
expect("a radian in degrees", 360 / (2 * 3.14), 57.3, 0.05)
expect("bytes of a photo", 480 * 640 * 3, 921600)
expect("11,939 photos in units of 10^8 bytes", 11939 * 921600 / 1e8, 110, 0.5)
expect("video of the camera above, times smaller", 11939 * 921600 / 40124489, 270, 5)
expect("video of the camera at the side, times smaller", 11939 * 921600 / 45541633, 240, 5)
expect("keyframe interval 2 against 30, first 900 frames again with libsvtav1, preset 12, crf 30: above", 3182485 / 1093937, 3, 0.6)
expect("the same, at the side", 3786472 / 1053568, 3, 0.6)
expect("episode 0 in seconds", 303 / 30, 10.1)
expect("row of frame 57 of episode 1", 303 + 57, 360)
expect("second of frame 57 of episode 1", 10.1 + 57 / 30, 12.0)
expect("episode 1 ends at row", 303 + 266 - 1, 568)
expect("episode 1 ends at second", (303 + 266) / 30, 18.97, 0.005)
expect("check question: row", 240 + 10, 250)
expect("check question: second", 240 / 30 + 10 / 30, 8.33, 0.005)


def scaled(x: float, low: float, high: float) -> float:
    return 2 * (x - low) / (high - low) - 1


for x, want in ((0, -1), (16.5, 0), (33.0, 1)):
    expect(f"MIN_MAX of the gripper at {x}", scaled(x, 0, 33.0), want)
expect("MIN_MAX of shoulder_pan at 0", scaled(0, -93.5, 88.0), 0.03, 0.005)
expect("MEAN_STD of shoulder_pan at 0", (0 - 8.0) / 44.6, -0.18, 0.005)

# ------------------------------------------------------------------ what a policy makes of mixed demonstrations
section("섞인 시연")


def best(values: list[float], power: int) -> float:
    """The one output with the least mean of |output - value| ** power, by search over a grid of 0.001."""
    low, high = min(values), max(values)
    grid = [low + (high - low) * i / 6000 for i in range(6001)]
    return min(grid, key=lambda g: sum(abs(g - v) ** power for v in values))


hover = [1.0] * 14 + [0.0] * 90
expect("hesitation: frames", len(hover), 104)
expect("hesitation: the mean", sum(hover) / 104, 0.13, 0.005)
expect("hesitation: least squares by search", best(hover, 2), 14 / 104, 5e-4)
expect("hesitation: least absolute error by search", best(hover, 1), 0)
expect("hesitation: less than a seventh of 1 cm", float(sum(hover) / 104 < 1 / 7), 1)
expect("hesitation: stops cut to 3 frames", 14 / (14 + 9), 0.61, 0.005)
expect("check question: the mean", 16 * 1 / (16 + 24), 0.4)
height = [2.0] * 45 + [6.0] * 5
expect("5 failures: the mean", sum(height) / 50, 2.4)
expect("5 failures: least squares by search", best(height, 2), 2.4, 1e-3)
expect("5 failures: least absolute error by search", best(height, 1), 2.0)
expect("5 failures: the median", median(height), 2.0)
expect("10 failures: the mean", (40 * 2 + 10 * 6) / 50, 2.8)
expect("two ways to grasp: the mean", (25 * 0 + 25 * 90) / 50, 45)
expect("250 of each: the mean", (250 * 0 + 250 * 90) / 500, 45)
expect("combinations of conditions", 5 * 2 * 2, 20)
expect("ten demonstrations of each", 20 * 10, 200)
rates = {"A": 9, "B": 8, "C": 10, "D": 7, "E": 3}
expect("success over all places, percent", sum(rates.values()) / 50 * 100, 74)
expect("check question: percent", (8 + 6 + 9 + 1) / 40 * 100, 60)
bars = [float(r.get("height")) for r in shapes("success-by-position", "rect")[1:]]
expect("the bars of the figure draw the table", max(abs(b / 160 * 10 - n) for b, n in zip(bars, rates.values(), strict=True)), 0, 1e-9)
heights = {float(r.get("height")) for r in shapes("hesitation", "rect")[1:]}
expect("the bars of the hesitation figure", min(heights) / max(heights), 14 / 90, 1e-3)

# ------------------------------------------------------------------ replay
section("재생")


def replay_gap(absolute: bool, frames: int = 30, start: float = 3.0, share: float = 0.25) -> list[float]:
    """Joint angle of the replay minus that of the record, for an arm that starts `start` degrees off. Every frame the arm
    covers a quarter of the way to its target, so that it trails a steady motion by 4 frames, as the arm of the dataset does.
    absolute: the recorded targets are sent. Otherwise the recorded changes are added to the command before."""
    target = [min(60.0, 2.0 * k) for k in range(frames + 1)]
    recorded, replayed, command, gaps = 0.0, start, start, []
    for k in range(frames + 1):
        gaps.append(replayed - recorded)
        recorded += share * (target[k] - recorded)
        command = target[k] if absolute else command + target[k] - (target[k - 1] if k else 0.0)
        replayed += share * (command - replayed)
    return gaps


targets, changes = replay_gap(True), replay_gap(False)
expect("start of the replay, degrees off", targets[0], 3)
expect("targets sent again: after 10 frames", targets[10], 0.2, 0.05)
expect("targets sent again: 3 degrees times 0.75 per frame", max(abs(g - 3 * 0.75 ** k) for k, g in enumerate(targets)), 0, 1e-9)
expect("changes sent again: after 30 frames", changes[30], 3)
arm = 0.0
for k in range(200):
    seen = arm                                                              # the observation of frame k, read before its action is sent
    arm += 0.25 * (k - arm)
expect("this arm shows the action of a steady motion (frames later)", 199 - seen, 4, 1e-6)
lines = [p.get("points").split() for p in shapes("replay-compare", "polyline")]
drawn = [[(214 - float(p.split(",")[1])) / 42 for p in line] for line in lines]
expect("the dashed line of the figure", max(abs(a - b) for a, b in zip(drawn[0], changes, strict=True)), 0, 0.002)
expect("the solid line of the figure", max(abs(a - b) for a, b in zip(drawn[1], targets, strict=True)), 0, 0.002)


# ------------------------------------------------------------------ the dataset itself
def dataset(folder: Path) -> None:
    import numpy as np
    import pyarrow.parquet as pq
    section("데이터셋")
    table = pq.read_table(folder / "data" / "chunk-000" / "file-000.parquet")
    episodes = pq.read_table(folder / "meta" / "episodes" / "chunk-000" / "file-000.parquet").to_pydict()
    action, state = (np.array(table[name].to_pylist()) for name in ("action", "observation.state"))
    episode, frame, stamp = (np.array(table[name]) for name in ("episode_index", "frame_index", "timestamp"))
    parts = [episode == i for i in range(50)]
    expect("rows", len(action), 11939)
    expect("episodes", len(episodes["length"]), 50)
    expect("shortest episode", min(episodes["length"]), 183)
    expect("longest episode", max(episodes["length"]), 306)
    expect("timestamps are frame / 30", float(np.abs(stamp - frame / 30).max()), 0, 1e-6)
    expect("episode 1 starts at row", episodes["dataset_from_index"][1], 303)
    expect("episode 1 ends before row", episodes["dataset_to_index"][1], 569)
    up = "videos/observation.images.up/"
    expect("episode 1 starts at second", episodes[up + "from_timestamp"][1], 10.1, 1e-6)
    expect("episode 1 ends at second", episodes[up + "to_timestamp"][1], 18.97, 0.005)

    def lag(joint: int, frames: int) -> float:
        return float(np.concatenate([np.abs(action[p][:p.sum() - frames, joint] - state[p][frames:, joint]) for p in parts]).mean())
    for frames, want in enumerate((4.14, 3.13, 2.12, 1.09, 0.26, 1.20, 2.24)):
        expect(f"shoulder_pan: action against the state {frames} frames later", lag(0, frames), want, 0.005)
    for joint in range(6):
        expect(f"joint {joint}: the frame with the least difference", min(range(9), key=lambda n, j=joint: lag(j, n)), 4)
    hold = (episode == 0) & (frame >= 170) & (frame <= 210)
    expect("gripper action while it holds the block", float(action[hold][:, 5].mean()), 1, 0.2)
    expect("gripper state while it holds the block", float(state[hold][:, 5].mean()), 7.0, 0.05)
    first = episode == 0
    expect("shoulder_lift: action of frame 105 against the state of frame 109", float(action[first][105, 1] - state[first][109, 1]), 0, 0.1)
    expect("shoulder_lift: least action", float(action[:, 1].min()), -100, 1e-6)
    expect("elbow_flex: greatest action", float(action[:, 2].max()), 100, 1e-6)
    expect("gripper: greatest action", float(action[:, 5].max()), 33.0, 0.005)
    for value, want in ((action[:, 0].min(), -93.5), (action[:, 0].max(), 88.0), (action[:, 0].mean(), 8.0), (action[:, 0].std(), 44.6)):
        expect("shoulder_pan: statistics of the action", float(value), want, 0.05)
    still = [np.flatnonzero(np.abs(np.diff(action[p], axis=0)).max(1) > 0.5) for p in parts]
    head, tail = [m[0] for m in still], [p.sum() - 1 - m[-1] for p, m in zip(parts, still, strict=True)]
    expect("still frames at the start, mean", float(np.mean(head)), 25, 0.5)
    expect("still frames at the end, mean", float(np.mean(tail)), 25, 1)
    expect("still frames, share of all", float(sum(head) + sum(tail)) / 11939, 0.2, 0.02)
    change = np.concatenate([np.abs(np.diff(state[p], axis=0)).max(1) for p in parts])
    expect("largest joint change between neighbours is under 1 percent of the range in more than half of the pairs", float(np.median(change) / 200 < 0.01), 1)
    thirds = [[], [], []]
    for p in parts:
        gap = np.abs(action[p][:-4, 1] - state[p][4:, 1])
        for i in range(3):
            thirds[i].append(gap[len(gap) * i // 3:len(gap) * (i + 1) // 3])
    for name, third, want in zip(("first", "middle", "last"), thirds, (0.70, 1.22, 0.74), strict=True):
        expect(f"shoulder_lift: action against the state 4 frames later, {name} third", float(np.concatenate(third).mean()), want, 0.005)
    curves = [np.array([[float(v) for v in xy.split(",")] for xy in p.get("points").split()]) for p in shapes("state-lag", "polyline")]
    for name, curve, values in (("action", curves[0], action), ("state", curves[1], state)):
        got = values[first][88:88 + len(curve), 1]
        expect(f"the curve of the figure draws the {name}", float(np.abs((40 - curve[:, 1]) / 2 - got).max()), 0, 0.06)


labels = " ".join(t.text or "" for t in shapes("episode-index", "text"))
expect("the figure of the files names the rows", float(bool(re.search(r"303~568", labels))), 1)
if "--data" in sys.argv:
    dataset(Path(sys.argv[sys.argv.index("--data") + 1]))

print()
print("OK" if not failed else "differs: " + "; ".join(failed))
sys.exit(1 if failed else 0)
