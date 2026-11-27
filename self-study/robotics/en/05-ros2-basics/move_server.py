# English rewrite of the class version of src/05-ros2-basics/이동서버.py (course repo commit 5503f20)
"""Section 5.9: an action server that moves chapter 1's point robot to a goal. Time runs 10 times faster.

Only when the robot gets within the tolerance (TOLERANCE) does it report 'success' with succeed();
if it uses up all 100 steps (10 s) without reaching the goal, it reports 'failure' with abort().
The result (error) is the distance left in both cases.
"""
import time

import numpy as np
import rclpy
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.executors import ExternalShutdownException, MultiThreadedExecutor
from rclpy.node import Node
from robot_interfaces.action import MoveTo

from pointbot import move

PERIOD, GAIN = 0.1, 1.5
MAX_DISTANCE = 5.0       # m. Goals farther than this are not accepted
TOLERANCE = 0.01         # m. Within this, the robot counts as arrived


class MoveServer(Node):
    def __init__(self):
        super().__init__("move_server")
        self.position = np.array([0.0, 0.0])
        ActionServer(self, MoveTo, "move_to", execute_callback=self.execute,
                     goal_callback=self.check_goal, cancel_callback=lambda request: CancelResponse.ACCEPT)

    def check_goal(self, goal: MoveTo.Goal) -> GoalResponse:
        distance = np.linalg.norm(np.array([goal.x, goal.y]) - self.position)
        return GoalResponse.ACCEPT if distance <= MAX_DISTANCE else GoalResponse.REJECT

    def execute(self, goal_handle) -> MoveTo.Result:
        goal = np.array([goal_handle.request.x, goal_handle.request.y])
        for step in range(1, 101):                       # at most 10 s (100 steps)
            if goal_handle.is_cancel_requested:           # if a cancel request came, stop where it is
                goal_handle.canceled()
                return MoveTo.Result(error=float(np.linalg.norm(goal - self.position)))
            self.position = move(self.position, GAIN * (goal - self.position), PERIOD)
            remaining = float(np.linalg.norm(goal - self.position))
            if step % 10 == 0:                             # send news along the way every second
                goal_handle.publish_feedback(MoveTo.Feedback(remaining=remaining))
            if remaining < TOLERANCE:
                break
            time.sleep(PERIOD / 10)                        # 10 times faster than real time
        if remaining < TOLERANCE:                          # success only when it really arrived
            goal_handle.succeed()
        else:                                              # used up the time and did not reach it
            goal_handle.abort()
        return MoveTo.Result(error=remaining)


def main() -> None:
    try:
        with rclpy.init():
            rclpy.spin(MoveServer(), executor=MultiThreadedExecutor())   # several threads, to take cancels while running
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == "__main__":
    main()
