// Page numbers refer to the printed slides. Reuse the same pure Python
// helpers as the corresponding chapters, with no device or network access.
import pointRobot from "../../robotics/en/01-what-is-a-robot/point_robot.py"
import rotations from "../../robotics/en/02-frames-rotations/rotation_tools.py"
import armTools from "../../robotics/en/03-kinematics/arm_tools.py"
import twoLink from "../../robotics/en/03-kinematics/two_link.py"
import jacobian from "../../robotics/en/03-kinematics/jacobian_tools.py"
import quaternions from "../../robotics/en/04-mujoco-basics/quaternion_tools.py"
import gyro from "../../robotics/en/04-mujoco-basics/gyro_data.py"
import armURDF from "../../robotics/en/06-urdf/arm_urdf.py"
import cobot from "../../robotics/en/06-urdf/mycobot_urdf.py"
import urdfKinematics from "../../robotics/en/06-urdf/urdf_kinematics.py"
import feetech from "../../robotics/en/07-hardware/feetech.py"
import trajectory from "../../robotics/en/07-hardware/trajectory.py"
import kalman from "../../robotics/en/08-kalman/kalman_tools.py"
import wheelRobot from "../../robotics/en/08-kalman/wheel_robot.py"
import cvData from "../../robotics/en/08-kalman/cv_data.py"

const np = "import numpy as np"
const scipy = "from scipy.spatial.transform import Rotation"
const arm = { "arm_tools.py": armTools }
const axes = { "rotation_tools.py": rotations }
const planar = { "two_link.py": twoLink }
const quaternion = { "quaternion_tools.py": quaternions }
const point = { "point_robot.py": pointRobot }

function run(code, prefix, output, files) {
  return { prefix, code: output ? code + "\n" + output : undefined, files }
}

function browserExample(alternative, note, files) {
  return { alternative, note, files }
}

function basics(page, code) {
  const robot = `${np}
from point_robot import MAX_SPEED, limit_speed, move, measure_position`
  const rotation = `${np}
from rotation_tools import Rx, Ry, Rz, clean`
  const quat = `${np}
from quaternion_tools import axis_angle_quaternion, quat_multiply, normalize`
  switch (page) {
    case 6:
      return run(pointRobot, "", "print(move(np.zeros(2), np.ones(2), 0.1))")
    case 7:
    case 8:
      return run(
        code,
        robot,
        'print("Position (m):", position, "Error (m):", np.linalg.norm(GOAL - position))',
        point
      )
    case 10:
      return run(
        code,
        robot,
        `position = move(np.zeros(2), np.array([0.5, 0.0]), 0.1, rng, SLIP)
print(position, measure_position(position, rng, SENSOR_NOISE))`,
        point
      )
    case 12:
      return run(
        code.replace(
          "class LoopRobot:",
          `class LoopRobot:
    def __init__(self, goal, rng, period=0.1):
        self.goal, self.rng, self.period = goal, rng, period
        self.position = np.zeros(2)
        self.ticks = 0`
        ),
        robot,
        "print(robot.ticks, robot.position)",
        point
      )
    case 20:
      return run(
        code,
        np + "\nACTUAL_DISTANCE = 0.5",
        'print(counted_ticks, "ticks,", 360 / STEP_ANGLE_DEG, "steps per turn")'
      )
    case 23:
      return browserExample(
        `period = 0.02
next_tick = now = 0
for tick, work_time in enumerate([0.015, 0.025] * 5):
    next_tick += period
    now += work_time
    remaining = next_tick - now
    print(tick, "missed" if remaining < 0 else "on time", round(remaining, 3))
    now += max(0, remaining)`,
        "실제 대기 시간 대신 처리 시간이 15 ms와 25 ms인 두 경우를 번갈아 계산합니다."
      )
    case 31:
      return run(
        code,
        "from xml.etree import ElementTree as ET",
        'box = ET.fromstring(BOX_XML).find("worldbody/body")\nprint(box.attrib, box.find("geom").attrib)'
      )
    case 32:
    case 33:
    case 34:
      return simulation("box" + page)
    case 37:
      return run(
        code,
        robot + "\nGOAL = np.array([2., 1.])\nGAIN, SENSING_RANGE = 1.5, 0.4",
        "print(decide(np.zeros(2), (0.2, np.array([-1., 0.])), True, True))",
        point
      )
    case 43:
      return run(code, np, "print(cup_robot)")
    case 45:
      return run(code, np, "    print(angle, rotated_point.round(3))")
    case 47:
      return run(
        code,
        rotation + "\nforward = np.array([1., 0., 0.])",
        "print(clean(a), clean(b))",
        axes
      )
    case 48:
      return run(code, rotation, "", axes)
    case 49:
      return run(
        code,
        rotation + "\n" + scipy,
        "print(clean(by_hand), np.allclose(by_hand, extrinsic_xyz), np.allclose(by_hand, intrinsic_ZYX))",
        axes
      )
    case 50:
      return run(
        code,
        rotation,
        "print(np.allclose(a, b), np.allclose(a, c))",
        axes
      )
    case 51:
      return run(code, np, "print(R.round(3))")
    case 56:
      return run(
        code,
        quat + "\n" + scipy,
        "print(q, r.as_quat(scalar_first=True))",
        quaternion
      )
    case 57:
      return run(code, quat, "print(composed)", quaternion)
    case 58:
      return run(
        code,
        `${quat}
${scipy}
q = np.array([1., 0., 0., 0.], dtype=np.float32)
R = np.eye(3, dtype=np.float32)
R_step = Rotation.from_rotvec(np.deg2rad(0.01) * normalize(np.array([1., 2., 3.]))).as_matrix().astype(np.float32)`,
        "print(np.linalg.norm(q), np.linalg.norm(R.T @ R - np.eye(3)), np.linalg.norm(normalize(q)))",
        quaternion
      )
    case 59:
      return run(
        code,
        `${np}
from scipy.spatial.transform import Rotation, Slerp
fractions = np.linspace(0, 1, 11)
start = Rotation.identity()
end = Rotation.from_euler("ZYX", [170, 60, -120], degrees=True)`,
        "for path in (euler_path, slerp_path):\n    print(np.rad2deg((path[:-1].inv() * path[1:]).magnitude()).round(2))"
      )
    case 60:
      return run(code, rotation, "print(cup_robot)", axes)
    case 61:
      return run(
        code,
        rotation + "\nfrom arm_tools import transform",
        "print(T_room_camera @ cup_camera)",
        { ...arm, ...axes }
      )
    case 63:
      return run(
        code,
        `${quat}
from gyro_data import angular_velocity, incremental_quaternion, PERIOD, TIMES
rpy = np.zeros(3)
q_approx = q_increment = q_midpoint = np.array([1., 0., 0., 0.])`,
        "print(rpy, q_approx, q_increment, q_midpoint, sep='\\n')",
        { ...quaternion, "gyro_data.py": gyro }
      )
  }
}

