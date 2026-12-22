# English rewrite of src/SLAM12_수업자료/build-src/vol3/v3c11/ros/재생노드.py (course repository; in the textbook repository since 2026-12-18)
"""SLAM in 12 periods, period 12: a node that plays drive_log.npz back at 10 Hz and publishes /clock, /scan, /odom and TF (runs in the container).

It gives slam_toolbox data of the same shape as a real robot does.
- /scan (sensor_msgs/LaserScan, frame laser): 180 rays, counterclockwise from 0 degrees at 2-degree spacing. A ray that did not return is inf (REP 117)
- /odom (nav_msgs/Odometry) and the transform odom -> base_link: the pose accumulated from the wheels (it drifts more and more because of the bias)
- the static transform base_link -> laser: the lidar is mounted at the center of the robot
At the end it reads the map -> odom that slam_toolbox published and prints it together with the ideal value.
"""
import math
import sys

import numpy as np
import rclpy
from geometry_msgs.msg import TransformStamped
from nav_msgs.msg import Odometry
from rclpy.duration import Duration
from rclpy.node import Node
from rclpy.time import Time
from rosgraph_msgs.msg import Clock
from sensor_msgs.msg import LaserScan
from tf2_ros import Buffer, StaticTransformBroadcaster, TransformBroadcaster, TransformListener

log = np.load(sys.argv[1] if len(sys.argv) > 1 else "/src/out/drive_log.npz")


def time_msg(seconds: float):
    return Time(seconds=seconds).to_msg()


def yaw_to_quaternion(yaw: float) -> tuple[float, float, float, float]:
    """A rotation about the z axis (rad) as an (x, y, z, w) quaternion."""
    return 0.0, 0.0, math.sin(yaw / 2), math.cos(yaw / 2)


class ReplayNode(Node):
    def __init__(self) -> None:
        super().__init__("replay")
        self.clock_pub = self.create_publisher(Clock, "/clock", 10)
        self.scan_pub = self.create_publisher(LaserScan, "/scan", 10)
        self.odom_pub = self.create_publisher(Odometry, "/odom", 10)
        self.tf = TransformBroadcaster(self)
        self.static_tf = StaticTransformBroadcaster(self)
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)
        self.k = -20                      # for the first 2 s only the clock and the static transform go out, which gives slam_toolbox time to start
        self.done = False
        self.create_timer(0.1, self.tick)   # one row of the log every 0.1 s of wall-clock time (real speed)

    def tick(self) -> None:
        times = log["t"]
        if self.k >= len(times) + 30:   # after the whole log, run the clock 3 s more so that the last scan gets processed
            self.report()
            self.done = True
            return
        now = times[0] - 0.1 + 0.1 * self.k if self.k < len(times) else times[-1] + 0.1 * (self.k - len(times) + 1)
        now = max(now, 0.1)
        self.clock_pub.publish(Clock(clock=time_msg(now)))
        if self.k == -20:
            self.publish_laser_tf(now)
        if 0 <= self.k < len(times):
            self.publish_record(self.k, now)
        self.k += 1

    def publish_laser_tf(self, now: float) -> None:
        t = TransformStamped()
        t.header.stamp = time_msg(now)
        t.header.frame_id, t.child_frame_id = "base_link", "laser"
        t.transform.rotation.w = 1.0
        self.static_tf.sendTransform(t)

    def publish_record(self, k: int, now: float) -> None:
        x, y, yaw = log["odom"][k]
        stamp = time_msg(now)
        qx, qy, qz, qw = yaw_to_quaternion(float(yaw))
        t = TransformStamped()
        t.header.stamp = stamp
        t.header.frame_id, t.child_frame_id = "odom", "base_link"
        t.transform.translation.x, t.transform.translation.y = float(x), float(y)
        t.transform.rotation.z, t.transform.rotation.w = qz, qw
        self.tf.sendTransform(t)

        odom = Odometry()
        odom.header.stamp = stamp
        odom.header.frame_id, odom.child_frame_id = "odom", "base_link"
        odom.pose.pose.position.x, odom.pose.pose.position.y = float(x), float(y)
        odom.pose.pose.orientation.z, odom.pose.pose.orientation.w = qz, qw
        self.odom_pub.publish(odom)

        ranges = log["ranges"][k]
        scan = LaserScan()
        scan.header.stamp = stamp
        scan.header.frame_id = "laser"
        scan.angle_min = 0.0
        scan.angle_increment = 2 * math.pi / len(ranges)
        scan.angle_max = scan.angle_increment * (len(ranges) - 1)
        scan.scan_time = 0.1
        scan.range_min, scan.range_max = 0.05, 8.0
        scan.ranges = [float("inf") if math.isnan(r) else float(r) for r in ranges]
        self.scan_pub.publish(scan)

    def report(self) -> None:
        try:
            transform = self.buffer.lookup_transform("map", "odom", Time(), Duration(seconds=1.0))
        except Exception as error:      # we land here when the loop did not close or slam_toolbox died
            print(f"Could not read map -> odom: {error}", flush=True)
            return
        tr, r = transform.transform.translation, transform.transform.rotation
        yaw = 2 * math.atan2(r.z, r.w)
        ideal = log["ideal_map_odom"]
        print(f"slam_toolbox map -> odom: x {tr.x:.3f} m, y {tr.y:.3f} m, yaw {math.degrees(yaw):.1f} deg", flush=True)
        print(f"Ideal map -> odom       : x {ideal[0]:.3f} m, y {ideal[1]:.3f} m, yaw {math.degrees(ideal[2]):.1f} deg", flush=True)


def main() -> None:
    rclpy.init()
    node = ReplayNode()
    while rclpy.ok() and not node.done:
        rclpy.spin_once(node, timeout_sec=0.05)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
