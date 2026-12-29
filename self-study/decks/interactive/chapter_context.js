// Keep the textbook source in its original <pre>. A browser exercise replaces
// only the initial draft where the lesson uses hardware or a native runtime.
// A quoted block can be both an editable example and setup for the next block.
export function sourceText(block) {
  if (!block.querySelector(".ln")) return block.textContent
  const copy = block.cloneNode(true)
  copy.querySelectorAll(".ln").forEach((line) => line.remove())
  return copy.textContent
}

const numpy = "import numpy as np"
function exercise(needs, alternative) {
  return {
    alternative,
    note:
      "원문 실행에는 " +
      needs +
      " 환경이 필요합니다. 브라우저에서는 아래 예제로 핵심 계산을 실습합니다.",
  }
}
const physics = (code) => exercise("MuJoCo", code)
const ros = (code) => exercise("ROS 2", code)
const torch = (code) => exercise("PyTorch", code)
const dataNote =
  "외부 기록 파일 대신 준비 코드에서 만든 예제 데이터를 사용합니다."
const setup = (prefix, note) => ({ prefix, note })
const sample = (code, note) => ({ code, note })

// Resolve named helpers across folders only for the lessons that share them.
function include(name) {
  const script = document.querySelector(
    'script[data-code-src$="/' + name + '"]'
  )
  return script?.textContent.trimStart()
}

const arm = `from math import cos, sin, radians
q1, q2 = map(radians, [30, 45])
x = 0.30*cos(q1) + 0.25*cos(q1+q2)
y = 0.30*sin(q1) + 0.25*sin(q1+q2)
print("tip (m)", round(x, 4), round(y, 4))`
const rotation = `from math import sin, cos, radians
a = radians(30)
x, y = 0.3, 0.1
print("rotated", x*cos(a)-y*sin(a), x*sin(a)+y*cos(a))`
const flowStep = `noise, actions = 2.0, 0.0
t, dt = 0.5, 0.25
pred_velocity = actions - noise
`
const chainRule = `a, b, c, f = 2.0, -3.0, 10.0, -2.0
d = a * b + c
L = d * f
# Walk back from L: each gradient is the one behind it times the local gradient.
grad_f, grad_d = d, f
grad_c = grad_d
grad_a, grad_b = grad_d * b, grad_d * a
print("L", L)
print("gradients a b c f:", grad_a, grad_b, grad_c, grad_f)`
const trainingLoop = `import random
from math import exp, log
random.seed(0)
data = [(x / 10, int(x > 0)) for x in range(-20, 21) if x]
w, b, lr = 0.0, 0.0, 0.5
for epoch in range(5):
    random.shuffle(data)
    total = 0
    for start in range(0, len(data), 8):
        batch = data[start:start + 8]
        grad_w = grad_b = 0  # forget the gradients of the last step
        for x, y in batch:
            p = 1 / (1 + exp(-(w * x + b)))  # forward pass
            total -= log(p if y else 1 - p)
            grad_w += (p - y) * x / len(batch)  # backward pass
            grad_b += (p - y) / len(batch)
        w -= lr * grad_w  # change the parameters
        b -= lr * grad_b
    print("epoch", epoch + 1, "mean loss", round(total / len(data), 4))`
const attention = `import numpy as np
Q = np.array([[0, 1], [1, 0], [-1, 1]])
K = np.array([[1, 0], [0, 1], [1, -1]])
V = np.array([[1, 0], [1, 1], [0, -1]])
scores = Q @ K.T / np.sqrt(K.shape[1])
weights = np.exp(scores)
weights /= weights.sum(axis=1, keepdims=True)
print("weights", weights.round(4), sep="\\n")
print("output of the third token", (weights @ V)[2].round(4))`
const patchTokens = `import numpy as np
image = np.zeros((3, 224, 224))
size = 16
rows = image.shape[1] // size
patches = image.reshape(3, rows, size, rows, size)
patches = patches.transpose(1, 3, 0, 2, 4).reshape(rows * rows, -1)
print("patches", patches.shape)
E = np.zeros((patches.shape[1], 768))  # learned in the real model
print("tokens", (patches @ E).shape)`
const pendulum = `from math import sin, radians, degrees
q, v, dt = radians(30), 0, 0.002
for step in range(1000):
    v -= 9.81 / 0.5 * sin(q) * dt
    q += v * dt
    if step % 200 == 0:
        print(round((step+1)*dt, 3), round(degrees(q), 3))`