function kinematics(page, code) {
  const links = `${np}
from two_link import forward_kinematics2, jacobian2, inverse_kinematics2`
  const chain = `${np}
from arm_tools import transform, translation, forward_kinematics, EXAMPLE_ARM, TIP_POSITION
from rotation_tools import Rz, Rx, clean`
  const files = { ...arm, ...axes }
  const q = "np.deg2rad([30., 45.])"
  switch (page) {
    case 4:
      return {
        prefix: `${np}
def tip(a, b):
    return np.array([0.4*np.cos(a) + 0.3*np.cos(a+b),
                     0.4*np.sin(a) + 0.3*np.sin(a+b)])`,
        code: `${code.split("solutions =")[0]}a, b = np.meshgrid(angles, angles, indexing="ij")
x, y = tip(a, b)
within = np.hypot(x - target[0], y - target[1]) < 0.005
solutions = np.column_stack([a[within], b[within]])
print("Combinations:", a.size, "within 5 mm:", len(solutions))
print(np.rad2deg(solutions))`,
        note: "1도 간격의 모든 각도 조합을 NumPy 배열로 한 번에 계산합니다.",
      }
    case 6:
      return run(code, np, `print(forward_kinematics2(*${q}))`)
    case 7:
      return run(
        code,
        chain + "\nUPPER_ARM, FOREARM = 0.4, 0.3",
        "print(clean(T_base_tip))",
        files
      )
    case 9:
      return run(
        code,
        "",
        "print(len(EXAMPLE_ARM), EXAMPLE_ARM[0], TIP_POSITION)"
      )
    case 10:
      return run(code, chain, "", files)
    case 12:
      return run(
        code,
        chain + "\nshoulder_deg, elbow_deg = 30, 45",
        "print(clean(T))",
        files
      )
    case 17:
      return run(
        code,
        np + "\nUPPER_ARM, FOREARM = 0.4, 0.3",
        "print(np.rad2deg(inverse_kinematics2(0.5, 0.3)))"
      )
    case 19:
      return run(
        code,
        np + "\nUPPER_ARM, FOREARM = 0.4, 0.3",
        `print(jacobian2(${q}))`
      )
    case 20:
      return run(
        code,
        links,
        `print(numerical_jacobian(forward_kinematics2, ${q}))`,
        planar
      )
    case 21:
      return run(code, links, "print(tip_velocity, displacement / dt)", planar)
    case 22:
      return run(
        code,
        chain,
        "print(jacobian(np.deg2rad([30, 45, 60, 0, 45, 0])).round(3))",
        files
      )
    case 23:
      return run(
        code,
        links,
        "    print(np.rad2deg(q), forward_kinematics2(q))",
        planar
      )
    case 25:
      return run(
        code,
        `${np}
from jacobian_tools import jacobian
q = np.deg2rad([30, 45, 60, 0, 45, 0])
lambda_ = 0.01
e = np.array([0.01, 0., 0., 0., 0., 0.])`,
        "print(np.rad2deg(q))",
        { ...arm, "jacobian_tools.py": jacobian }
      )
    case 30:
      return run(
        code,
        links + "\nelbow_deg = 0",
        "print(singular_values)",
        planar
      )
    case 34:
      return run(
        code,
        links + `\nq = ${q}\ntarget = np.array([0.5, 0.3])\nkeep_limits = True`,
        "print(np.rad2deg(q), forward_kinematics2(q))",
        planar
      )
    case 35:
      return run(
        code,
        `${np}
q = np.deg2rad([30., 45., 10.])
angles = q.cumsum()
columns = np.array([-np.sin(angles), np.cos(angles)]) * [0.4, 0.3, 0.2]
J = columns[:, ::-1].cumsum(axis=1)[:, ::-1]
initial = q.copy()`,
        "print(q, J @ (q - initial))"
      )
    case 37:
      return run(
        code,
        `${links}
t = np.linspace(0, 2 * np.pi, 101)
x = 16 * np.sin(t)**3
y = 13*np.cos(t) - 5*np.cos(2*t) - 2*np.cos(3*t) - np.cos(4*t)
path = np.column_stack([0.4 + x*0.01, 0.1 + y*0.01])
errors = []`,
        '    errors.append(np.linalg.norm(target - forward_kinematics2(q)))\nprint("Maximum error (m):", max(errors))',
        planar
      )
    case 43:
      return simulation(8)
    case 51:
      return simulation(25)
  }
}

