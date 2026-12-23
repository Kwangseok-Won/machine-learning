# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/b02_random_policy.py
import gymnasium as gym

env = gym.make("InvertedPendulum-v5")
env.action_space.seed(0)
for episode in range(5):
    state, _ = env.reset(seed=episode)
    reward_sum, step = 0.0, 0
    while True:
        action = env.action_space.sample()                # push at random
        state, reward, terminated, truncated, _ = env.step(action)
        reward_sum += reward
        step += 1
        if terminated or truncated:
            break
    print(f"episode {episode}: {step:2d} steps ({step * env.unwrapped.dt:.2f} s), reward sum {reward_sum:.0f}, "
          f"pole angle {state[1]:+.3f} rad, terminated={terminated}, truncated={truncated}")