const pd = `q, v, target, dt = 0, 0, 1, 0.002
kp, kd = 40, 4
for step in range(1000):
    torque = kp*(target-q) - kd*v
    v += torque * dt
    q += v * dt
    if step % 200 == 0:
        print(step, round(q, 4), round(torque, 4))`
const fall = `for dt in (0.1, 0.01, 0.001):
    speed = distance = 0
    for step in range(round(1/dt)):
        speed += 9.81*dt
        distance += speed*dt
    print(dt, distance, "error", abs(distance-9.81/2))`
const contact = `height, speed, dt = 1, 0, 0.002
restitution = 0.7
for step in range(1000):
    speed -= 9.81 * dt
    height += speed * dt
    if height < 0:
        height = 0
        speed *= -restitution
        print("contact", round((step+1)*dt, 3), round(speed, 3))
        if speed < 0.1:
            break`
const frames = `fps, dt = 30, 0.002
for frame in range(6):
    step = round(frame / (fps*dt))
    print("frame", frame, "simulation time", step*dt)`
const model = `from xml.etree import ElementTree as ET
xml = '<mujoco><worldbody><body pos="0 0 1"><freejoint/><geom type="sphere" size="0.1"/></body></worldbody></mujoco>'
body = ET.fromstring(xml).find("worldbody/body")
print("position", body.get("pos"))
print("shape", body.find("geom").attrib)`
function dynamics(file, n) {
  if (file && !/^(b\d|v\d|test_)/.test(file)) return
  if (
    /hello|first_scene|model_data|default_asset/.test(file) ||
    [1, 3, 4].includes(n)
  )
    return physics(model)
  if (/geom_mass/.test(file))
    return physics(`from math import pi
radius, density = 0.1, 1000
print("mass (kg)", density*4*pi*radius**3/3)`)
  if (/slope/.test(file))
    return physics(`from math import sin, radians
for angle in (5, 15, 30):
    print(angle, "acceleration", 9.81*sin(radians(angle)))`)
  if (/free_fall|step_forward|timestep|integrators|speed/.test(file))
    return physics(fall)
  if (/contacts|bounce|arm_push/.test(file) || [9, 12].includes(n))
    return physics(contact)
  if (/frames|render/.test(file) || n === 6) return physics(frames)
  if (/actuator|position_kp|control_loop/.test(file) || n === 7)
    return physics(pd)
  if (/arm_/.test(file) || [10, 11].includes(n)) return physics(arm)
  if (/pose_read|gyro|sensors/.test(file) || [5, 8].includes(n))
    return physics(rotation)
  if (/joint_types/.test(file))
    return physics(`for name, qpos, dof in [("hinge",1,1), ("ball",4,3), ("free",7,6)]:
    print(name, "position values", qpos, "velocity values", dof)`)
  return physics(pendulum)
}

const pointMotion = `goal, dt = 2.0, 0.1
for gain in (0.5, 1.5, 12.0):
    x = 0
    for tick in range(10):
        velocity = gain * (goal-x)
        x += velocity * dt
        print(gain, tick, round(x, 4))`
const messages = `from collections import deque
queue = deque(maxlen=3)
for seq in range(6):
    queue.append((seq, round(1 - 0.05*seq, 2)))
print("kept messages", list(queue))
while queue:
    seq, level = queue.popleft()
    print(seq, "battery", level)`
