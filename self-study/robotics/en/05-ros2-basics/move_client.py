# English rewrite of the class version of src/05-ros2-basics/이동클라이언트.py (course repo commit 5503f20)
"""Section 5.9: the move action client. Tries going all the way, a goal that is too far, and canceling midway, in order.

- If there is no server, wait_for_server returns False, so report an error at once.
- Prints the three result states separately: succeeded (SUCCEEDED), canceled (CANCELED), failed (ABORTED: did not reach it in time).
"""
import rclpy
from action_msgs.msg import GoalStatus
from rclpy.action import ActionClient
from rclpy.node import Node
from robot_interfaces.action import MoveTo


def send_goal(node: Node, client: ActionClient, x: float, y: float, cancel_after: int = 0) -> None:
    """Send a goal and wait for the result. With cancel_after, cancel after receiving that many feedback messages."""
    feedback_count = 0

    def on_feedback(msg) -> None:
        nonlocal feedback_count
        feedback_count += 1
        print(f"  feedback: distance left {msg.feedback.remaining:.3f}m")

    future = client.send_goal_async(MoveTo.Goal(x=x, y=y), feedback_callback=on_feedback)
    rclpy.spin_until_future_complete(node, future)
    goal_handle = future.result()                          # did the server accept the goal
    print(f"goal ({x}, {y}) -> {'accepted' if goal_handle.accepted else 'rejected'}")
    if not goal_handle.accepted:
        return
    result_future = goal_handle.get_result_async()
    while not result_future.done():
        rclpy.spin_once(node, timeout_sec=0.1)
        if feedback_count == cancel_after > 0:
            print("  requesting cancel")
            rclpy.spin_until_future_complete(node, goal_handle.cancel_goal_async())
            cancel_after = 0
    result = result_future.result()
    if result.status == GoalStatus.STATUS_SUCCEEDED:
        print(f"  succeeded: distance left {result.result.error:.3f}m")
    elif result.status == GoalStatus.STATUS_CANCELED:
        print("  canceled: stopped where it was")
    elif result.status == GoalStatus.STATUS_ABORTED:      # the server's abort()
        print(f"  failed: did not reach it in time, distance left {result.result.error:.3f}m")


with rclpy.init():
    node = Node("move_client")
    client = ActionClient(node, MoveTo, "move_to")
    if not client.wait_for_server(timeout_sec=5.0):       # if there is no server, say so at once
        raise RuntimeError("no move_to action server. Did you start move_server.py first?")
    send_goal(node, client, 2.0, 1.0)
    send_goal(node, client, 9.0, 9.0)
    send_goal(node, client, 0.0, 0.0, cancel_after=2)
