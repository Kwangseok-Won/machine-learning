# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c10/b12_smoothing.py
import matplotlib.pyplot as plt
import numpy as np

from skeleton_tools import INDEX
from wave_data import FPS, TIMES, true_keypoints

plt.rcParams["axes.unicode_minus"] = False

rng = np.random.default_rng(0)
truths = {name: true_keypoints()[:, INDEX[name], 1] for name in ["left_wrist", "right_wrist"]}    # side-to-side (y) position (m)
measured = {name: value + rng.normal(0, 0.015, len(value)) for name, value in truths.items()}  # 1.5 cm jitter


def moving_average(values: np.ndarray, window: int) -> np.ndarray:
    """Mean of the latest 'window' values received so far. Values still to come are not used."""
    return np.array([values[max(0, k - window + 1):k + 1].mean() for k in range(len(values))])


def low_pass(values: np.ndarray, alpha: float) -> np.ndarray:
    """First-order low-pass filter: move only the fraction alpha of the way toward the new value."""
    result = [values[0]]
    for value in values[1:]:
        result.append(result[-1] + alpha * (value - result[-1]))
    return np.array(result)


def rms_mm(filtered: np.ndarray, truth: np.ndarray) -> float:
    return float(np.sqrt(np.mean((filtered - truth) ** 2)) * 1000)


def lag_ms(filtered: np.ndarray, truth: np.ndarray) -> float:
    """How many frames later the filtered values match the truth best."""
    shift = min(range(8), key=lambda k: np.mean((filtered[k:] - truth[:len(truth) - k]) ** 2))
    return shift * 1000 / FPS


filters = {"unfiltered": lambda x: x,
           "moving average window 3": lambda x: moving_average(x, 3), "moving average window 9": lambda x: moving_average(x, 9),
           "low-pass alpha 0.5": lambda x: low_pass(x, 0.5), "low-pass alpha 0.15": lambda x: low_pass(x, 0.15)}
print("RMS error (mm): still left wrist / waving right wrist, lag measured on the waving hand")
for name, filt in filters.items():
    left, right = (filt(measured[k]) for k in ["left_wrist", "right_wrist"])
    print(f"  {rms_mm(left, truths['left_wrist']):5.1f} / {rms_mm(right, truths['right_wrist']):5.1f}, "
          f"lag {lag_ms(right, truths['right_wrist']):5.1f}ms  {name}")

fig, axes = plt.subplots(1, 2, figsize=(8, 3.3))
first_2s = TIMES < 2
for ax, name in zip(axes, ["left_wrist", "right_wrist"]):
    ax.plot(TIMES[first_2s], measured[name][first_2s], ".", color="lightgray", label="measured")
    ax.plot(TIMES[first_2s], truths[name][first_2s], "k-", linewidth=2, label="truth")
    ax.plot(TIMES[first_2s], moving_average(measured[name], 9)[first_2s], label="moving average (window 9)")
    ax.plot(TIMES[first_2s], low_pass(measured[name], 0.5)[first_2s], label="low-pass (alpha 0.5)")
    ax.set(title=f"{name} ({'still' if name == 'left_wrist' else 'waving'})", xlabel="time (s)")
axes[0].set_ylabel("side-to-side position y (m)")
fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=4, fontsize=8)
fig.tight_layout(rect=(0, 0.08, 1, 1))
fig.savefig("smoothing.png", dpi=200)
print("Saved: smoothing.png")
