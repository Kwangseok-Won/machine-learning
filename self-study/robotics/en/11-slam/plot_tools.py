# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c11/%EA%B7%B8%EB%A6%BC%EB%8F%84%EA%B5%AC.py
"""Chapter 11 plot tools: draw the room's floor plan on a matplotlib axes."""
import matplotlib.patches as patches
import matplotlib.pyplot as plt
import mujoco

plt.rcParams["axes.unicode_minus"] = False


def draw_room(ax, model: mujoco.MjModel, color: str = "0.75") -> None:
    """Draw the room's walls, island, pillars and boxes as seen from above (the robot body is left out)."""
    robot = model.body("robot").id
    for g in range(model.ngeom):
        geom_type, size, (x, y, _) = model.geom_type[g], model.geom_size[g], model.geom_pos[g]
        if model.geom_bodyid[g] == robot:
            continue
        if geom_type == mujoco.mjtGeom.mjGEOM_BOX:
            ax.add_patch(patches.Rectangle((x - size[0], y - size[1]), 2 * size[0], 2 * size[1], color=color, lw=0))
        elif geom_type == mujoco.mjtGeom.mjGEOM_CYLINDER:
            ax.add_patch(patches.Circle((x, y), size[0], color=color, lw=0))
    ax.set_xlim(-0.5, 10.5)
    ax.set_ylim(-0.5, 8.5)
    ax.set_aspect("equal")