function simulation(page) {
  const lessons = {
    box32: `for t in [0, 0.2, 0.4, 0.6, 1]:
    height = max(1 - 0.5 * 9.81 * t**2, 0.1)
    print(t, "s", round(height, 3), "m")`,
    box33: `import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
fig, ax = plt.subplots()
for i, t in enumerate([0, 0.2, 0.4, 0.6]):
    h = max(1 - 0.5 * 9.81 * t**2, 0.1)
    ax.add_patch(Rectangle((i*0.3, h-0.1), 0.2, 0.2, color="darkorange"))
ax.set(xlim=(-0.1, 1.2), ylim=(0, 1.2), ylabel="Height (m)")
ax.set_xticks([0.1, 0.4, 0.7, 1.0], ["0 s", "0.2 s", "0.4 s", "0.6 s"])
ax.set_aspect("equal")`,
    box34: `for name, position, velocity in [
    ("hinge", 1, 1), ("slide", 1, 1), ("ball", 4, 3), ("free", 7, 6)
]:
    print(name, "nq:", position, "nv:", velocity)
print("Free joint = 3 translations + 4 quaternion components")`,
    8: `from math import sin, pi, degrees
angle, speed, length, dt = pi/2, 0., 0.5, 0.002
for step in range(100):
    speed -= 9.81 / length * sin(angle) * dt
    angle += speed * dt
    if step % 10 == 9:
        print(round((step+1)*dt, 3), round(degrees(angle), 3))`,
    20: `for g in [9.81, 1.62]:
    z, speed, dt = 1., 0., 0.002
    for _ in range(200):
        speed -= g * dt
        z += speed * dt
    print(g, "m/s^2", round(z, 4), "m")`,
    25: `${np}
look_at = np.array([0., 0., 0.1])
azimuth, elevation = np.deg2rad([45., -35.])
forward = np.array([np.cos(azimuth)*np.cos(elevation),
                    np.sin(azimuth)*np.cos(elevation), np.sin(elevation)])
print("Camera (m):", look_at - 2 * forward)`,
    26: `dt, next_frame = 0.002, 0
frames = []
for step in range(1, 1251):
    t = step * dt
    if t >= next_frame / 30:
        frames.append(t)
        next_frame += 1
print(len(frames), frames[:5], frames[-1])`,
    33: `from math import radians, degrees
target, kp, kd, dt = radians(60), 40., 4., 0.002
angle = velocity = 0.
for step in range(1000):
    torque = kp * (target - angle) - kd * velocity
    velocity += torque * dt  # Unit moment of inertia
    angle += velocity * dt
    if step % 100 == 99:
        print(round((step+1)*dt, 2), round(degrees(angle), 2))`,
    34: `from math import radians, sin, cos
angle, radius = radians(30), 0.4
print("Door quaternion:", [cos(angle/2), 0, 0, sin(angle/2)])
print("Knob (m):", [radius*cos(angle), radius*sin(angle), 0.])`,
    40: `stiffness = 1000  # N/m
for distance in [0.01, 0, -0.001, -0.005]:
    normal_force = stiffness * max(0., -distance)
    print(distance, "m", normal_force, "N")`,
    45: `${np}
for angles in [(-45, 45), (-60, 90), (-20, 30), (0, 0), (30, 60)]:
    q = np.cumsum(np.deg2rad(angles))
    tip = np.array([np.cos(q), np.sin(q)]) @ [0.30, 0.25]
    print(angles, np.append(tip, 0.45).round(3))`,
    46: `from math import sin, cos, radians, hypot
block = (0.4, 0.15)
for step in range(1001):
    t = step * 0.002
    angle = radians(100 * min(t/2, 1))
    # Closest point on the straight arm, with a circular block approximation.
    r = min(0.55, max(0., block[0]*cos(angle) + block[1]*sin(angle)))
    distance = hypot(r*cos(angle)-block[0], r*sin(angle)-block[1])
    if distance < 0.03 + 0.018:
        print("First contact (s):", t)
        break`,
  }
  const example = lessons[{ 7: 8, 21: 45 }[page] ?? page]
  if (example)
    return browserExample(
      example,
      "원문은 MuJoCo가 필요합니다. 브라우저에서는 예시 수치로 해당 계산을 단순화해 실습합니다."
    )
}

