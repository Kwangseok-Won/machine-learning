# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/%EA%B7%B8%EB%A6%BC%EB%8F%84%EA%B5%AC.py (the same file as chapter 4's and chapter 12's; this rewrite is ../04-mujoco-basics/frame_tools.py line for line)
"""Chapter 4: a tool that lays several rendered frames side by side in one figure."""
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["axes.unicode_minus"] = False


def frame_grid(frames: list[np.ndarray], titles: list[str], filename: str, cols: int = 3) -> None:
    """Arrange several images in a rows x cols grid and save it to a file."""
    rows = (len(frames) + cols - 1) // cols
    height, width = frames[0].shape[:2]
    fig, axes = plt.subplots(rows, cols, figsize=(2.6 * cols, 2.6 * rows * height / width + 0.3 * rows))
    for ax, frame, title in zip(np.ravel(axes), frames, titles):
        ax.imshow(frame)
        ax.set_title(title, fontsize=10)
    for ax in np.ravel(axes):
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(filename, dpi=200)
    plt.close(fig)
