"""The simulator node: wraps the core class DeskSimulation in ROS 2.

A draft written for the learner on 2026-12-01. Edit it.

It runs only inside the ROS 2 container, built by ros2/build_ws.sh. The core it
calls (src/robo_cleaner/simulation.py) holds every calculation, so this file only
receives messages, calls the core and publishes. The pattern is the simulator node
of the course's point robot (chapter 5, section 5.11).

Publishes   /clock          rosgraph_msgs/msg/Clock       the simulated time
            joint_states    sensor_msgs/msg/JointState    six joints, stamped with it
Subscribes  joint_command   sensor_msgs/msg/JointState    six target angles (rad)

Lockstep (the default): the node publishes joint_states with stamp t and waits. A
joint_command that carries the same stamp t makes it advance one control period and
publish /clock and the next joint_states. A command with another stamp is dropped.
When nothing arrived for 0.5 s of wall time it publishes the current state again.

free_run:=true (step 2 of the design): no command is taken. A wall clock timer
advances the simulation, holding the pose of the start keyframe.

Parameters
    scene       scene file. Empty: scenes/desk_v0.xml of the repository
    period      control period in s (0.02)
    keyframe    where the simulation starts (standby)
    steps       stop after this many control periods. 0: run until Ctrl+C
    free_run    see above (false)
    start_wait  wall time in s to wait before the first message, so that a recorder
                or a late node can attach first (0.0)
    record      file for the trace: one line per control period. Empty: none
"""

import time
from pathlib import Path

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.time import Time
from rosgraph_msgs.msg import Clock
from sensor_msgs.msg import JointState

from robo_cleaner.simulation import (
    CONTROL_PERIOD_S,
    JOINT_NAMES,
    TRACE_HEADER,
    DeskSimulation,
)

ANNOUNCE_AGAIN_S = 0.5  # wall time without a step before the state is sent again


class Simulator(Node):
    def __init__(self) -> None:
        super().__init__("simulator")
        scene = self.declare_parameter("scene", "").value
        period = self.declare_parameter("period", CONTROL_PERIOD_S).value
        keyframe = self.declare_parameter("keyframe", "standby").value
        self.steps = self.declare_parameter("steps", 0).value
        self.free_run = self.declare_parameter("free_run", False).value
        self.start_wait = self.declare_parameter("start_wait", 0.0).value
        self.record = self.declare_parameter("record", "").value

        self.sim = DeskSimulation(Path(scene) if scene else None, keyframe, period)
        self.rows = [TRACE_HEADER, self.sim.trace_row()]  # grows only with record
        self.created = time.monotonic()
        self.tick_seen = 0
        self.dropped = 0
        self.done = False

        self.clock_publisher = self.create_publisher(Clock, "/clock", 10)
        self.state_publisher = self.create_publisher(JointState, "joint_states", 10)
        if self.free_run:
            self.create_timer(period, self.step_alone)
        else:
            self.create_subscription(JointState, "joint_command", self.on_command, 10)
            self.create_timer(ANNOUNCE_AGAIN_S, self.announce_again_if_stalled)
        mode = "free run" if self.free_run else "lockstep"
        frame = self.sim.gripper_frame()
        self.get_logger().info(
            f"{mode}, start {keyframe}, period {period} s, gripper frame "
            f"({frame[0]:.3f}, {frame[1]:.3f}, {frame[2]:.3f})"
        )

    def waiting(self) -> bool:
        """True during start_wait: nothing is published and nothing moves yet."""
        return time.monotonic() - self.created < self.start_wait

    def announce(self) -> None:
        """Publish the simulated time and the joint state of this moment."""
        stamp = Time(nanoseconds=self.sim.time_ns).to_msg()
        self.clock_publisher.publish(Clock(clock=stamp))
        joints = self.sim.joints()
        state = JointState()
        state.header.stamp = stamp
        state.name = list(JOINT_NAMES)
        state.position = list(joints.position)
        state.velocity = list(joints.velocity)
        state.effort = list(joints.effort)
        self.state_publisher.publish(state)

    def announce_again_if_stalled(self) -> None:
        # The first message is lost when the arm node is not connected yet, and the
        # arm node may be down. So the current state goes out again after 0.5 s.
        if self.done or self.waiting():
            return
        if self.sim.tick == self.tick_seen:
            self.announce()
        self.tick_seen = self.sim.tick

    def on_command(self, command: JointState) -> None:
        if self.done or self.waiting():
            return
        stamp = Time.from_msg(command.header.stamp).nanoseconds
        if stamp != self.sim.time_ns:
            self.dropped += 1  # not an answer to the current state: drop it
            self.get_logger().warning(
                f"dropped a joint_command stamped {stamp / 1e9:.2f} s, "
                f"the state is at {self.sim.time_ns / 1e9:.2f} s",
                throttle_duration_sec=1.0,
            )
            return
        angles = dict(zip(command.name, command.position, strict=False))
        if set(angles) != set(JOINT_NAMES) or len(command.position) != len(JOINT_NAMES):
            self.get_logger().error(
                f"joint_command must name {list(JOINT_NAMES)}, got {list(command.name)}"
            )
            return
        self.advance([angles[name] for name in JOINT_NAMES])

    def step_alone(self) -> None:
        if self.done or self.waiting():
            return
        self.advance(None)

    def advance(self, command: list[float] | None) -> None:
        self.sim.step(command)
        if self.record:
            self.rows.append(self.sim.trace_row())
        self.announce()
        if self.steps and self.sim.tick >= self.steps:
            self.finish()
        else:
            self.get_logger().info(self.where(), throttle_duration_sec=2.0)

    def where(self) -> str:
        frame = self.sim.gripper_frame()
        return (
            f"{self.sim.time_ns / 1e9:.2f} s: gripper frame "
            f"({frame[0]:.3f}, {frame[1]:.3f}, {frame[2]:.3f})"
        )

    def finish(self) -> None:
        self.done = True
        if self.record:
            text = "\n".join(self.rows) + "\n"
            Path(self.record).write_text(text, encoding="ascii", newline="\n")
        self.get_logger().info(self.where())
        self.get_logger().info(
            f"{self.sim.tick} steps done, {self.dropped} commands dropped"
        )
        rclpy.shutdown()


def main() -> None:
    try:
        with rclpy.init():
            rclpy.spin(Simulator())
    except KeyboardInterrupt, ExternalShutdownException:
        pass


if __name__ == "__main__":
    main()