function hardware(page, code) {
  const serial = (example, files) =>
    browserExample(
      example,
      "브라우저에서는 실제 포트에 연결하지 않고 예시 데이터로 통신과 제어 원리를 실습합니다.",
      files
    )
  const protocol = { "feetech.py": feetech }
  switch (page) {
    case 4:
      return run(
        code,
        np + "\nangle_rad = np.deg2rad(30)",
        'print(ticks, packet.hex(" "))'
      )
    case 6:
      return run(
        code,
        "",
        '    print(adapter_current, "A:", servos_held, "servos")'
      )
    case 7:
      return run(
        code,
        "adapter_voltage = 5.0",
        "    print(current, round(end_voltage, 2), end_voltage >= computer_min_voltage)"
      )
    case 8:
      return run(
        code,
        "",
        "for angle in [0, 45, 90, 180]: print(angle, pulse_width(angle))"
      )
    case 18:
      return run(
        code,
        "ticks = 2388",
        "print(hex(sign_magnitude), hex(twos_complement))"
      )
    case 19:
      return serial(
        `import feetech as ft
request = ft.instruction_packet(1, ft.PING)
reply = bytes.fromhex("ff ff 01 02 00 fc")
print(request.hex(" "), reply.hex(" "))
print(ft.parse_status(reply))`,
        protocol
      )
    case 22:
      return run(
        code,
        "from feetech import SIGN_BITS, HOMING_OFFSET, PRESENT_POSITION",
        'print(instruction_packet(1, 1).hex(" "))',
        protocol
      )
    case 24:
      return run(
        code,
        "import feetech as ft",
        "print(ft.checksum(reply[2:-1]) == reply[-1])",
        protocol
      )
    case 30:
    case 32:
    case 42:
      return serial(`position, goal, time_constant, max_speed = 1500., 2500., 0.05, 3000.
dt, limit = 0.001, round(5 * 4096 / 360)
for enabled in (False, True):
    for k in range(100):
        command = ${page === 42 ? "min(goal, position + limit)" : "goal"}
        for _ in range(20):
            if enabled:
                speed = (command - position) / time_constant
                position += min(max_speed, max(-max_speed, speed)) * dt
        if k % 20 == 0:
            print(enabled, k, round(command), round(position))`)
    case 31:
    case 44:
      return serial(`import random
for retries in range(3):
    rng = random.Random(1)
    failures = 0
    for _ in range(1000):
        for attempt in range(retries + 1):
            if rng.random() >= 0.10 + 0.05:
                break
        else:
            failures += 1
    print("Retries:", retries, "failures:", failures)`)
    case 34:
      return run(code, np, "print(rad_to_ticks(np.deg2rad(30)))")
    case 35:
      return run(code, "import feetech as ft", "", protocol)
    case 36:
      return serial(`actual = 3100
offset = actual - 2047
for tick in [actual, actual + 100, actual - 100]:
    print(tick, (tick - offset) % 4096)`)
    case 47:
      return run(
        code,
        `${np}
_SENSITIVITY = 16384
roll, pitch = np.deg2rad([20., -10.])
gravity = [-np.sin(pitch), np.sin(roll)*np.cos(pitch), np.cos(roll)*np.cos(pitch)]
memory = bytearray(128)
for i, g in enumerate(gravity):
    memory[0x3B+2*i:0x3D+2*i] = int(round(g * _SENSITIVITY)).to_bytes(2, "big", signed=True)
def read_registers(start, count):
    return memory[start:start+count]`,
        "print(np.rad2deg([roll, pitch]))"
      )
    case 58:
      return run(code, "", "print([c - 2047 for c in _ASSEMBLED_CENTER])")
    case 59:
      return serial(`centers = {1: 1980, 2: 2210, 3: 1830, 4: 2105, 5: 2048, 6: 2390}
found = [i for i in range(1, 13) if i in centers]
print(found, [centers[i] - 2047 for i in found])`)
    case 60:
      return serial(
        `${np}
from trajectory import target_pose
for t in np.arange(0., 6.5, 0.5):
    angles = target_pose(t)
    ticks = np.rint(2047 + angles * [1, -1, 1, 1, 1, 1] * 4096 / 360)
    print(t, angles.round(2), ticks.astype(int))`,
        { "trajectory.py": trajectory }
      )
    case 62:
      return serial(`period, watchdog_limit = 0.02, 0.1
last_ok = 0.
for k in range(20):
    t = round(k * period, 3)
    if k < 8:
        last_ok = t
    if round(t - last_ok, 3) >= watchdog_limit:
        print("Hold last position at", t, "s")
        break`)
  }
}

