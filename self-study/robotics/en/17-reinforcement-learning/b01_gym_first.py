# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/b01_gym_first.py
import gymnasium as gym

env = gym.make("InvertedPendulum-v5")              # the MuJoCo task of balancing a pole on a cart
print(env)                                          # the wrappers that make() put around it
print("observation space:", env.observation_space)
print("action space:", env.action_space)
print("one step:", env.unwrapped.dt, "s / most steps in an episode:", env.spec.max_episode_steps)

state, info = env.reset(seed=0)
print("first state [cart position, pole angle, cart velocity, pole angular velocity]:", state.round(4))
next_state, reward, terminated, truncated, info = env.step([0.5])    # push the cart a little to the right
print("after one step:", next_state.round(4))
print("reward:", reward, "/ terminated:", terminated, "/ truncated:", truncated)
