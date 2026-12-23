# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/b04_ip_frames.py
import gymnasium as gym

from frame_tools import frame_grid

env = gym.make("InvertedPendulum-v5", render_mode="rgb_array", width=240, height=240)
env.action_space.seed(0)
for episode in range(3):                                  # pass episodes 0 to 2 in the same order as the random policy before
    state, _ = env.reset(seed=episode)
    terminated = truncated = False
    while not (terminated or truncated):
        state, _, terminated, truncated, _ = env.step(env.action_space.sample())
state, _ = env.reset(seed=3)                              # photograph episode 3, the one that lasted longest (12 steps)
frames, titles = [env.render()], ["step 0"]
for step in range(1, 13):
    state, _, terminated, truncated, _ = env.step(env.action_space.sample())
    if step % 4 == 0 or terminated:
        frames.append(env.render())
        titles.append(f"step {step}  {state[1]:+.2f} rad" + ("  end" if terminated else ""))
    if terminated:
        break
frame_grid(frames, titles, "ip_random.png", cols=len(frames))
print("saved: ip_random.png")