function estimation(page, code) {
  const wheel = { "wheel_robot.py": wheelRobot }
  const filter = { "kalman_tools.py": kalman }
  const random = np + "\nrng = np.random.default_rng(0)"
  const imu = `${random}
DT = 0.01
times = np.arange(0, 10, DT)
pitch = 0.3 * np.sin(times)
gyro = 0.3 * np.cos(times) + 0.02 + rng.normal(0, 0.01, len(times))
accel = 9.81 * np.column_stack([-np.sin(pitch), np.cos(pitch)])
accel += rng.normal(0., 0.5, accel.shape)
def accel_pitch(samples):
    return np.arctan2(-samples[:, 0], samples[:, 1])
accel_pitch_values = accel_pitch(accel)`
  const fromSensors = (output, extra = "", files) => ({
    ...run(code, imu + "\n" + extra, output, files),
    note: "정현파를 따라 기울어지는 물체의 자이로와 가속도 측정값을 잡음과 함께 생성합니다.",
  })
  switch (page) {
    case 4:
      return fromSensors(
        "print(np.rad2deg([gyro_pitch[-1], accel_pitch_values[-1], pitch[-1]]))"
      )
    case 6:
      return browserExample(
        `${random}
readings = np.zeros(10000)
measured = readings + 0.02 + rng.normal(0, 0.01, len(readings))
print(measured.mean(), measured.std())`,
        "MuJoCo 대신 정지 상태의 각속도에 바이어스와 잡음을 더합니다."
      )
    case 8:
      return run(
        code,
        random + "\ng = 9.81",
        "print(np.rad2deg([read_pitch.mean(), read_pitch.std()]))"
      )
    case 9:
      return run(
        code,
        `${np}
x = np.linspace(-20, 50, 1001)
def normal_pdf(x, mean, std):
    return np.exp(-0.5 * ((x - mean) / std)**2) / (std * np.sqrt(2 * np.pi))`,
        "print(mean, np.sqrt(variance), np.trapezoid(product*x, x))"
      )
    case 19:
      return fromSensors(
        "result = complementary_filter(gyro, accel_pitch_values, 0.98)\nprint(np.rad2deg(result[-1]), np.rad2deg(pitch[-1]))"
      )
    case 23:
      return run(code, random, "print(x, P)")
    case 33:
      return run(
        code,
        np,
        "x, P = predict(np.zeros(1), np.eye(1), np.eye(1), np.eye(1)*0.01)\nprint(update(x, P, np.ones(1), np.eye(1), np.eye(1)*0.04))"
      )
    case 34:
      return run(
        code,
        np + "\nrng = np.random.default_rng(1)\nTIMES = np.arange(0, 30, 0.1)",
        "print(MEASUREMENTS[:5], constant_velocity_model(0.1))"
      )
    case 35:
      return run(
        code,
        `${np}
from kalman_tools import predict, update
from cv_data import MEASUREMENTS, constant_velocity_model`,
        "print(x, P)",
        { ...filter, "cv_data.py": cvData }
      )
    case 37:
      return fromSensors(
        "print(x, P)",
        "from kalman_tools import predict, update\nx, P = np.array([accel_pitch_values[0], 0.]), np.diag([0.1, 0.01])",
        filter
      )
    case 48:
      return run(
        code,
        np + "\nfrom wheel_robot import wrap_angle, motion_jacobian",
        "print(move(np.zeros(3), 1, 0.1), motion_noise(np.zeros(3), 1, 0.1))",
        wheel
      )
    case 49:
      return run(
        code,
        np + "\nfrom wheel_robot import wrap_angle, landmark_jacobian",
        "print(observe_landmark(np.zeros(3), [2., 1.]))",
        wheel
      )
    case 50:
      return run(
        code,
        np + "\nfrom wheel_robot import move, motion_jacobian",
        "F, _ = motion_jacobian(state, distance, turn)\nprint(np.allclose(F, numerical_jacobian(lambda x: move(x, distance, turn), state)))",
        wheel
      )
    case 52:
      return run(
        code,
        random +
          "\nfrom wheel_robot import move, motion_jacobian\nmean = np.zeros(3)",
        "print(moved_points.mean(axis=0), sigma_points.mean(axis=0))",
        wheel
      )
    case 62:
      return run(
        code,
        `${np}
from wheel_robot import LANDMARK_R, landmark_jacobian, observe_landmark, wrap_angle
x = np.zeros(3)
P = np.diag([0.05**2, 0.05**2, np.deg2rad(3.)**2])
landmark = np.array([-2., 0.03])
expected = observe_landmark(x, landmark)
H = landmark_jacobian(x, landmark)
K = P @ H.T @ np.linalg.inv(H @ P @ H.T + LANDMARK_R)`,
        "    print(wrap, np.rad2deg(innovation[1]), new_x)",
        wheel
      )
    case 65:
      return browserExample(
        `${random}
from wheel_robot import move, observe_landmark, ekf_predict, ekf_update, LANDMARK_R
landmark = np.array([2.2, 2.6])
state = truth = estimate = np.zeros(3)
P = np.diag([0.01**2, 0.01**2, np.deg2rad(1)**2])
for i in range(100):
    truth = move(truth, 0.1, 0.05)
    d, turn = rng.normal([0.1, 0.05], [0.005, 0.005])
    state = move(state, d, turn)
    estimate, P = ekf_predict(estimate, P, d, turn)
    if i % 5 == 0:
        z = rng.multivariate_normal(observe_landmark(truth, landmark), LANDMARK_R)
        estimate, P, _, _ = ekf_update(estimate, P, z, landmark, LANDMARK_R)
print("True:", truth, "Odometry:", state, "EKF:", estimate)`,
        "MuJoCo 주행 기록 대신 원호 경로와 표지점 하나를 사용해 추측 항법과 확장 칼만 필터(EKF)를 비교합니다.",
        wheel
      )
  }
}

