# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c06/b17_tf_time.py
import numpy as np
from geometry_msgs.msg import TransformStamped
from rclpy.time import Time
from scipy.spatial.transform import Rotation
from tf2_ros import Buffer, ExtrapolationException


def transform_msg(parent: str, child: str, sec: float, yaw_deg: float, x: float = 0.0) -> TransformStamped:
    """The pose of child seen from parent: moved by x and turned yaw_deg about the z axis. The stamp is sec."""
    msg = TransformStamped()
    msg.header.frame_id, msg.child_frame_id = parent, child
    msg.header.stamp = Time(seconds=sec).to_msg()
    msg.transform.translation.x = x
    q = Rotation.from_euler("z", yaw_deg, degrees=True).as_quat()        # in x, y, z, w order
    r = msg.transform.rotation
    r.x, r.y, r.z, r.w = q
    return msg


buffer = Buffer()                                     # try a buffer on its own, with no node
buffer.set_transform(transform_msg("base_link", "link1", 1.0, 0), "experiment")    # 1 s: 0 degrees
buffer.set_transform(transform_msg("base_link", "link1", 2.0, 90), "experiment")   # 2 s: 90 degrees
buffer.set_transform_static(transform_msg("link1", "tip", 0.0, 0, x=0.5), "experiment")  # the tip is fixed 0.5 m ahead

for sec in [1.0, 1.25, 1.5, 2.0]:
    t = buffer.lookup_transform("base_link", "tip", Time(seconds=sec)).transform.translation
    angle = np.rad2deg(np.arctan2(t.y, t.x))
    print(f"Tip at {sec:4.2f} s: ({t.x:.3f}, {t.y:.3f}), waist {angle:4.1f} deg")
latest = buffer.lookup_transform("base_link", "tip", Time())
print("Asking with Time() gives the most recent one:", latest.header.stamp.sec, "s")
for sec in [0.5, 2.5]:
    try:
        buffer.lookup_transform("base_link", "tip", Time(seconds=sec))
    except ExtrapolationException as error:
        print(f"{sec} s ->", str(error).split(".")[0])