function nodes(file, n) {
  if (file === "lockstep_replay.py")
    return { files: { "pointbot.py": include("pointbot.py") } }
  if (file === "b23_practice_plot_host.py")
    return setup(
      `import numpy as np
for gain in (0.5, 1.5, 12.0):
    x = np.zeros(2)
    path = [x]
    for _ in range(40):
        x = x + gain*0.1*(np.array([2.,1.])-x)
        path.append(x)
    np.savetxt(f"path_gain_{gain}.csv", path, delimiter=",", header="x,y")`,
      dataNote
    )
  if (/b01_one_program|extra_calcs|pointbot/.test(file)) return
  if (/motor_/.test(file) || n === 2)
    return ros(`def set_motor(enabled):
    return {"success": True, "message": "on" if enabled else "off"}
for request in (True, False):
    print(request, set_motor(request))`)
  if (/move_(client|server)/.test(file))
    return ros(`target = 1
for tick in range(11):
    remaining = target - tick*0.1
    print("feedback", round(remaining, 2))
print("reached", abs(remaining) < 0.01)`)
  if (/stamp|sim_time|executor/.test(file))
    return ros(`for tick in range(12):
    sec, ns = divmod(tick*100_000_000, 1_000_000_000)
    print(tick, sec, ns)`)
  if (/sensor|simulator|judge|log_node|point_robot|bag_view/.test(file))
    return ros(pointMotion)
  if (/speed_limiter/.test(file))
    return ros(`limit = 0.5
for speed in (-1.0, 0.3, 0.9):
    print(speed, max(-limit, min(limit, speed)))`)
  if (/name_rule|launch|first_node/.test(file) || [1, 3, 4].includes(n))
    return ros(`namespace, node = "/robot", "sensor"
for topic in ("battery", "/battery", "~/battery"):
    full = topic.replace("~", namespace + "/" + node) if topic.startswith(("/", "~")) else namespace + "/" + topic
    print(topic, full)`)
  return ros(messages)
}
function models(file, n) {
  if (file === "b20_tf_plot_host.py")
    return setup(
      `import numpy as np
poses = np.tile(np.eye(4), (8, 1, 1))
poses[:, :3, 3] = [[0,0,0],[0,0,.1],[0,0,.2],[.1,0,.2],[.2,0,.2],[.25,0,.2],[.25,0,.15],[.25,0,.1]]
np.save("arm6_tf.npy", poses)`,
      dataNote
    )
  if (file === "b23_trace_plot_host.py")
    return setup(
      `import numpy as np
rows = []
for q in np.linspace(0, np.pi/2, 61):
    points = [[r*np.cos(q), r*np.sin(q), .1] for r in [0,.05,.15,.25,.3]]
    rows.append([q,0,0,*np.ravel(points)])
np.savetxt("trace.csv", rows, delimiter=",")`,
      dataNote
    )
  if (n === 1) return setup("RADIUS = 0.03")
  if (n === 2)
    return setup(
      numpy +
        "\nfrom scipy.spatial.transform import Rotation\nfrom urdf_kinematics import transform"
    )
  if (n === 4)
    return setup(
      "from scipy.spatial.transform import Rotation\nfrom mycobot_urdf import dh_row"
    )
  if (/inertia|torque|so101_calc|lab25/.test(file))
    return exercise(
      "로봇 모델 분석",
      `mass, length, radius = 1, 0.3, 0.03
print("Ixx", mass*(3*radius**2+length**2)/12)
print("Izz", mass*radius**2/2)
print("gravity torque (horizontal)", mass*9.81*length/2)`
    )
  if (/b0[134]_|b09_|xacro/.test(file) || n === 5)
    return exercise(
      "URDF 파서",
      `from xml.etree import ElementTree as ET
robot = ET.fromstring('<robot name="arm"><link name="base"/><link name="arm"/><joint name="j1" type="revolute"><parent link="base"/><child link="arm"/></joint></robot>')
links = {link.get("name") for link in robot.findall("link")}
for joint in robot.findall("joint"):
    for end in ("parent", "child"):
        link = joint.find(end).get("link")
        print(end, link, link in links)`
    )
  if (/mujoco|render_28|mesh_convert|make_figures|mycobot_dh/.test(file))
    return exercise("로봇 모델과 3D 렌더링", arm)
  if (
    /^(b(05|13|15|16|17|18|19|22)_|lab2|tf_tools|arm_view)/.test(file) ||
    n === 3
  )
    return ros(rotation)
}

// The virtual servo already models timing, packet loss, checksums and physics.
// Pass packets through memory synchronously instead of opening a POSIX pty.
function virtualPort(files) {
  files["fake_servo.py"] = files["fake_servo.py"]
    .replace(
      /        self\._master_fd,[\s\S]*?    def _handle/,
      `        self.port_name = self
        self.buffer = b""

    def reset_input_buffer(self):
        self.buffer = b""

    def read(self, size):
        part, self.buffer = self.buffer[:size], self.buffer[size:]
        return part

    def write(self, packet):
        self.buffer += self._handle(packet)
        return len(packet)

    def _handle`
    )
    .replace(
      /        while True:[\s\S]*$/,
      `        for _ in range(round(seconds / PHYSICS_DT)):
            for servo in self.servos.values():
                servo.step(PHYSICS_DT)
`
    )
  files["servo_bus.py"] = files["servo_bus.py"]
    .replace("import serial\n", "")
    .replace("serial.Serial(port, baudrate, timeout=timeout)", "port")
}

