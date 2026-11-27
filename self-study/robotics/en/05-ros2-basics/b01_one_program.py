# English rewrite of the class version of src/05-ros2-basics/b01_one_program.py (course repo commit 5503f20)
# A robot with camera processing and motor commands in one program (the clock counts by adding up the time each step takes)
MOTOR_PERIOD = 0.01            # a motor command must be sent every 0.01 s (100 Hz)
CAMERA_PROCESS_TIME = 0.05     # finding an object in one photo takes 0.05 s

t = 0.0
command_times = []
try:
    for photo_number in range(1, 100):
        t += CAMERA_PROCESS_TIME                    # sense: only after the photo is processed
        if photo_number == 4:
            raise ValueError("photo 4 is corrupted")
        command_times.append(round(t, 2))           # decide and act: can a motor command be sent
except ValueError as error:
    print(f"{t:.2f} s: {error} -> the whole program stopped")

gaps = [round(b - a, 2) for a, b in zip(command_times, command_times[1:])]
print("Times motor commands were sent:", command_times)
print(f"Gaps between commands: {gaps} (the required gap is {MOTOR_PERIOD} s)")
