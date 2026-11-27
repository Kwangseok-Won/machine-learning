# English rewrite of the class version of src/05-ros2-basics/b09_name_rule.py (course repo commit 5503f20); the Korean test names are kept on purpose
import rclpy
from rclpy.exceptions import InvalidNodeNameException, InvalidTopicNameException
from rclpy.node import Node
from std_msgs.msg import Float32

with rclpy.init():
    for name in ["battery_monitor", "배터리감시", "battery-monitor"]:
        try:
            Node(name).destroy_node()
            print(f"Node name {name!r}: OK")
        except InvalidNodeNameException:
            print(f"Node name {name!r}: rejected")
    node = Node("name_test")
    for topic in ["battery_voltage", "robot1/battery_voltage", "배터리", "2nd_battery"]:
        try:
            publisher = node.create_publisher(Float32, topic, 10)
            print(f"Topic name {topic!r}: OK -> full name {publisher.topic_name}")
        except InvalidTopicNameException:
            print(f"Topic name {topic!r}: rejected")
