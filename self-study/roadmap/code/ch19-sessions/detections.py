# Recorded OWLv2 results on one image (learn4, pp. 50-51).
# Each box is (left, top, right, bottom) in pixels.
detections = [
    ("a red box", 0.27, (386, 213, 451, 286)),
    ("a red cube", 0.61, (386, 213, 451, 286)),
    ("a red ball", 0.72, (391, 182, 429, 220)),
    ("a yellow cup", 0.16, (460, 325, 521, 403)),
    ("a cup", 0.06, (460, 325, 521, 403)),
]


def group_by_box(rows, threshold):
    matches = {}
    for query, score, box in rows:
        if score >= threshold:
            matches.setdefault(box, []).append(query)
    return matches


threshold = 0.10
matches = group_by_box(detections, threshold)
for (left, top, right, bottom), queries in matches.items():
    center = ((left + right) / 2, (top + bottom) / 2)
    print(center, queries)
print("Distinct boxes:", len(matches))
