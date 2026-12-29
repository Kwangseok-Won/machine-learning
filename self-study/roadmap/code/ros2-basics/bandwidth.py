"""How much a topic carries in a second, and what lost packets do to a picture."""

WIFI = 54e6                            # bits per second, a slow wireless link
PACKET = 1472                          # bytes of data in one packet: 1500 minus the IP and UDP headers

TOPICS = [                             # name, bytes in one message (headers left out), messages a second
    ("/cmd_vel", 6 * 8, 20),
    ("/scan, 360 rays", 360 * 4, 10),
    ("/image, 640 x 480", 640 * 480 * 3, 30),
    ("/image/compressed", 100_000, 30),
]

for name, size, rate in TOPICS:
    bits = size * rate * 8
    print(f"{name:18s} {size:7d} bytes x {rate:2d} = {bits / 1e6:7.3f} Mbit/s,",
          f"{bits / WIFI:7.2%} of the link")

print()
for name, size, _ in TOPICS[2:]:
    packets = -(-size // PACKET)                      # rounded up
    for lost in (0.0001, 0.001):
        whole = (1 - lost) ** packets                 # not one of them is missing
        print(f"{name:18s} {packets:3d} packets, {lost:.2%} lost: {whole:4.0%} of the pictures arrive whole")
