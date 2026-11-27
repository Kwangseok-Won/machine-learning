# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c06/b15_names.py
import numpy as np
import tf2_geometry_msgs  # noqa: F401  registers PointStamped so that tf2 can transform it
from geometry_msgs.msg import PointStamped
from rclpy.duration import Duration

from rotation_tools import clean
from tf_tools import HERE, connect, state_publisher, to_matrix

with state_publisher((HERE / "two_link_arm.urdf").read_text()), connect() as arm:
    stamp = arm.send_joints(["shoulder", "elbow"], np.deg2rad([30, 45]))
    msg = arm.buffer.lookup_transform("base_link", "tip", stamp)     # (target, source)
    print("lookup_transform('base_link', 'tip')")
    print("  header.frame_id =", msg.header.frame_id, "/ child_frame_id =", msg.child_frame_id)
    T_base_tip = to_matrix(msg)
    print("  translation part =", clean(T_base_tip[:3, 3]), "<- the tip position seen from the base")
    T_tip_base = to_matrix(arm.buffer.lookup_transform("tip", "base_link", stamp))
    print("Is the swapped order the inverse transform?", np.allclose(T_tip_base, np.linalg.inv(T_base_tip)))

    # Move a point written in the tip frame (0.1 m in front of the tip) into the base frame
    point_tip = PointStamped()
    point_tip.header.frame_id = "tip"
    point_tip.header.stamp = stamp.to_msg()
    point_tip.point.x = 0.1
    point_base = arm.buffer.transform(point_tip, "base_link", timeout=Duration(seconds=1))
    print("Point moved by tf2 :", clean(np.array([point_base.point.x, point_base.point.y, point_base.point.z])))
    print("T_base_tip @ point :", clean((T_base_tip @ [0.1, 0, 0, 1])[:3]))
