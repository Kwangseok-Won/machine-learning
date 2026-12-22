# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c01/b12_fixed_rate.py
import time

PERIOD = 0.02                     # 50 Hz: 50 times a second
N_TICKS = 10

start_time = time.perf_counter()
next_tick = start_time
for tick in range(N_TICKS):
    # sense -> decide -> act goes here (this example has nothing to do)
    next_tick += PERIOD                                # fix the time of the next tick in advance
    remaining_time = next_tick - time.perf_counter()
    if remaining_time > 0:
        time.sleep(remaining_time)                     # and rest only until then
    else:
        print(f"Missed tick {tick}")                   # the work took longer than the period
print(f"{N_TICKS} ticks took about {time.perf_counter() - start_time:.1f} s")
