"""The numbers of the part ppo-libraries computed again (standard library only).

    python check/ppo-libraries.py [--cleanrl <ppo_continuous_action.py>] [--book <clone of python-book>]

Without arguments: the settings of the class's code against those in SB3's file, what our runs printed, the arithmetic.
--cleanrl looks up every line number of the two tables in CleanRL's file at the commit the part names (the file is not
kept in this repository: github.com/vwxyzjn/cleanrl, cleanrl/ppo_continuous_action.py at fe8d8a0). --book counts the
lines of the class's two files in the book's repository. The last line is OK, or what differs.
"""
import argparse
import ast
import hashlib
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE = HERE.parent / "code" / "ppo-libraries"
CLASS = HERE.parent.parent / "robotics" / "en" / "17-reinforcement-learning"
LESSON = (HERE.parent / "lessons" / "ppo-libraries.md").read_text(encoding="utf-8")
CLEANRL = "326dd8678bf9"                                                   # the first digits of the file's SHA-256
failed: list[str] = []


def ok(what: str, good: bool, seen: object = "") -> None:
    print(f"{'ok ' if good else 'BAD'} {what}{'' if good else f': {seen}'}")
    if not good:
        failed.append(what)


def out(name: str) -> str:
    return (CODE / f"{name}.txt").read_text(encoding="utf-8")


def says(what: str, *words: str) -> None:
    missing = [w for w in words if w not in LESSON]
    ok(f"the text says {what}", not missing, missing)


parser = argparse.ArgumentParser()
parser.add_argument("--cleanrl", type=Path)
parser.add_argument("--book", type=Path)
args = parser.parse_args()

# ------------------------------------------------------------------ settings
print("[설정]")
train = next(node for node in ast.walk(ast.parse((CLASS / "ppo_tools.py").read_text(encoding="utf-8"))) if isinstance(node, ast.FunctionDef) and node.name == "train")
names = [a.arg for a in train.args.args][-len(train.args.defaults):]
ours = {name: ast.literal_eval(value) for name, value in zip(names, train.args.defaults, strict=True)}
theirs = dict(re.findall(r"(\w+)=([\d.]+)", next(line for line in out("sb3_zip").split("\n") if line.startswith("settings:"))))
for name, sb3 in {"rollout_steps": "n_steps", "minibatch_size": "batch_size", "epochs": "n_epochs", "gamma": "gamma", "lam": "gae_lambda"}.items():
    ok(f"{name} is the same in both: {ours[name]}", float(theirs[sb3]) == ours[name], theirs)