function hardware(file, n, code) {
  if (file === "b09_pty.py" || n === 8)
    return exercise(
      "직렬 포트",
      `from io import BytesIO
port = BytesIO()
port.write(bytes([0xff,0xff,1,2,1,0xfb]))
port.seek(0)
packet = port.read(6)
print(packet.hex(" "), "checksum", sum(packet[2:]) % 256 == 255)`
    )
  if (file === "first_connection.py")
    return exercise(
      "myCobot과 연결된 Python",
      include("b23_mycobot_first_dry.py")
    )
  if (n === 18)
    return setup(
      numpy +
        `\ndef read_registers(address, size):
    return bytes.fromhex("0000 2000 376d")[:size]`,
      dataNote
    )
  if (n === 6) return setup("servo_count = 6")
  if ([2, 3, 4, 5, 7, 9, 10, 11, 13, 15].includes(n)) return setup(numpy)
  if (
    ![12, 14, 16, 17, 21, 22, 23].includes(n) &&
    !/^(servo_bus|virtual_arm|b1[2467]_|b(19|20|21)_|lab(23[ac]|24[ab]|25[ab])_)/.test(
      file
    )
  )
    return
  const note =
    "브라우저에서는 가상 서보와 메모리로 패킷을 주고받습니다. 실제 직렬 포트는 열지 않습니다."
  const prepare = (task) => virtualPort(task.files)
  if (file === "servo_bus.py") {
    const files = {
      "fake_servo.py": include("fake_servo.py"),
      "servo_bus.py": code,
    }
    virtualPort(files)
    return { code: files[file], prepare, note }
  }
  if (n === 14 || n === 16 || n === 22 || n === 23) {
    const names = {
      14: "b14_calibrate.py",
      16: "b16_loop.py",
      22: "b20_so101_move.py",
      23: "b21_so101_faults.py",
    }
    return { code: include(names[n]), prepare, note }
  }
  const prefix =
    n === 12 || n === 17
      ? `import feetech as ft
from fake_servo import FakeBus, FakeServo, VirtualClock
from servo_bus import ServoBus, CommError`
      : n === 21
        ? "import virtual_arm"
        : ""
  return { prefix, prepare, note }
}

const fusion = `gyro = [0.1, 0.2, 0.1, 0]
measured = [0.002, 0.004, 0.003, 0.006]
for alpha in (0.5, 0.9, 0.98):
    angle = 0
    for rate, tilt in zip(gyro, measured):
        angle = alpha*(angle + 0.01*rate) + (1-alpha)*tilt
    print(alpha, round(angle, 6))`
const kalman = `x, p, q, r = 0, 1, 0.01, 0.04
for z in (1.1, 1.0, 0.9, 1.1):
    p += q
    gain = p/(p+r)
    x += gain*(z-x)
    p *= 1-gain
    print("gain, estimate, variance", round(gain, 4), round(x, 4), round(p, 4))`
const landmark = `from math import hypot, atan2, cos, sin
x, y, theta = 0, 0, 0
landmark = 3.5, 2.0
for step in range(5):
    x += 0.2*cos(theta)
    y += 0.2*sin(theta)
    theta += 0.1
    dx, dy = landmark[0]-x, landmark[1]-y
    print("range, bearing", round(hypot(dx,dy), 4), round(atan2(dy,dx)-theta, 4))`
function estimation(file, n) {
  if (n === 3)
    return setup(
      numpy +
        "\ng = 9.81\ntrue_pitch = np.deg2rad(20)\naccel_noise = 0.5\nrng = np.random.default_rng(0)"
    )
  if (/^(b0[1267]_|tilt_plate|b12_)/.test(file) || [1, 2, 5, 7].includes(n))
    return physics(fusion)
  if (
    /^(wheel_scene|ekf_tools|b18_|b2[012]_)/.test(file) ||
    [20, 21, 22, 23, 24, 25].includes(n)
  )
    return physics(landmark)
  if (file) return
  if (n === 4)
    return setup(
      numpy +
        `\nmean1, std1, mean2, std2 = 10, 2, 15, 3
def normal_pdf(x, mean, std):
    return np.exp(-0.5*((x-mean)/std)**2)/(np.sqrt(2*np.pi)*std)`
    )
  if (n === 12)
    return setup(
      numpy +
        "\nfrom cv_data import DT, MEASUREMENTS, constant_velocity_model\nfrom kalman_tools import predict, update"
    )
  if ([13, 17, 18, 19].includes(n))
    return exercise("센서 기록과 필터 모듈이 있는 Python", kalman)
  return setup(numpy + "\nrng = np.random.default_rng(0)")
}
const pixels = `f, cx, cy = 415.7, 320, 240
for u,v,z in [(320,240,1), (40,420,0.8), (560,330,2)]:
    x, y = (u-cx)*z/f, (v-cy)*z/f
    print("xyz", round(x,3), round(y,3), z)
    print("uv", round(f*x/z+cx), round(f*y/z+cy))`
