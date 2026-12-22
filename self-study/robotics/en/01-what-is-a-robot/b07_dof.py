# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c01/b07_dof.py
# The number of independent directions that one joint allows
JOINT_DOF = {"revolute": 1, "prismatic": 1, "ball": 3}

# Robot arms written down as lists of joints (from the shoulder toward the tip)
ROBOT_ARMS = {
    "planar 2-joint arm": ["revolute", "revolute"],
    "SCARA arm (assembly)": ["revolute", "revolute", "prismatic", "revolute"],
    "6-axis industrial arm": ["revolute"] * 6,
    "human arm (shoulder to wrist)": ["ball", "revolute", "revolute", "revolute", "revolute"],   # shoulder, elbow, forearm twist, two wrist directions
}
for name, joints in ROBOT_ARMS.items():
    total = sum(JOINT_DOF[joint] for joint in joints)
    print(f"{name}: {len(joints)} joints, {total} degrees of freedom")

# Degrees of freedom of one object floating in the air: position 3 + orientation 3
print("Object in space:", 3 + 3, "/ object on the floor (forward-back, left-right, turning in place):", 2 + 1)
