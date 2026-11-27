# English rewrite of the class version of src/05-ros2-basics/b17_stamp.py (course repo commit 5503f20)
from geometry_msgs.msg import PointStamped
from rclpy.clock import ClockType
from rclpy.time import Time

# The camera found a cup in a photo taken at 12.4 s. Processing took time, so it reached the judge node at 12.7 s
msg = PointStamped()
msg.header.stamp = Time(seconds=12, nanoseconds=400_000_000).to_msg()   # when was it measured
msg.header.frame_id = "camera"                                          # in which frame was it measured
msg.point.x, msg.point.y, msg.point.z = 0.1, -0.05, 0.8
print(msg.header)

# Inside a node this is the 'now' from self.get_clock().now(). Make it with the same clock type (ROS_TIME)
now = Time(seconds=12, nanoseconds=700_000_000, clock_type=ClockType.ROS_TIME)
delay = now - Time.from_msg(msg.header.stamp)           # time - time = a time span (Duration)
print(f"This measurement shows the world as it was {delay.nanoseconds / 1e9:.1f} s ago")