ok("and the rest of the table", (ours["clip"], ours["learning_rate"]) == (0.2, 3e-4))
says("so", "| 2048, 64, 10 | 같습니다 |", "| 0.99, 0.95, 0.2, 0.0003 | 같습니다 |")
ok("exp(-0.5) is about 0.61, exp(0) is 1", round(math.exp(-0.5), 2) == 0.61 and math.exp(0) == 1)
ok("the class's first log standard deviation is -0.5", "torch.full((action_dim,), -0.5)" in (CLASS / "rl_tools.py").read_text(encoding="utf-8"))
ok("200,000 steps: 97 rounds are 198,656, 98 are 200,704", 200_000 // 2048 == 97 and 97 * 2048 == 198_656 and math.ceil(200_000 / 2048) == 98 and 98 * 2048 == 200_704)
ok("SB3 counted the same", theirs["num_timesteps"] == "200704", theirs)
values = [x / 7 for x in range(-30, 31)]
ok("-min(a, b) = max(-a, -b)", all(-min(a, b) == max(-a, -b) for a in values for b in values))

# ------------------------------------------------------------------ our runs
print("\n[돌린 것]")
runs = re.findall(r"seed (\d): (\d+) steps in (\d+) s, success rate over 20 test episodes (\d+)%", out("sb3_swingup"))
ok("SB3 with 200,000 steps: 0, 0, 100 %", [(s, r) for s, _, _, r in runs] == [("0", "0"), ("1", "0"), ("2", "100")], runs)
ok("a training took 2 min 30 s to 2 min 50 s", all(150 <= int(t) <= 170 for _, _, t, _ in runs), runs)
longer = re.findall(r"seed (\d): (\d+) steps in (\d+) s, success rate over 20 test episodes (\d+)%", out("sb3_swingup_500000"))
ok("SB3 with 500,000 steps: 100 % three times, 245 rounds, 6 to 7 minutes", [r for *_, r in longer] == ["100"] * 3 and all(int(n) == 245 * 2048 and 360 <= int(t) <= 420 for _, n, t, _ in longer), longer)
verdicts = re.findall(r"^(\w+), (\S+): (passed|stopped), (\d) warnings$", out("check_both"), re.MULTILINE)
ok("the class's environment passes both checkers, with 3 and 0 warnings; the broken one stops both",
   verdicts == [("PendulumSwingUpEnv", "Gymnasium", "passed", "3"), ("PendulumSwingUpEnv", "Stable-Baselines3", "passed", "0"), ("ForgotFloat32", "Gymnasium", "stopped", "2"), ("ForgotFloat32", "Stable-Baselines3", "stopped", "0")], verdicts)
sb3 = [(tuple(int(n) for n in re.findall(r"\d+", shape)), int(count.replace(",", ""))) for shape, count in re.findall(r"^\S+ +(\([\d, ]+\)) +([\d,]+)$", out("sb3_zip"), re.MULTILINE)]
mine = [tuple(int(n) for n in re.findall(r"\d+", shape)) for shape in re.findall(r"^\S+ +(\([\d, ]+\)) +[\d,]+$", (HERE.parent / "code" / "saving-a-policy" / "list_numbers.txt").read_text(encoding="utf-8"), re.MULTILINE)]
ok("SB3's 13 tensors have the shapes of the class's 13", sorted(shape for shape, _ in sb3) == sorted(mine), sb3)
ok("8,963 numbers", sum(count for _, count in sb3) == 8963 and all(math.prod(shape) == count for shape, count in sb3))
ok("renamed, they work in the class's model", "<All keys matched successfully>" in out("sb3_to_class") and "100%" in out("sb3_to_class"))
files = re.findall(r"^(\S+) +([\d,]+) bytes$", out("sb3_zip"), re.MULTILINE)
ok("what is in the archive", [name for name, _ in files] == ["data", "pytorch_variables.pth", "policy.pth", "policy.optimizer.pth", "_stable_baselines3_version", "system_info.txt"], files)

# ------------------------------------------------------------------ CleanRL's file, the class's files
if args.cleanrl:
    print("\n[CleanRL의 줄]")
    raw = args.cleanrl.read_bytes()
    ok("the file the part names", hashlib.sha256(raw).hexdigest().startswith(CLEANRL), hashlib.sha256(raw).hexdigest())
    lines = raw.decode("utf-8").split("\n")
    ok("353 lines", len(lines) - 1 == 353, len(lines) - 1)
    places = {(112, 141): ("class Agent", "return action, probs.log_prob"), (207, 230): ("for step in range(0, args.num_steps)", "charts/episodic_length"), (232, 246): ("bootstrap value", "returns = advantages + values"),
              (259, 263): ("for epoch in range(args.update_epochs)", "mb_inds = b_inds[start:end]"), (280, 282): ("pg_loss1 = ", "pg_loss = torch.max"), (200, 200): ("for iteration in range(1, args.num_iterations + 1)", "for iteration in range(1, args.num_iterations + 1)"),
              (97, 100): ("NormalizeObservation", "np.clip(reward, -10, 10)"), (106, 128): ("def layer_init", ")"), (129, 129): ("actor_logstd = nn.Parameter(torch.zeros", "actor_logstd"), (202, 205): ("if args.anneal_lr", 'param_groups[0]["lr"]'),
              (276, 277): ("if args.norm_adv", "mb_advantages.std()"), (286, 295): ("if args.clip_vloss", "v_loss = 0.5 * v_loss_max.mean()"), (307, 308): ("args.target_kl is not None", "break"), (269, 273): ("with torch.no_grad()", "clipfracs += "),
              (310, 322): ("y_pred, y_true", "explained_variance"), (177, 179): ("gym.vector.SyncVectorEnv", ")"), (221, 221): ("np.logical_or(terminations, truncations)", "next_done")}
    for (first, last), (start, end) in places.items():
        ok(f"{first} to {last}: {start} ... {end}", start in lines[first - 1] and end in lines[last - 1], (lines[first - 1], lines[last - 1]))
        says("these lines", f"{first}~{last}" if last > first else str(first))
    shown = re.search(r"```python \| CleanRL의 280~282줄[^\n]*\n(.*?)\n```", LESSON, re.DOTALL).group(1)
    ok("the three lines are quoted as they stand", [line.strip() for line in lines[279:282]] == shown.split("\n"), shown)
    defaults = dict(re.findall(r"^    (\w+): \w+ = (\S+)$", raw.decode("utf-8"), re.MULTILINE))
    ok("its settings are the class's", [float(defaults[n]) for n in ("num_steps", "num_minibatches", "update_epochs", "gamma", "gae_lambda", "clip_coef", "learning_rate")] == [2048, 2048 / 64, 10, 0.99, 0.95, 0.2, 3e-4], defaults)
    ok("the switches as the table says them", (defaults["anneal_lr"], defaults["norm_adv"], defaults["clip_vloss"], defaults["target_kl"], defaults["num_envs"]) == ("True", "True", "True", "None", "1"), defaults)
if args.book:
    print("\n[수업의 두 파일]")
    folder = args.book / "build-src" / "vol3" / "v3c17"
    count = [len((folder / name).read_text(encoding="utf-8").splitlines()) for name in ("PPO도구.py", "강화도구.py")]
    ok("95 and 46 lines, together 141", count == [95, 46], count)

print()
if failed:
    sys.exit(f"{len(failed)} values differ: " + "; ".join(failed))
print("OK")
