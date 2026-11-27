# English rewrite of the class version of src/05-ros2-basics/b12_qos_history.py (course repo commit 5503f20)
import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile
from std_msgs.msg import String


def spin_a_while(node: Node, rounds: int = 20) -> None:
    for _ in range(rounds):                        # handle callbacks, 0.05 s per round
        rclpy.spin_once(node, timeout_sec=0.05)


with rclpy.init():
    node = Node("qos_history")

    # 1) History depth: what if 10 messages pile up while the subscriber is too busy to take them?
    for depth in [3, 10]:
        received = []
        publisher = node.create_publisher(String, f"burst_{depth}", QoSProfile(depth=depth))
        node.create_subscription(String, f"burst_{depth}", lambda m, received=received: received.append(m.data),
                                 QoSProfile(depth=depth))
        spin_a_while(node)
        for i in range(10):                        # send 10 in a burst while no callbacks are handled
            publisher.publish(String(data=str(i)))
        spin_a_while(node)
        print(f"depth {depth:2d}: received {received}")

    # 2) Durability: can a subscriber that joins late get earlier messages?
    bulletin_board = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
    publisher = node.create_publisher(String, "map", bulletin_board)
    for edition in ["map v1", "map v2"]:          # sent while there is no subscriber at all
        publisher.publish(String(data=edition))
    for name, durability in [("VOLATILE", DurabilityPolicy.VOLATILE),
                             ("TRANSIENT_LOCAL", DurabilityPolicy.TRANSIENT_LOCAL)]:
        received = []
        node.create_subscription(String, "map", lambda m, received=received: received.append(m.data),
                                 QoSProfile(depth=1, durability=durability))
        spin_a_while(node)
        print(f"late subscriber ({name:15s}): received {received}")
