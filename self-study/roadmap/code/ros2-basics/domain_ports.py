"""UDP ports that DDS works out from ROS_DOMAIN_ID (the default numbers of the RTPS standard)."""

BASE, PER_DOMAIN, PER_PROCESS = 7400, 250, 2
TEMPORARY = range(32768, 61000)        # Linux hands these out to other programs


def ports(domain: int, process: int) -> list[int]:
    """The two ports everybody listens on, and the two of this process (counted from 0)."""
    first = BASE + PER_DOMAIN * domain
    own = first + 10 + PER_PROCESS * process
    return [first, first + 1, own, own + 1]


def safe(domain: int) -> bool:
    return not any(p in TEMPORARY or p > 65535 for p in ports(domain, 0))


for domain, process in ((0, 0), (1, 0), (1, 119), (1, 120), (2, 0)):
    print(f"domain {domain}, process {process:3d}: {ports(domain, process)}")

good = [d for d in range(300) if safe(d)]
gap = next(i for i in range(1, len(good)) if good[i] != good[i - 1] + 1)
print(f"safe on Linux: {good[0]} to {good[gap - 1]} and {good[gap]} to {good[-1]}")
for domain in (30, 101):
    end = BASE + PER_DOMAIN * (domain + 1)               # here the next domain begins
    room = 0
    while not any(p in TEMPORARY or p >= end for p in ports(domain, room)):
        room += 1
    print(f"domain {domain}: room for {room} processes on one computer")