function ros(page) {
  const lessons = {
    18: `for beat in range(1, 6):
    print(0.5 * beat, "s", beat)`,
    28: `velocity = {"linear": {"x": 0.3}, "angular": {"z": 0.5}}
for axis, vector in velocity.items():
    print(axis, vector)`,
    30: `for value in [1, 1.0]:
    print(type(value).__name__, "float:", isinstance(value, float), "converted:", float(value))`,
    33: `for count in range(5):
    voltage = 12.5 - 0.2 * count
    print(f"{voltage:.1f} V", "warning" if voltage < 12.0 else "ok")`,
    38: `import re
for name in ["battery_monitor", "battery-monitor", "robot1/battery_voltage", "2nd_battery"]:
    parts = name.split("/")
    valid = all(re.fullmatch(r"[a-zA-Z_][a-zA-Z0-9_]*", p) for p in parts)
    print(name, "node:", valid and len(parts) == 1, "topic:", valid)`,
    47: `for offer in ["best_effort", "reliable"]:
    for request in ["best_effort", "reliable"]:
        print(offer, request, offer == "reliable" or request == "best_effort")`,
    49: `from collections import deque
for reliability, depth in [("reliable", 10), ("best_effort", 5)]:
    queue = deque(range(15), maxlen=depth)
    print(reliability, depth, list(queue))`,
    56: `def set_motor(request):
    return {"success": True, "enabled": request}
for requested in [True, False]:
    print(set_motor(requested))`,
    60: `limit = 1.0
speed = 0.5
for requested in [0.6, -1., 2., 1.]:
    accepted = 0 < requested <= limit
    if accepted:
        speed = requested
    print(requested, accepted, speed)`,
    68: `for separate in [False, True]:
    motor_ms = [t for t in range(0, 1000, 10) if separate or not 500 <= t < 700]
    print("Separate callbacks:", separate, "maximum gap (ms):",
          max(b - a for a, b in zip(motor_ms, motor_ms[1:])))`,
    73: `stamp = 12_400_000_000
now = 12_700_000_000
print("Measurement delay (s):", (now - stamp) / 1e9)`,
    75: `for step in range(1, 36):
    now_ns = step * 100_000_000
    if now_ns % 1_000_000_000 == 0:
        print("Timer (s):", now_ns / 1e9)`,
    83: `from math import hypot
for goal in [(2., 1.), (3., 4.), (4., 4.)]:
    print(goal, "accept" if hypot(*goal) <= 5 else "reject")`,
    84: `${np}
from point_robot import move
position, goal = np.zeros(2), np.array([2., 1.])
for step in range(100):
    remaining = np.linalg.norm(goal - position)
    if remaining < 0.01:
        break
    position = move(position, 1.5 * (goal - position), 0.1)
print(position, remaining, "success" if remaining < 0.01 else "timeout")`,
    93: `for robot in ["robot1", "robot2"]:
    for node in ["battery_publisher", "battery_monitor"]:
        print(f"/{robot}/{node}", f"/{robot}/battery_voltage")`,
    98: `for gain_arg in ["0.5", "1.5", "3.0"]:
    gain = float(gain_arg)
    print("Gain:", gain, "command:", [gain * error for error in [2.0, 1.0]])`,
    103: `last_warning = -1.0
for i in range(15):
    voltage, t = 12.5 - i*0.1, i*0.1
    if voltage < 11.2:
        print("ERROR", t, voltage)
    elif voltage < 11.8 and t - last_warning >= 0.5:
        print("WARN", t, voltage)
        last_warning = t`,
  }
  const index =
    { 19: 18, 29: 28, 34: 33, 57: 56, 69: 68, 87: 84, 96: 84 }[page] ?? page
  if (lessons[index])
    return browserExample(
      lessons[index],
      "원문은 ROS 2 노드에서 실행합니다. 브라우저에서는 통신 없이 예제의 데이터 처리와 제어 규칙을 실습합니다.",
      index === 84 ? point : undefined
    )
}

// The course's two generated arms have a single serial chain. Extract just
// the joint fields used by urdf_kinematics, without requiring ROS packages.
const readChain = `from types import SimpleNamespace
from xml.etree import ElementTree as ET

def read_chain(text):
    robot = ET.fromstring(text)
    chain = {}
    parent = {}
    for joint in robot.findall("joint"):
        origin = joint.find("origin")
        xyz = list(map(float, origin.get("xyz", "0 0 0").split()))
        rpy = list(map(float, origin.get("rpy", "0 0 0").split()))
        axis = joint.find("axis")
        name = joint.get("name")
        chain[name] = SimpleNamespace(
            type=joint.get("type"),
            axis=None if axis is None else list(map(float, axis.get("xyz").split())),
            origin=SimpleNamespace(xyz=xyz, rpy=rpy))
        parent[joint.find("child").get("link")] = (joint.find("parent").get("link"), name)
    def get_chain(start, end, links=False):
        names = []
        while start != end:
            end, name = parent[end]
            names.append(name)
        return names[::-1]
    return SimpleNamespace(joint_map=chain, get_root=lambda: "base_link", get_chain=get_chain)`

