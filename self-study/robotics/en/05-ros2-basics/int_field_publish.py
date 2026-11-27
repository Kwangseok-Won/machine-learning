# English rewrite of the class version of src/05-ros2-basics/정수발행.py (course repo commit 5503f20)
"""Section 5.3: an experiment that puts the integer 1 in a float (float64) field and publishes it."""
import rclpy
from geometry_msgs.msg import Twist

with rclpy.init():
    node = rclpy.create_node("int_test")
    publisher = node.create_publisher(Twist, "cmd_vel", 10)
    velocity = Twist()
    velocity.linear.x = 1                # the integer 1, not 1.0
    print("Assigning worked:", repr(velocity.linear.x))
    publisher.publish(velocity)
    print("Publishing worked too")