const depth = `f, baseline = 415.7, 0.06
for disparity in (10, 20, 40):
    z = f*baseline/disparity
    print("depth", round(z, 3), "1 px error", round(z-f*baseline/(disparity+1), 4))`
const detect = `detections = [("cup",0.94), ("bottle",0.7), ("box",0.33)]
for threshold in (0.5, 0.8):
    print(threshold, [label for label, score in detections if score >= threshold])`
const colors = `import numpy as np
hsv = np.array([[0,220,200], [60,200,180], [179,200,230], [0,0,80]])
h, s, v = hsv.T
red = ((h <= 8) | (h >= 170)) & (s >= 120) & (v >= 40)
print("red pixels", np.flatnonzero(red))`
function vision(file, n) {
  if (
    file &&
    /^(rotation_tools|b02_|color_finder|object_locator|mycobot_urdf)/.test(file)
  )
    return
  if (n === 3) return setup(numpy)
  if (n === 7)
    return setup(
      numpy +
        `\npoints_camera = np.array([[[0.,0.,1.],[0.01,0.,1.]]])
T = np.eye(4)
T[:3,3] = [0.1,0.2,0.3]`,
      dataNote
    )
  if ([4, 9, 10, 15].includes(n))
    return setup(numpy + "\nHEIGHT, WIDTH = 480, 640")
  if (n === 16 || file.startsWith("b18_")) return torch(detect)
  if ([8, 14].includes(n) || /depth|stereo|aruco_distance/.test(file))
    return physics(depth)
  if ([11, 17].includes(n) || /hsv|contours|practice/.test(file))
    return physics(colors)
  if (/hand_eye|real_calib|fake_calib|to_robot/.test(file))
    return exercise("카메라와 로봇을 연결한 Python", rotation)
  return physics(pixels)
}
const keypoints = `from math import hypot, acos, degrees
shoulder, elbow, wrist = (10,10), (40,10), (40,35)
a, b = [[p[i]-elbow[i] for i in (0,1)] for p in (shoulder,wrist)]
cosine = sum(x*y for x,y in zip(a,b))/(hypot(*a)*hypot(*b))
print("elbow (deg)", degrees(acos(max(-1, min(1, cosine)))))`
function pose(file, n) {
  if (/^(b02_|pose_model|b0[5678]_|b15_)/.test(file) || [4, 5].includes(n))
    return torch(keypoints)
  if (file.startsWith("b17_")) return physics(arm)
  if (file || n === 1) return
  if (n === 13)
    return setup(
      numpy +
        `\nimport cv2
from skeleton_tools import INDEX
points = np.array([[40,40],[34,35],[46,35],[26,40],[54,40]])
result = {"keypoint_scores": [np.ones(5)]}
image = np.random.default_rng(0).integers(0,256,(80,80,3),dtype=np.uint8)`,
      dataNote
    )
  if (n === 14) return setup(numpy + "\nfrom camera_tools import make_camera")
  if (n === 12)
    return setup(
      numpy +
        "\nUPPER_ARM, FOREARM = 0.3, 0.25\nUPPER_ARM_LENGTH, FOREARM_LENGTH = 0.30, 0.27"
    )
  return setup(numpy)
}
const scan = `from math import sin, cos, radians
x, y, heading = 1, 2, 30
for direction, distance in [(0, 2), (45, 1.5), (90, 1)]:
    angle = radians(heading + direction)
    print("map point", round(x+distance*cos(angle), 3), round(y+distance*sin(angle), 3))`
const icp = `import numpy as np
from icp_tools import best_fit_transform
source = np.array([[0.,0.],[0.,1.],[1.,0.],[1.,1.]])
target = source + [0.2, -0.1]
print("transform", best_fit_transform(source,target).round(4))`
const grid = `from math import exp, log
for observations in ("OOOOO","FFFFF","FFOOFFF"):
    score = 0
    for obs in observations:
        p = 0.7 if obs == "O" else 0.3
        score += log(p/(1-p))
    print(observations, round(1/(1+exp(-score)), 4))`
