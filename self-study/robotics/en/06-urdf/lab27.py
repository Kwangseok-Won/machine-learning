# English rewrite of the course repository file src/06-urdf/lab27.py (instructor lab file, commit cf9b115; not in the textbook repository)
"""Session 27 hands-on run (lab version): ask the buffer for 1.75 s, and at 1.5 s ask with the order swapped.

[Revised] The lab file the original deck uses was missing from the course folder, so it was written anew from the presenter notes.
It uses the same buffer as b17_tf_time.py (0 degrees at 1 s, 90 degrees at 2 s, the tip fixed 0.5 m ahead).
Run (inside the container): python3 /src/lab27.py
Expected output:
    Tip at 1.75 s: (0.191, 0.462), waist 67.5 deg
    1.50 s lookup_transform('tip', 'base_link') translation: (-0.500, 0.000, 0.000)
"""
import numpy as np
from geometry_msgs.msg import TransformStamped
from rclpy.time import Time
from scipy.spatial.transform import Rotation
from tf2_ros import Buffer


def transform_msg(parent: str, child: str, sec: float, yaw_deg: float, x: float = 0.0) -> TransformStamped:
    """The same function as in b17: the pose of child seen from parent (moved by x, turned yaw_deg about z), stamped sec."""
    msg = TransformStamped()
    msg.header.frame_id, msg.child_frame_id = parent, child
    msg.header.stamp = Time(seconds=sec).to_msg()
    msg.transform.translation.x = x
    q = Rotation.from_euler("z", yaw_deg, degrees=True).as_quat()        # ROS order x, y, z, w
    r = msg.transform.rotation
    r.x, r.y, r.z, r.w = q
    return msg


buffer = Buffer()
buffer.set_transform(transform_msg("base_link", "link1", 1.0, 0), "lab")
buffer.set_transform(transform_msg("base_link", "link1", 2.0, 90), "lab")
buffer.set_transform_static(transform_msg("link1", "tip", 0.0, 0, x=0.5), "lab")

t = buffer.lookup_transform("base_link", "tip", Time(seconds=1.75)).transform.translation
print(f"Tip at 1.75 s: ({t.x:.3f}, {t.y:.3f}), waist {np.rad2deg(np.arctan2(t.y, t.x)):.1f} deg")

t = buffer.lookup_transform("tip", "base_link", Time(seconds=1.5)).transform.translation   # the order is swapped
print(f"1.50 s lookup_transform('tip', 'base_link') translation: ({t.x:.3f}, {t.y:.3f}, {t.z:.3f})")
