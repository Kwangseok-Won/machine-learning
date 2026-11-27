# English rewrite of the class version of src/05-ros2-basics/b06_msg_python.py (course repo commit 5503f20)
from geometry_msgs.msg import Point, Twist
from std_msgs.msg import Float32

# A message is a Python object with fixed slots (fields)
velocity = Twist()                   # every field starts at 0
velocity.linear.x = 0.3              # forward at 0.3 m/s
velocity.angular.z = 0.5             # while turning left at 0.5 rad/s
print(velocity)
print("Fields and types:", Twist.get_fields_and_field_types())

goal = Point(x=2.0, y=1.0)           # fields can also be filled while creating it
print(goal)

voltage = Float32(data=12.4)
print("Inside Python:", voltage.data)  # before sending it is still a Python float (64-bit)