const particles = `from math import exp
measured, sigma = 1.0, 0.3
ranges = [0.6,1,1.5]
weights = [exp(-0.5*((z-measured)/sigma)**2) for z in ranges]
print("posterior", [round(w/sum(weights),4) for w in weights])`
function mapping(file, n) {
  if (
    file &&
    /^(b01_|pose_tools|icp_tools|b07_|grid_tools|b12_|particle_tools|pose_graph|b18_|slam_lab|c01_|c05_)/.test(
      file
    )
  )
    return
  if ([1, 2, 4, 8, 9, 14, 15, 18, 22].includes(n)) return setup(numpy)
  if (n === 10)
    return setup(
      numpy +
        `\nfrom pose_tools import pose_matrix, transform_points
from icp_tools import best_fit_transform
rng = np.random.default_rng(0)`
    )
  if (n === 16)
    return setup(`from grid_tools import log_odds, to_probability
OCCUPIED_EVIDENCE = log_odds(0.7)
FREE_EVIDENCE = log_odds(0.3)
history = []`)
  if (n === 23)
    return setup(
      numpy +
        `\nfrom pose_graph import optimize_graph
from pose_tools import compose_pose
initial_poses = [np.zeros(3)]
for z in [[1,0,0],[1,0,np.pi/2]] * 4:
    initial_poses.append(compose_pose(initial_poses[-1], np.array(z)))
initial_poses = np.array(initial_poses)`
    )
  if (/replay_node/.test(file)) return ros(scan)
  if (/icp|pairs|scan_odometry/.test(file) || [11, 12, 13].includes(n))
    return {
      ...physics(icp),
      files: {
        "icp_tools.py": include("icp_tools.py"),
        "pose_tools.py": include("pose_tools.py"),
      },
    }
  if (/grid|map/.test(file) || [17, 25].includes(n)) return physics(grid)
  if (/particle|mcl|kidnap/.test(file) || [19, 20, 21].includes(n))
    return physics(particles)
  if (/optimize|loop/.test(file) || n === 24)
    return physics(`from math import hypot
positions = [(0,0),(2,0),(2,2),(0,2),(0.3,0.2)]
for i,(x,y) in enumerate(positions[1:], 1):
    if hypot(x,y) < 1:
        print("loop candidate", i, round(hypot(x,y), 3))`)
  return physics(scan)
}
function control(file, n) {
  if (
    file &&
    /^(b01_|pid|step_metrics|practical_pid|b12_|frame_tools)/.test(file)
  )
    return
  if (n === 1) return setup(numpy + "\nfrom scipy.optimize import brentq")
  if (n === 10) return setup("ki, kd = 30, 5.7")
  if ([3, 4, 11, 19, 20, 24].includes(n))
    return setup(numpy + "\nfrom collections.abc import Callable")
  if (/arm|coupling|practice/.test(file) || [21, 22, 23, 25].includes(n))
    return physics(arm)
  if (/gravity|bias|feedforward/.test(file) || [17, 18].includes(n))
    return physics(`from math import radians, sin
for angle in (0,30,60,90,150):
    print(angle, "gravity compensation", 1*9.81*0.5*sin(radians(angle)))`)
  if (/pendulum_scene/.test(file) || n === 2) return physics(pendulum)
  const gains =
    /p_only|p_equals/.test(file) || [5, 6].includes(n)
      ? [15, 0, 0]
      : /add_d/.test(file) || n === 7
        ? [30, 0, 5.7]
        : [30, 10, 5.7]
  const period = /period|tick/.test(file) || n === 9 ? 0.04 : 0.01
  const limit = /windup/.test(file) || n === 12 ? 6 : 40
  const noise = /noise/.test(file) || n === 14 ? 0.01 : 0
  return physics(`from math import sin
kp, ki, kd = ${gains.join(", ")}
limit, dt = ${limit}, ${period}
q = v = integral = 0
for k in range(round(4/dt)):
    measured = q + ${noise}*sin(k)
    error = 1-measured
    request = kp*error + ki*integral - kd*v
    torque = max(-limit, min(limit, request))
    if torque == request:
        integral += error*dt
    v += (torque-4.905*sin(q))*dt/0.2515
    q += v*dt
    if k % 5 == 0:
        print(round(k*dt, 3), round(q, 4), round(torque, 4))`)
}

