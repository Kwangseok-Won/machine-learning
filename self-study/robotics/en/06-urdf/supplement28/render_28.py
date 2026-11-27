# English rewrite of the course repository file src/06-urdf/로봇 기초 5일차 28보강 코드/렌더_28.py (instructor figure tool for the session-28 supplement deck, untracked in the course repository, file time 2026-11-22; not in the textbook repository)
"""Draw the two robots with MuJoCo and save them as PNG (EGL offscreen).
- SO-101: TheRobotStudio/SO-ARM100 Simulation/SO101 (Apache-2.0)
- myCobot 280 M5: elephantrobotics/mycobot_ros2 mycobot_description (BSD-2-Clause)
Projects the joint axis positions to screen coordinates so that labels can be attached.

Setup (once): git clone https://github.com/TheRobotStudio/SO-ARM100 /tmp/soarm
              git clone https://github.com/elephantrobotics/mycobot_ros2 /tmp/myros2
              python mycobot_mesh_convert.py   (DAE -> STL, the mycobot/ folder)
Linux without a display: MUJOCO_GL=egl. Windows runs without that line."""
import os, re
import sys
if sys.platform.startswith('linux'): os.environ.setdefault('MUJOCO_GL', 'egl')
import mujoco, numpy as np
from PIL import Image

def cam_project(m, d, cam, W, H, p):  # noqa: N803
    """Turn the world point p into free-camera screen pixels (x, y)."""
    # camera position and orientation: lookat, distance, azimuth, elevation
    az, el = np.radians(cam.azimuth), np.radians(cam.elevation)
    fwd = np.array([np.cos(el)*np.cos(az), np.cos(el)*np.sin(az), np.sin(el)])
    eye = np.array(cam.lookat) - cam.distance * fwd
    right = np.cross(fwd, [0, 0, 1]); right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    v = np.asarray(p) - eye
    x, y, z = v @ right, v @ up, v @ fwd
    fovy = np.radians(m.vis.global_.fovy)
    f = (H / 2) / np.tan(fovy / 2)
    return W/2 + f * x / z, H/2 - f * y / z

def render(m, d, lookat, dist, az, el, W=1200, H=900, out='x.png'):  # noqa: N803
    r = mujoco.Renderer(m, H, W)
    cam = mujoco.MjvCamera(); cam.lookat[:] = lookat; cam.distance = dist
    cam.azimuth = az; cam.elevation = el
    opt = mujoco.MjvOption()
    r.update_scene(d, cam, opt)
    img = r.render(); Image.fromarray(img).save(out)
    pts = {m.joint(j).name: cam_project(m, d, cam, W, H, d.xanchor[j]) for j in range(m.njnt)}
    for s_ in range(m.nsite): pts['site:' + m.site(s_).name] = cam_project(m, d, cam, W, H, d.site_xpos[s_])
    for b in range(m.nbody): pts['body:' + m.body(b).name] = cam_project(m, d, cam, W, H, d.xpos[b])
    return pts

# ---------- SO-101 ----------
P = '/tmp/soarm/Simulation/SO101/'
xml = open(P + 'scene.xml').read()
xml = xml.replace('<texture type="skybox" builtin="gradient" rgb1="0.3 0.5 0.7" rgb2="0 0 0"',
                  '<texture type="skybox" builtin="flat" rgb1="1 1 1" rgb2="1 1 1"')
xml = xml.replace('rgb1="0.2 0.3 0.4"', 'rgb1="0.93 0.93 0.93"').replace('rgb2="0.1 0.2 0.3"', 'rgb2="0.88 0.88 0.88"')
xml = xml.replace('<rgba haze="0.15 0.25 0.35 1" />', '<rgba haze="1 1 1 1" />')
open(P + 'scene_white.xml', 'w').write(xml)
xml2 = open(P + 'scene_white.xml').read().replace('<global azimuth="160" elevation="-20" />', '<global azimuth="160" elevation="-20" offwidth="1600" offheight="1200"/>')
open(P + 'scene_white.xml','w').write(xml2)
m = mujoco.MjModel.from_xml_path(P + 'scene_white.xml'); d = mujoco.MjData(m)
q = {'shoulder_pan': 0.0, 'shoulder_lift': -0.6, 'elbow_flex': 0.5, 'wrist_flex': 0.9, 'wrist_roll': 0.0, 'gripper': 0.6}
for n, v in q.items(): d.qpos[m.joint(n).qposadr[0]] = v
mujoco.mj_forward(m, d)
pts = render(m, d, [0.15, 0, 0.14], 0.62, 120, -10, out='so101_render.png')
print('SO101', {k: tuple(round(c) for c in v) for k, v in pts.items()})

# ---------- myCobot 280 M5 ----------
u = open('mycobot/mycobot.urdf').read()
u = re.sub(r'<visual>\s*<geometry>\s*<mesh filename="G_base.stl"/>.*?</visual>', '', u, flags=re.S)
u = re.sub(r'<collision>\s*<geometry>\s*<mesh filename="G_base.stl"/>.*?</collision>', '', u, flags=re.S)
u = u.replace('<robot ', '<robot ', 1)
u = u.replace('</robot>', '<mujoco><compiler meshdir="." discardvisual="false" fusestatic="false" balanceinertia="true"/></mujoco></robot>')
open('mycobot/mc.urdf', 'w').write(u)
spec = mujoco.MjSpec.from_file('mycobot/mc.urdf')
w = spec.worldbody
spec.visual.headlight.diffuse = [0.45, 0.45, 0.45]; spec.visual.headlight.ambient = [0.25, 0.25, 0.25]
w.add_light(pos=[0.3, -0.3, 1.0], dir=[-0.3, 0.3, -1], type=mujoco.mjtLightType.mjLIGHT_DIRECTIONAL, diffuse=[0.5, 0.5, 0.5])
fl = w.add_geom(type=mujoco.mjtGeom.mjGEOM_PLANE, size=[1, 1, 0.01], rgba=[0.94, 0.94, 0.94, 1])
colors = [[0.86, 0.87, 0.88, 1], [0.55, 0.70, 0.74, 1]]   # white and light teal, alternating per link (to tell the links apart)
print('bodies', [b.name for b in spec.bodies])
for i, b in enumerate(spec.bodies):
    for g in b.geoms:
        if g.type == mujoco.mjtGeom.mjGEOM_MESH:
            g.rgba = colors[i % 2]; g.contype = 0; g.conaffinity = 0
spec.visual.global_.offwidth = 1600; spec.visual.global_.offheight = 1200
spec.visual.rgba.haze = [1, 1, 1, 1]
tex = spec.add_texture(name='sky', type=mujoco.mjtTexture.mjTEXTURE_SKYBOX, builtin=mujoco.mjtBuiltin.mjBUILTIN_FLAT, rgb1=[1,1,1], rgb2=[1,1,1], width=8, height=8)
m2 = spec.compile(); d2 = mujoco.MjData(m2)
print('myCobot joints', [m2.joint(j).name for j in range(m2.njnt)])
q2 = [0.3, -0.45, -0.95, 0.5, 0.3, 0]
for j, v in enumerate(q2): d2.qpos[j] = v
mujoco.mj_forward(m2, d2)
pts2 = render(m2, d2, [0.09, 0.03, 0.19], 0.68, 140, -8, out='mycobot_render.png')
print('myCobot', {k: tuple(round(c) for c in v) for k, v in pts2.items()})
np.save('pts.npy', {'so101': pts, 'mycobot': pts2}, allow_pickle=True)
