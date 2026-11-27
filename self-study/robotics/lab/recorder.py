"""Record MuJoCo states while a script runs. English port of the class lab's recorder.py.

    python recorder.py [--zip-rules] script.py [args...]

Runs the script as __main__. Every time mujoco.mj_step or mujoco.mj_forward is called, it records that MjData's
geom positions (geom_xpos), geom orientations (geom_xmat) and qpos. mj_step frames are thinned to 30 per second of
simulated time. The result goes to recording.json in the current folder, in the layout of lab/data/rec/*.json
(English keys; arrays are base64 float32, mesh faces int32). At most 16 MjData objects are recorded.

Two rules differ between the recorder.py in the lab zip and the recorder the class server used. The class
recordings show them (verify_lab.py compares all 22 chapter-4 recordings): the class server skipped an mj_forward
frame whose time and qpos equal the previous frame, and kept at most 1800 frames per MjData. These class rules
are the default here. --zip-rules records like the zip's recorder.py instead (every mj_forward, 3000 frames).
"""
import atexit
import base64
import json
import runpy
import sys
from pathlib import Path

MAX_SCENES = 16    # record at most 16 MjData objects
FPS = 30           # keep mj_step frames 1/30 s of simulated time apart
MAX_FRAMES = 1800  # frames per MjData, as in the class recordings (the zip's recorder.py says 3000)
SKIP_SAME_FORWARD = True  # skip an mj_forward frame identical in time and qpos to the previous one (class server)
OUTPUT = "recording.json"
RECORDING = {"scenes": [], "models": {}, "skipped": 0}
_tracks, _models, _keep, _skipped = {}, {}, [], set()


def _b64(array, dtype) -> str:
    import numpy as np
    return base64.b64encode(np.ascontiguousarray(array, dtype=dtype).tobytes()).decode("ascii")


def _model_key(m) -> str:
    key = _models.get(id(m))
    if key is None:
        import numpy as np
        key = f"m{len(_models)}"
        _models[id(m)] = key
        _keep.append(m)  # hold a reference so the id is not reused
        meshes = {}
        for i in range(m.nmesh):
            va, vn = int(m.mesh_vertadr[i]), int(m.mesh_vertnum[i])
            fa, fn = int(m.mesh_faceadr[i]), int(m.mesh_facenum[i])
            meshes[str(i)] = {"v": _b64(m.mesh_vert[va:va + vn], np.float32),
                              "f": _b64(m.mesh_face[fa:fa + fn], np.int32)}
        RECORDING["models"][key] = {
            "ngeom": int(m.ngeom), "nq": int(m.nq), "timestep": float(m.opt.timestep),
            "type": m.geom_type.tolist(), "size": m.geom_size.tolist(), "rgba": m.geom_rgba.tolist(),
            "group": m.geom_group.tolist(), "dataid": m.geom_dataid.tolist(), "meshes": meshes,
        }
    return key


def _record(m, d, func: str) -> None:
    track = _tracks.get(id(d))
    if track is None:
        if len(_tracks) >= MAX_SCENES:
            if id(d) not in _skipped:
                _skipped.add(id(d))
                _keep.append(d)
                RECORDING["skipped"] += 1
            return
        track = {"model": _model_key(m), "funcs": [], "t": [], "xpos": [], "xmat": [], "qpos": []}
        _tracks[id(d)] = track
        _keep.append(d)
    if func not in track["funcs"]:
        track["funcs"].append(func)
    t = float(d.time)
    if len(track["t"]) >= MAX_FRAMES:
        return
    if func == "mj_step" and track["t"] and t - track["t"][-1] < 1.0 / FPS - 1e-9:
        return
    if (func == "mj_forward" and SKIP_SAME_FORWARD and track["t"] and t == track["t"][-1]
            and (track["qpos"][-1] == d.qpos).all()):
        return
    track["t"].append(t)
    track["xpos"].append(d.geom_xpos.copy())
    track["xmat"].append(d.geom_xmat.copy())
    track["qpos"].append(d.qpos.copy())


def install() -> None:
    try:
        import mujoco
    except ImportError:
        return
    step, forward = mujoco.mj_step, mujoco.mj_forward

    def mj_step(m, d, *args, **kwargs):
        out = step(m, d, *args, **kwargs)
        _record(m, d, "mj_step")
        return out

    def mj_forward(m, d, *args, **kwargs):
        out = forward(m, d, *args, **kwargs)
        _record(m, d, "mj_forward")
        return out

    mujoco.mj_step, mujoco.mj_forward = mj_step, mj_forward


def dump() -> None:
    try:
        import numpy as np
    except ImportError:
        return
    for track in _tracks.values():
        if not track["t"]:
            continue
        RECORDING["scenes"].append({
            "model": track["model"], "frames": len(track["t"]), "funcs": track["funcs"], "t": track["t"],
            "xpos": _b64(np.stack(track["xpos"]), np.float32), "xmat": _b64(np.stack(track["xmat"]), np.float32),
            "qpos": _b64(np.stack(track["qpos"]), np.float32),
        })
    with open(OUTPUT, "w", encoding="utf-8") as f:
        json.dump(RECORDING, f)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--zip-rules":
        args = args[1:]
        MAX_FRAMES, SKIP_SAME_FORWARD = 3000, False
    target = args[0]
    sys.argv = [target, *args[1:]]
    sys.path.insert(0, str(Path(target).resolve().parent))  # like `python script.py`: its folder comes first
    install()
    atexit.register(dump)
    runpy.run_path(target, run_name="__main__")
