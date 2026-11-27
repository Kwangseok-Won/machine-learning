# English rewrite of the class version of src/05-ros2-basics/b11_qos_reliability.py (course repo commit 5503f20)
import rclpy
from rclpy.event_handler import SubscriptionEventCallbacks
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, qos_profile_sensor_data
from std_msgs.msg import Int32

RELIABLE = ReliabilityPolicy.RELIABLE          # registered mail: checks delivery and resends if it was not received
BEST_EFFORT = ReliabilityPolicy.BEST_EFFORT    # flyer: only sends, never checks


def experiment(node: Node, pub_side: ReliabilityPolicy, sub_side: ReliabilityPolicy, topic: str) -> None:
    received = []
    events = SubscriptionEventCallbacks(      # callback called when the QoS settings do not match
        incompatible_qos=lambda info: received.append(
            "incompatible policy: " + info.last_policy_kind.name.removeprefix("RMW_QOS_POLICY_")))
    publisher = node.create_publisher(Int32, topic, QoSProfile(depth=10, reliability=pub_side))
    node.create_subscription(Int32, topic, lambda m: received.append(m.data),
                             QoSProfile(depth=10, reliability=sub_side), event_callbacks=events)
    for _ in range(20):                       # time to find each other (about 1 s)
        rclpy.spin_once(node, timeout_sec=0.05)
    for i in range(5):
        publisher.publish(Int32(data=i))
    for _ in range(20):                       # time for the messages to arrive
        rclpy.spin_once(node, timeout_sec=0.05)
    print(f"pub {pub_side.name:11s} -> sub {sub_side.name:11s}: {publisher.get_subscription_count()} connected, received {received}")


with rclpy.init():
    node = Node("qos_test")
    for number, (pub_side, sub_side) in enumerate([(RELIABLE, RELIABLE), (BEST_EFFORT, BEST_EFFORT), (RELIABLE, BEST_EFFORT), (BEST_EFFORT, RELIABLE)]):
        experiment(node, pub_side, sub_side, f"qos_demo_{number}")

# The two you use most: writing just the number 10, and the profile prepared in advance for sensors
for name, profile in [("number 10", QoSProfile(depth=10)), ("qos_profile_sensor_data", qos_profile_sensor_data)]:
    print(f"{name}: {profile.reliability.name}, {profile.history.name} {profile.depth}, {profile.durability.name}")