const bfs = `from collections import deque
start = (0,0)
grid = ["...",".#.","..."]
n_rows, n_cols = len(grid), len(grid[0])`
function planning(n, code) {
  if (n === 12)
    return physics(`from math import hypot
radius, margin = 0.045, 0.03
for x, y in [(0.4, 0.2), (0.4, 0.14)]:
    distance = hypot(x-0.4, y-0.12) - radius
    print(round(distance,3), "collision", distance < margin)`)
  if (n === 5) return setup(bfs)
  if (n === 2)
    return setup(numpy + "\nfrom scipy import ndimage\nRESOLUTION = 0.05")
  if (n === 7)
    return sample(
      `${numpy}
import heapq
def passable_neighbors(passable, cell):
    for dr,dc in [(1,0),(0,1)]:
        neighbor = (cell[0]+dr, cell[1]+dc)
        if all(i < 3 for i in neighbor) and passable[neighbor]:
            yield neighbor, 1.0
passable = np.ones((3,3), dtype=bool)
cost = np.full((3,3), np.inf)
cell, method, heap, parent = (0,0), "Dijkstra", [], {}
weight, goal = 1.0, (2,2)
def heuristic(cell,goal):
    return sum(abs(x-y) for x,y in zip(cell,goal))
cost[cell] = 0
${code.replace(/^ {8}/gm, "")}
print(heap)`,
      "탐색 반복문의 한 단계를 3×3 격자에서 실행합니다."
    )
  if (n === 9)
    return sample(
      `${bfs}
steps = {start:0}
queue = deque([start])
while queue:
    r,c = queue.popleft()
    for dr,dc in [(1,0),(0,1),(-1,0),(0,-1)]:
        i,j = r+dr,c+dc
        if 0<=i<n_rows and 0<=j<n_cols and grid[i][j]!="#" and (i,j) not in steps:
            steps[i,j] = steps[r,c]+1
            queue.append((i,j))
print(steps)`,
      "이동 비용이 모두 1인 격자에서 시작점까지의 거리를 계산합니다."
    )
  return setup(numpy + "\nfrom collections.abc import Callable")
}
function navigation(n, code, blocks) {
  const prefix = [
    numpy,
    blocks[0],
    blocks[2],
    `pose = np.zeros(3)
vs = np.array([0.1, 0.3, 0.5])
omegas = np.array([-0.3, 0, 0.3])
goal_point = np.array([1.,0.])
obstacle_points = np.array([[0.85, 0.1]])`,
  ].join("\n")
  if (n === 3)
    return { prefix, code: code.replace(/^ {4}/gm, "") + "\nprint(feasible)" }
  if (n === 4)
    return {
      prefix: prefix + "\n" + blocks[3].replace(/^ {4}/gm, ""),
      code:
        code.replace(/^ {4}/gm, "").replace(/^return /m, "result = ") +
        "\nprint(result)",
      note: "함수의 반환값을 result에 저장해 확인합니다.",
    }
  return setup(numpy + (n === 0 ? "" : "\n" + blocks[0]))
}

const advantages = `rewards, values = [1., 0., 1.], [0.8, 0.6, 0.5, 0.]
gamma, lam = 0.99, 0.95
adv = 0
for t in reversed(range(len(rewards))):
    delta = rewards[t]+gamma*values[t+1]-values[t]
    adv = delta+gamma*lam*adv
    print(t, round(adv, 4), round(values[t]+adv, 4))`
const policy = `from math import exp
for log_old, log_new, advantage in [(-0.8,-0.5,1),(-0.4,-0.9,-1)]:
    ratio = exp(log_new-log_old)
    clipped = max(0.8, min(1.2, ratio))
    print("ratio", round(ratio,4), "loss", -min(ratio*advantage, clipped*advantage))`