function urdf(page, code) {
  const files = { ...arm, "arm_urdf.py": armURDF }
  const myCobot = { "mycobot_urdf.py": cobot }
  const fk = { ...arm, ...axes, "urdf_kinematics.py": urdfKinematics }
  const setup = `${np}
from rotation_tools import clean
from arm_tools import forward_kinematics
from urdf_kinematics import origin_transform, joint_motion, urdf_forward_kinematics
${readChain}`
  const transform = `${np}
from arm_tools import forward_kinematics, transform, translation
from rotation_tools import Rz, clean`
  const offline = (example, modules) =>
    browserExample(
      example,
      "브라우저에서는 ROS 2와 MuJoCo 없이 로봇 모델의 구조와 좌표 변환을 계산합니다.",
      modules
    )
  switch (page) {
    case 9:
      return offline(
        `from xml.etree import ElementTree as ET
from arm_urdf import URDF
robot = ET.fromstring(URDF())
joint = robot.find("joint")
print(robot.get("name"), [link.get("name") for link in robot.findall("link")])
print(joint.attrib, joint.find("origin").get("xyz"), joint.find("axis").get("xyz"))`,
        files
      )
    case 13:
    case 14:
    case 34:
      return offline(`from xml.etree import ElementTree as ET
xml = """<robot name="two_link_arm">
<link name="base_link"/>
<link name="upper_arm"><inertial><mass value="0.5"/></inertial></link>
<link name="forearm"><inertial><mass value="0.3"/></inertial></link>
<link name="tip"/>
<joint name="shoulder" type="revolute"><parent link="base_link"/><child link="upper_arm"/><origin xyz="0 0 0.05"/></joint>
<joint name="elbow" type="revolute"><parent link="upper_arm"/><child link="forearm"/><origin xyz="0.4 0 0"/></joint>
<joint name="tip_joint" type="fixed"><parent link="forearm"/><child link="tip"/><origin xyz="0.3 0 0"/></joint>
</robot>"""
robot = ET.fromstring(xml)
print(robot.get("name"), [link.get("name") for link in robot.findall("link")])
for mass in robot.findall("link/inertial/mass"):
    print(mass.get("value"), "kg")
for joint in robot.findall("joint"):
    print(joint.get("name"), joint.get("type"), joint.find("origin").get("xyz"),
          joint.find("parent").get("link"), joint.find("child").get("link"))`)
    case 16:
      return run(
        code,
        "from xml.etree import ElementTree as ET",
        `for title, fragment in MISTAKES.items():
    robot = ET.fromstring(f'<robot>{TWO_LINKS}{fragment}</robot>')
    links = {link.get("name") for link in robot.findall("link")}
    joint = robot.find("joint")
    used = {joint.find(tag).get("link") for tag in ("parent", "child")}
    if joint.get("type") == "revolute" and joint.find("limit") is None:
        print(title, "missing limit")
    if used - links:
        print(title, "unknown link", used - links)
    if links - used:
        print(title, "disconnected", links - used)`
      )
    case 21:
    case 22:
      return offline(
        `${np}
${scipy}
from rotation_tools import Rx, Ry, Rz
angles = [10, 20, 30]
reference = Rz(30) @ Ry(20) @ Rx(10)
for order in ["xyz", "XYZ"]:
    matrix = Rotation.from_euler(order, angles, degrees=True).as_matrix()
    print(order, np.allclose(reference, matrix))`,
        axes
      )
    case 37:
      return offline(`for inertia in [0.1, 0.2]:
    torque, time = 0.2, 1.
    print("Angle (rad):", 0.5 * torque / inertia * time**2)`)
    case 38:
      return run(
        code,
        "from arm_tools import EXAMPLE_ARM, TIP_POSITION\nfrom arm_urdf import link, joint",
        "print(URDF())",
        files
      )
    case 39:
      return run(
        code,
        `${np}
${scipy}
from arm_tools import axis_rotation, transform, translation
from types import SimpleNamespace`,
        "joint = SimpleNamespace(type='revolute', axis=[0, 0, 1])\nprint(joint_motion(joint, np.pi / 2).round(3))",
        arm
      )
    case 41:
      return run(
        code,
        setup + "\nfrom arm_urdf import URDF",
        'robot = read_chain(URDF())\nprint(urdf_forward_kinematics(robot, {"joint2": 0.5}, "tip"))',
        { ...fk, ...files }
      )
    case 43:
    case 93: {
      const model =
        page === 93
          ? "from mycobot_urdf import URDF, LIMITS_DEG, dh_forward_kinematics\ntext = URDF()"
          : "from arm_urdf import URDF"
      return {
        prefix: setup + "\n" + model,
        code: code.replace(
          "urdf_parser.URDF.from_xml_string(text)",
          "read_chain(text)"
        ),
        files: { ...fk, ...(page === 93 ? myCobot : files) },
        note: "교안의 직렬 로봇 팔에 필요한 관절 정보를 Python 표준 라이브러리로 읽습니다.",
      }
    }
    case 60:
    case 61:
    case 62:
      return offline(
        `${setup}
from arm_urdf import URDF
robot = read_chain(URDF())
rng = np.random.default_rng(0)
errors = []
for _ in range(20):
    q = rng.uniform(-np.pi, np.pi, 6)
    values = {f"joint{i+1}": angle for i, angle in enumerate(q)}
    T = urdf_forward_kinematics(robot, values, "tip")
    errors.append(np.max(np.abs(T - forward_kinematics(q)[-1])))
print("Maximum FK difference:", max(errors))`,
        { ...fk, ...files }
      )
    case 63:
      return offline(`for gui in [False, True]:
    publisher = "joint_state_publisher_gui" if gui else "joint_state_publisher"
    print(publisher, "-> joint_states -> robot_state_publisher -> tf")`)
    case 69:
    case 70:
      return offline(
        `${transform}
T = transform(Rz(30), [0, 0, 0.05]) @ transform(Rz(45), [0.4, 0, 0]) @ translation([0.3, 0, 0])
print("Tip in base:", clean(T[:3, 3]))
print("Point in base:", clean(T @ [0.1, 0, 0, 1]))`,
        { ...arm, ...axes }
      )
    case 72:
    case 73:
      return offline(
        `${transform}
wrist_camera = transform(Rz(90), [0.04, 0, 0.02])
cup = np.array([0.02, -0.01, 0.25, 1.0])
for angles in [[30, 45, 60, 0, 45, 0], [-20, 30, 70, 0, 60, 0]]:
    base_wrist = forward_kinematics(np.deg2rad(angles))[5]
    print(clean(base_wrist @ wrist_camera @ cup))`,
        { ...arm, ...axes }
      )
    case 74:
      return offline(`from math import sin, cos, radians
for t in [1., 1.25, 1.5, 2., 2.5]:
    if 1 <= t <= 2:
        angle = radians(90 * (t - 1))
        print(t, 0.5*cos(angle), 0.5*sin(angle))
    else:
        print(t, "outside the time buffer")`)
    case 80:
    case 81:
      return offline(
        `${np}
from arm_tools import forward_kinematics
import matplotlib.pyplot as plt
frames = forward_kinematics(np.deg2rad([30, 45, 60, 0, 45, 0]))
points = np.array([np.zeros(3)] + [frame[:3, 3] for frame in frames])
ax = plt.figure().add_subplot(projection="3d")
ax.plot(*points.T, "o-")
ax.set(xlabel="x (m)", ylabel="y (m)", zlabel="z (m)")
ax.set_box_aspect(np.ptp(points, axis=0))`,
        arm
      )
    case 90:
      return run(
        code,
        `${np}
${scipy}
from mycobot_urdf import dh_row, DH_TABLE`,
        "print(next_origin(*DH_TABLE[0]))",
        myCobot
      )
    case 92:
      return run(code, "from mycobot_urdf import URDF", "", myCobot)
    case 97:
    case 98:
      return offline(`${np}
upper, fore = 0.20, 0.18
t = np.linspace(0, 2*np.pi, 73)
x, y, z = 0.22 + 0.08*np.cos(t), 0.08*np.sin(t), 0.05
pan, r, h = np.arctan2(y, x), np.hypot(x, y), z - 0.10
elbow = np.arccos((r**2 + h**2 - upper**2 - fore**2) / (2*upper*fore))
lift = np.arctan2(r, h) - np.arctan2(fore*np.sin(elbow), upper + fore*np.cos(elbow))
radius = upper*np.sin(lift) + fore*np.sin(lift + elbow)
height = upper*np.cos(lift) + fore*np.cos(lift + elbow)
errors = [radius*np.cos(pan)-x, radius*np.sin(pan)-y, height-h]
print("Maximum error (m):", np.abs(errors).max())`)
  }
}

