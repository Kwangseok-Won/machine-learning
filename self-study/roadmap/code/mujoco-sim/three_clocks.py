"""Physics every 5 ms, a command every 20 ms, a picture 30 times a second: counted in whole steps."""

STEP_MS = 5
STEPS_PER_COMMAND = 4                  # 20 ms
FPS = 30
SECONDS = 10

commands, pictures = [], []
for step in range(SECONDS * 1000 // STEP_MS):
    now = step * STEP_MS
    if step % STEPS_PER_COMMAND == 0:
        commands.append(now)
    if now * FPS >= len(pictures) * 1000:       # first step at or after the time of the next picture
        pictures.append(now)

every_six = list(range(0, SECONDS * 1000, 6 * STEP_MS))
late = [t - n * 1000 / FPS for n, t in enumerate(pictures)]
print("commands (ms):", commands[:6], "...", len(commands), "in all")
print("pictures (ms):", pictures[:7], "...", len(pictures), "in all")
print(f"latest picture: {max(late):.1f} ms after its time")
print("one picture every 6 steps:", len(every_six), "in all")
