# Measured widths in cm and recorded reachability (learn4, pp. 52, 60, 64).
widths = {"red box": 5.0, "green box": 5.0, "yellow cup": 5.0, "blue bowl": 17.0}
reachable = {"red box", "green box", "blue bowl"}


def check(plan):
    if not isinstance(plan, list) or not 1 <= len(plan) <= 8:
        return "invalid plan length or type"
    held = None
    moved = set()
    for step, pair in enumerate(plan, 1):
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            return f"{step}: invalid step"
        skill, obj = pair
        if not isinstance(obj, str) or obj not in widths:
            return f"{step}: unknown object"
        if obj not in reachable:
            return f"{step}: out of reach"
        if skill == "pick":
            if held is not None:
                return f"{step}: hand full"
            if obj in moved:
                return f"{step}: measure again"
            if widths[obj] >= 7:
                return f"{step}: too wide"
            held = obj
        elif skill == "place":
            if held is None:
                return f"{step}: hand empty"
            if obj != "blue bowl":
                return f"{step}: invalid destination"
            moved.add(held)
            held = None
        else:
            return f"{step}: unknown skill"
    return "pass" if held is None else "unfinished plan"


plan = [("pick", "red box"), ("place", "blue bowl")]
print(check(plan))
