"""Tests for the core of the simulator module: src/robo_cleaner/simulation.py.

A draft written for the learner on 2026-12-01. Edit it together with the core.

These tests need no ROS 2. They need the arm model in .menagerie/, so run
scripts/fetch_model.py once before them:
    uv run python scripts/fetch_model.py
    uv run pytest -q tests

In the ROS 2 container (repository at /src):
    python3 -m pytest -q tests

What they pin down is what the nodes rely on: the clock counts control periods, the
same commands give the same numbers, and holding the ready pose keeps the gripper
frame where scripts/check_scene.py finds it.
"""

import xml.etree.ElementTree as ET

import numpy as np
import pytest

from robo_cleaner.simulation import (
    CONTROL_PERIOD_S,
    JOINT_NAMES,
    TRACE_HEADER,
    DeskSimulation,
    default_scene,
    keyframe_command,
    load_model,
    trace_row,
)

STANDBY = (0.0, -1.74, 1.57, -1.65, 1.57, 0.0)  # ctrl of the keyframe in the scene file
READY = (0.0, -0.22, 0.32, 1.47, 0.0, 1.0)
READY_FRAME = (0.219, -0.001, 0.465)  # the "ready" line of scripts/check_scene.py
STEPS_1_S = 50  # 50 control periods of 0.02 s


@pytest.fixture(scope="module", autouse=True)
def arm_model_is_there() -> None:
    """Stop with a clear message when the arm model was not fetched yet."""
    scene = default_scene()
    named = ET.parse(scene).getroot().find("./asset/model").get("file")
    if not (scene.parent / named).is_file():
        pytest.fail(
            "the arm model is missing: run  uv run python scripts/fetch_model.py",
            pytrace=False,
        )


def hold(keyframe: str, steps: int, look: bool = False) -> list[str]:
    """Start at a keyframe, hold its command for some steps, return the trace."""
    sim = DeskSimulation(keyframe=keyframe)
    command = keyframe_command(keyframe)
    rows = [sim.trace_row()]
    for _ in range(steps):
        sim.step(command)
        if look:
            sim.gripper_frame()
        rows.append(sim.trace_row())
    return rows


def test_joint_names_follow_the_actuators_of_the_arm() -> None:
    model = load_model()
    assert tuple(model.actuator(i).name for i in range(model.nu)) == JOINT_NAMES
    assert TRACE_HEADER.split(",") == ["time_ns", *JOINT_NAMES]


def test_keyframe_command_reads_the_scene_file() -> None:
    assert keyframe_command("standby") == STANDBY
    assert keyframe_command("ready") == READY


def test_unknown_keyframe_names_the_ones_that_exist() -> None:
    with pytest.raises(ValueError, match="standby"):
        keyframe_command("no_such_pose")


def test_starts_at_the_keyframe_with_the_clock_at_zero() -> None:
    sim = DeskSimulation(keyframe="standby")
    assert sim.time_ns == 0
    assert sim.joints().position == STANDBY
    assert sim.command() == STANDBY


def test_one_step_is_one_control_period() -> None:
    sim = DeskSimulation()
    sim.step()
    assert sim.substeps == 4
    assert sim.time_ns == 20_000_000
    assert sim.data.time == pytest.approx(CONTROL_PERIOD_S)
    for _ in range(STEPS_1_S - 1):
        sim.step()
    assert sim.time_ns == 1_000_000_000  # counted, so exactly one second


def test_period_must_be_a_multiple_of_the_model_timestep() -> None:
    with pytest.raises(ValueError, match="multiple"):
        DeskSimulation(period_s=0.012)


def test_a_command_needs_six_angles() -> None:
    sim = DeskSimulation()
    with pytest.raises(ValueError, match="6"):
        sim.step([0.0, 0.0])


def test_step_without_a_command_keeps_the_last_one() -> None:
    first, second = DeskSimulation(keyframe="ready"), DeskSimulation(keyframe="ready")
    first.step(READY)
    second.step()
    assert first.trace_row() == second.trace_row()


def test_holding_ready_keeps_the_gripper_frame_within_1_mm() -> None:
    sim = DeskSimulation(keyframe="ready")
    start = sim.gripper_frame()
    for _ in range(STEPS_1_S):
        sim.step(READY)
    end = sim.gripper_frame()
    assert np.linalg.norm(start - READY_FRAME) < 0.001
    assert np.linalg.norm(end - READY_FRAME) < 0.001
    assert np.linalg.norm(end - start) < 0.001


def test_the_same_commands_give_the_same_trace() -> None:
    first_run = hold("ready", STEPS_1_S)
    second_run = hold("ready", STEPS_1_S)
    assert len(first_run) == STEPS_1_S + 1
    assert first_run == second_run


def test_reading_the_gripper_frame_does_not_change_the_run() -> None:
    watched = hold("ready", STEPS_1_S, look=True)
    unwatched = hold("ready", STEPS_1_S)
    assert watched == unwatched


def test_a_command_moves_the_arm() -> None:
    sim = DeskSimulation(keyframe="ready")
    target = (0.3, *READY[1:])
    for _ in range(STEPS_1_S):
        sim.step(target)
    assert sim.joints().position[0] == pytest.approx(0.3, abs=0.01)
    assert sim.command() == target


def test_reset_goes_back_to_the_keyframe() -> None:
    sim = DeskSimulation(keyframe="ready")
    first = sim.trace_row()
    sim.step((0.3, *READY[1:]))
    sim.reset("ready")
    assert sim.trace_row() == first


def test_a_trace_row_keeps_every_digit() -> None:
    angles = (0.1, -1.0 / 3.0, 2.0**0.5, 1e-17, 0.0, 1.0)
    fields = trace_row(40_000_000, angles).split(",")
    assert fields[0] == "40000000"
    assert tuple(float(text) for text in fields[1:]) == angles