function learning(n, code) {
  if (n === 1) return setup(numpy)
  if (n === 2)
    return sample(
      `${numpy}
rng = np.random.default_rng(0)
start, epsilon, learning_rate, gamma = 0, 0.2, 0.1, 0.9
Q = np.zeros((3,4))
def one_step(cell,action):
    nxt = max(0, min(2, cell + [1,-1,0,0][action]))
    return nxt, (1 if nxt == 2 else -0.1), nxt == 2
${code}
print(Q.round(3))`,
      "세 칸짜리 경로에서 Q 학습을 실행합니다."
    )
  if (n === 3)
    return torch(`import numpy as np
rng, mean = np.random.default_rng(0), 0
for step in range(200):
    actions = rng.normal(mean, 0.5, 16)
    rewards = -(actions-1)**2
    mean += 0.05*np.mean(rewards*(actions-mean)/0.5**2)
print("mean", round(mean,3))`)
  if ([4, 5].includes(n)) return torch(advantages)
  if ([6, 19, 20].includes(n)) return torch(policy)
  if (n === 7 || n === 21 || n === 22)
    return exercise("Gymnasium과 물리 시뮬레이터", pendulum)
  if (n === 8)
    return torch(`from math import tanh
for weight in [1.0,1.0000001]:
    action = 0.1
    for _ in range(20):
        action = tanh(weight*action)
    print(weight,action)`)
  if ([12, 13, 23].includes(n))
    return torch(`from zipfile import ZipFile
from struct import pack, unpack
with ZipFile("policy.zip", "w") as f:
    f.writestr("weights", pack("<2f", 0.25, -0.5))
with ZipFile("policy.zip") as f:
    print(f.namelist(), unpack("<2f", f.read("weights")))`)
  if ([14, 15, 24].includes(n))
    return torch(`from math import tanh
state, weights = [0.5,-0.2],[1.0,-2.0]
assert len(state) == len(weights)
z = sum(x*w for x,w in zip(state,weights))
print("linear",z,"tanh",tanh(z))`)
  return torch(`import json
state = {"weight":[0.1,0.3],"bias":0.05,"step":40}
with open("state.json", "w") as f:
    json.dump(state, f)
with open("state.json") as f:
    restored = json.load(f)
assert restored == state
print(restored, "parameters", len(restored["weight"])+1)`)
}

export function chapterContext(page, source, original) {
  const file =
    source.closest("[data-file]")?.dataset.file.split("/").pop() || ""
  const snippets = file
    ? []
    : Array.from(
        document.querySelectorAll(
          ".snip > pre[data-lang=python], .snip > pre:not([data-lang]):not(.out):has(>code)"
        )
      )
  const n = file ? -1 : snippets.indexOf(source) + 1
  switch (page) {
    case "day2":
      if (file === "b20_frames_plot.py")
        return { files: { "rotation_tools.py": include("rotation_tools.py") } }
      if (file.startsWith("b01_"))
        return sample(
          original.replace(
            /^solutions = .*$/m,
            `a, b = np.meshgrid(angles, angles, indexing="ij")
mask = np.linalg.norm(tip(a, b) - target[:, None, None], axis=0) < 0.005
solutions = list(zip(a[mask], b[mask]))`
          ),
          "같은 129,600가지 조합을 NumPy 배열로 한꺼번에 계산합니다."
        )
      if (file.startsWith("b23_") || file.startsWith("b24_"))
        return physics(arm)
      break
    case "ch4":
      return dynamics(file, n)
    case "ch5":
      return nodes(file, n)
    case "ch6":
      return models(file, n)
    case "ch7":
      return hardware(file, n, original)
    case "ch8":
      return estimation(file, n)
    case "ch9":
      return vision(file, n)
    case "ch10":
      return pose(file, n)
    case "ch11":
      return mapping(file, n)
    case "ch12":
      return control(file, n)
    case "ch13":
      return planning(n, original)
    case "ch17":
      return learning(n, original)
    case "ch19":
      // The three lines of GR00T continue the worked example above them.
      if (original.startsWith("noisy_trajectory")) return setup(flowStep)
      break
    case "nn":
      if (original.includes("requires_grad=True")) return torch(chainRule)
      if (original.startsWith("for x, y in loader")) return torch(trainingLoop)
      break
    case "transformer":
      if (original.includes("scaled_dot_product")) return torch(attention)
      if (original.includes("nn.Conv2d")) return torch(patchTokens)
      break
    case "team":
      if (original.includes("import mujoco")) return physics(arm)
      if (
        /rclpy|from .* import/.test(original) &&
        !original.includes("Success condition")
      )
        return ros(pointMotion)
      break
    case "depth":
      return setup(numpy)
    case "cone":
      return physics(`friction, mass = 0.4, 0.3
for force in (2, 4, 6):
    print(force, "slips", 2*friction*force < mass*9.81)`)
    case "dwa":
      return navigation(n - 1, original, snippets.map(sourceText))
  }
}
