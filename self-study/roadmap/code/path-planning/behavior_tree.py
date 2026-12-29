"""Nav2's default behavior tree in miniature. The clock moves 0.5 s with every tick."""
SUCCESS, FAILURE, RUNNING = "SUCCESS", "FAILURE", "RUNNING"
now, blocked_until, only = 0.0, 0.0, ""


def log(text):
    if only in text:
        print(f"{now:5.1f} s  {text}")


class Action:
    """A leaf that needs some seconds and then succeeds."""

    def __init__(self, name, seconds):
        self.name, self.seconds, self.end = name, seconds, None

    def tick(self):
        if self.end is None:
            log(self.name)
            self.end = now + self.seconds
        if now < self.end:
            return RUNNING
        self.end = None
        return SUCCESS


class FollowPath:
    """Drives for 4 s in all. Fails at once while somebody stands in the way."""

    def __init__(self):
        self.driven = 0.0

    def tick(self):
        if now < blocked_until and self.driven >= 1.5:
            log("FollowPath fails: the way is blocked")
            return FAILURE
        self.driven += 0.5
        return SUCCESS if self.driven > 4 else RUNNING


class RateController:
    """Asks its child once per second. In between it answers RUNNING by itself."""

    def __init__(self, child):
        self.child, self.last = child, None

    def tick(self):
        if self.last is None or now - self.last >= 1.0:
            self.last = now
            return self.child.tick()
        return RUNNING


class PipelineSequence:
    """Ticks every child from the first one on, again and again, until the last one succeeds."""

    def __init__(self, *children):
        self.children, self.reached = children, 0

    def tick(self):
        for i, child in enumerate(self.children):
            status = child.tick()
            if status == FAILURE:
                self.reached, self.children[0].last = 0, None      # start over, and plan at once
                return FAILURE
            if status == RUNNING and i >= self.reached:
                self.reached = i
                return RUNNING
        return SUCCESS


class RoundRobin:
    """One child per call; the next call goes on with the next child."""

    def __init__(self, *children):
        self.children, self.turn = children, 0

    def tick(self):
        status = self.children[self.turn].tick()
        if status != RUNNING:
            self.turn = (self.turn + 1) % len(self.children)
        return status


class RecoveryNode:
    """Child 1 is the work, child 2 the recovery: after a recovery the work gets another try, at most so many times."""

    def __init__(self, retries, work, recovery):
        self.retries, self.work, self.recovery = retries, work, recovery
        self.count, self.recovering = 0, False

    def tick(self):
        while True:
            status = (self.recovery if self.recovering else self.work).tick()
            if status == RUNNING:
                return RUNNING
            if self.recovering:
                self.count, self.recovering = self.count + 1, False
            elif status == SUCCESS or self.count == self.retries:
                self.count = 0
                return status
            else:
                self.recovering = True


def navigate(blocked, show=""):
    global now, blocked_until, only
    now, blocked_until, only = 0.0, blocked, show
    tree = RecoveryNode(
        6,
        PipelineSequence(
            RateController(Action("ComputePathToPose", 0)),
            RecoveryNode(1, FollowPath(), Action("clear the local costmap", 0))),
        RoundRobin(Action("recovery: clear both costmaps", 0), Action("recovery: Spin 1.57 rad", 1.5),
                   Action("recovery: Wait 5 s", 5), Action("recovery: BackUp 0.30 m", 2)))
    while (status := tree.tick()) == RUNNING:
        now += 0.5
    only = ""
    log(f"NavigateToPose: {status}")


if __name__ == "__main__":
    print("Somebody stands in the way until 6 s")
    navigate(6)
    print("The way stays blocked (only the recoveries are shown)")
    navigate(10**6, show="recovery")