function judging(page, code) {
  if (page === 12)
    return run(
      `def judge_episode(targets, placed, dropped, elapsed_s):
${code.replace(/^/gm, "    ")}`,
      "",
      `targets = {i: i for i in range(10)}
for correct in [8, 9, 10]:
    placed = {i: i for i in range(correct)}
    print(correct, judge_episode(targets, placed, 0, 180.0))`
    )
  const judge =
    page === 13
      ? `def judge_patrol(visited, route, found_err_m, collisions, elapsed_s):
    return (visited == route and all(err <= 0.3 for err in found_err_m)
            and collisions == 0 and elapsed_s <= 120.)`
      : `def judge_pickup(in_bin, collisions, elapsed_s):
    return in_bin >= 4 and collisions == 0 and elapsed_s <= 300.`
  return run(
    code,
    "",
    `for name, test in list(globals().items()):
    if name.startswith("test_"):
        test()
        print(name, "passed")`,
    { "judge.py": judge }
  )
}

// The earlier editions repeat the same exercises under different page numbers.
const hardwarePages = {
  9: 4,
  14: 7,
  27: 18,
  29: 19,
  32: 22,
  34: 24,
  35: 35,
  41: 30,
  42: 31,
  43: 32,
  45: 34,
  47: 36,
  53: 42,
  55: 44,
  59: 47,
  69: 58,
  70: 59,
  71: 60,
  73: 62,
}
const estimationPages = {
  4: 4,
  6: 6,
  8: 8,
  9: 9,
  17: 19,
  21: 23,
  29: 33,
  30: 34,
  31: 35,
  33: 37,
  42: 48,
  43: 49,
  44: 50,
  46: 52,
  54: 62,
  57: 65,
}
const urdfPages = { 28: 90, 30: 92, 31: 93, 37: 97, 38: 98 }

export function robotSlideContext(source) {
  const slide = source.closest(".dk-slide")
  if (!slide || !source.matches(".dk-code > pre[data-lang=python]")) return {}
  const page = Number(slide.id.slice(1))
  const deck = source.ownerDocument.getElementById("site-nav")?.dataset.siteHere
  const code = source.textContent
  switch (deck) {
    case "decks/basics1":
      return basics(page, code) ?? {}
    case "decks/basics2":
      return kinematics(page, code) ?? {}
    case "decks/est":
      return estimation(page, code) ?? {}
    case "decks/est0":
      return estimation(estimationPages[page], code) ?? {}
    case "decks/hw":
      return hardware(page, code) ?? {}
    case "decks/hw2":
      return hardware(hardwarePages[page], code) ?? {}
    case "decks/mujoco":
      if (page === 16) return run(code, np + "\nq = np.deg2rad(90)")
      return simulation(page) ?? {}
    case "decks/ros2":
      return ros(page) ?? {}
    case "decks/urdf":
      return urdf(page, code) ?? {}
    case "decks/urdf28":
      return urdf(urdfPages[page], code) ?? {}
    case "decks/team3":
      return judging(page, code)
    case "decks/team4":
      return browserExample(
        `masses = {f"bottle_{i}": 0.3 for i in range(10)}
bottles = [name for name in masses if name.startswith("bottle_")]
print(len(bottles), round(sum(masses[name] for name in bottles), 3))`,
        "실제 MuJoCo 장면 파일 대신 교안의 병 이름과 질량으로 검산합니다."
      )
    default:
      return {}
  }
}
