# English rewrite of the class version of src/05-ros2-basics/모터스위치.py (course repo commit 5503f20)
"""Section 5.5: the motor service client. Requests on, on again, and off, in that order.

spin_until_future_complete returns without a response once timeout_sec has passed.
The future's result() is then None, so check done() first; if there is no response, report it and go on to the next request.
"""
import rclpy
from rclpy.node import Node
from std_srvs.srv import SetBool

with rclpy.init():
    node = Node("motor_switch")
    client = node.create_client(SetBool, "enable_motor")
    if not client.wait_for_service(timeout_sec=5.0):             # wait until the server is up
        raise RuntimeError("no enable_motor service")
    for enable in [True, True, False]:
        future = client.call_async(SetBool.Request(data=enable))  # send the request and return at once
        rclpy.spin_until_future_complete(node, future, timeout_sec=5.0)
        if not future.done():                                     # no answer within 5 s
            client.remove_pending_request(future)                 # clean up the request we were waiting on
            print(f"enable={enable!s:5s} -> no response within 5 s (the server is busy or dead)")
            continue
        response = future.result()
        print(f"enable={enable!s:5s} -> success {response.success}, '{response.message}'")
