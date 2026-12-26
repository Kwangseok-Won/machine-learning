def evaluate(inside, answers):
    pairs = list(zip(inside, answers, strict=True))
    correct = sum(actual == answer for actual, answer in pairs)
    found = sum(actual and answer for actual, answer in pairs)
    false_alarms = sum(not actual and answer for actual, answer in pairs)
    accuracy = correct / len(pairs) if pairs else None
    recall = found / sum(inside) if any(inside) else None
    return accuracy, recall, false_alarms


# Red and green boxes before the move, then after the move (learn4, p. 65).
inside = [False, False, True, False]
answers = [False, False, False, False]
accuracy, recall, false_alarms = evaluate(inside, answers)
print("Accuracy:", f"{accuracy:.0%}" if accuracy is not None else "undefined")
print("Recall:", f"{recall:.0%}" if recall is not None else "undefined")
print("False alarms:", false_alarms)
