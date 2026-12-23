"""The SVG figures of the lessons: colours as CSS variables, ids with a prefix, labels with our terms (stdlib only).

    convert(svg, prefix, relabel)   a lesson's figure as ours: (new text, notes for the person who edits it)
    problems(svg)                   what the build stops on: text under 12, contrast under 4.5 to 1 in either theme,
                                    a colour without a variable, a missing size, a script or an outside address
    inline(svg, alt)                the figure as it stands in the page
    palette_css()                   the variables of both themes for the page

The lessons draw on a dark card with one small palette. Each colour becomes var(--lf-<name>, <dark value>): the page
sets the variables for its light and dark theme, and a file opened alone still shows the dark card. A colour has two
tones where the light theme needs them: --lf-blue for text and lines, --lf-blue-f for filled shapes. Text that stands
on a filled shape takes the ink tone. A colour that is itself what the figure shows (the pixels of a photo) stays the
same in both themes: its element carries data-keep="colour". python figures.py <file.svg>... prints the problems of files.
"""
import colorsys
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

SVG = "{http://www.w3.org/2000/svg}"
ET.register_namespace("", "http://www.w3.org/2000/svg")
FONT = "'IBM Plex Sans KR','Apple SD Gothic Neo','Noto Sans KR',sans-serif"
SMALLEST = 12
CONTRAST = 4.5

ACCENTS = ("blue", "amber", "green", "red", "violet", "pink")
DARK = {"bg": "#111A21", "plot": "#16212A", "box": "#1A2731", "line": "#2C3B47", "edge": "#40515E", "axis": "#6B7D8A",
        "tick": "#A3B2BC", "text2": "#B3C0C9", "text": "#E8EEF2", "ink": "#0B1318", "white": "#FFFFFF",
        "blue": "#7EBBE0", "amber": "#E2AC63", "green": "#80CDA7", "red": "#E8A0A0", "violet": "#BBAEE6", "pink": "#DDA7C8",
        "blue-soft": "#1C3D57", "amber-soft": "#46341B", "green-soft": "#18402F", "red-soft": "#4C272C", "violet-soft": "#352E5E", "pink-soft": "#4A2A40"}
DARK |= {f"{a}-f": DARK[a] for a in ACCENTS}
LIGHT = {"bg": "#FFFFFF", "plot": "#F3F6F8", "box": "#F3F6F8", "line": "#D5DEE4", "edge": "#B9C6CE", "axis": "#7F909C",
         "tick": "#51606B", "text2": "#4B5A66", "text": "#14202A", "ink": "#0B1318", "white": "#FFFFFF",
         "blue": "#19638F", "amber": "#8F4F08", "green": "#1B6B49", "red": "#A83636", "violet": "#5B4BA3", "pink": "#94386F",
         "blue-soft": "#DCEBF6", "amber-soft": "#FBE8D3", "green-soft": "#DDF0E6", "red-soft": "#FAE2E1", "violet-soft": "#E9E4F7", "pink-soft": "#F8E2EF",
         "blue-f": "#4C93BF", "amber-f": "#CF7B1E", "green-f": "#3D9C70", "red-f": "#CF6B6B", "violet-f": "#8878CF", "pink-f": "#C06A9E"}

# the lessons' colours; an accent is resolved to its fill tone on filled shapes
COLOURS = {
    "#0b1220": "bg", "#05080f": "bg", "#0e1628": "plot", "#0f172a": "plot", "#111925": "plot", "#111a2e": "box",
    "#1e293b": "line", "#16213a": "line", "#1a2234": "line", "#1a2436": "line", "#1a1f2b": "line", "#1f2a44": "line",
    "#1f2937": "edge", "#334155": "edge", "#475569": "axis", "#64748b": "tick", "#94a3b8": "text2",
    "#cbd5e1": "text", "#e2e8f0": "text", "#e5e7eb": "text", "#ffffff": "text", "#fff": "text",
    "#7cb4d8": "blue", "#38bdf8": "blue", "#7dd3fc": "blue", "#d6aa62": "amber", "#facc15": "amber", "#fb923c": "amber", "#f59e0b": "amber",
    "#7fc4a2": "green", "#2dd4bf": "green", "#d88b8b": "red", "#a99ad6": "violet", "#cf96b8": "pink", "#e879f9": "pink",
    "#1e3a5f": "blue-soft", "#17304f": "blue-soft", "#0f2a3d": "blue-soft", "#123049": "blue-soft", "#0c1f33": "blue-soft", "#0c2a3a": "blue-soft",
    "#0c2133": "blue-soft", "#15243b": "blue-soft", "#3f2a12": "amber-soft", "#2a1f0b": "amber-soft", "#2a1a0c": "amber-soft", "#3b2a12": "amber-soft",
    "#0f2a22": "green-soft", "#0d2b22": "green-soft", "#1f5f4a": "green-soft", "#2a1215": "red-soft", "#3b1d24": "red-soft",
    "#63579c": "violet-f", "#8e6119": "amber-f", "#8c5d11": "amber-f", "#1d4ed8": "blue-f",
}
VAR = re.compile(r"var\(--lf-([a-z0-9-]+)(?:,\s*#[0-9A-Fa-f]{3,8})?\)")
NUMERIC = {"x", "y", "x1", "y1", "x2", "y2", "cx", "cy", "r", "rx", "ry", "width", "height", "stroke-width", "font-size", "dy", "dx", "fill-opacity", "opacity", "stroke-opacity"}


def var(name: str) -> str:
    return f"var(--lf-{name},{DARK[name]})"


def palette_css(scope: str = ".lf") -> str:
    """The variables: light by default, dark by the system unless the page is set to light, dark when set to dark."""
    def block(selector: str, tones: dict[str, str]) -> str:
        return selector + "{" + "".join(f"--lf-{k}:{v};" for k, v in tones.items()) + "}"
    changed = {k: v for k, v in DARK.items() if v != LIGHT[k]}
    return (block(scope, LIGHT) + "\n@media (prefers-color-scheme:dark){" + block(f':root:not([data-theme="light"]) {scope}', changed) + "}\n"
            + block(f':root[data-theme="dark"] {scope}', changed))


def num(value: str) -> str:
    """12.0 -> 12, 256.70 -> 256.7."""
    return re.sub(r"(\.\d*?)0+$", r"\1", value).rstrip(".") if re.fullmatch(r"-?\d+\.\d+", value) else value


# ------------------------------------------------------------------ geometry: what lies under a text
def luminance(colour: str) -> float:
    parts = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = (c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in parts)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a: str, b: str) -> float:
    high, low = sorted((luminance(a), luminance(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def blend(top: str, under: str, alpha: float) -> str:
    return "#" + "".join(f"{round(int(top[i:i + 2], 16) * alpha + int(under[i:i + 2], 16) * (1 - alpha)):02X}" for i in (1, 3, 5))


def tone(paint: str | None, tones: dict[str, str]) -> str | None:
    """The colour a paint has in a theme; None for no paint or a colour that is no variable and no #rrggbb."""
    if not paint or paint == "none":
        return None
    m = VAR.fullmatch(paint)
    if m:
        return tones[m.group(1)]
    m = re.fullmatch(r"rgb\((\d+), ?(\d+), ?(\d+)\)", paint)
    if m:
        return "#" + "".join(f"{int(v):02X}" for v in m.groups())
    return paint.upper() if re.fullmatch(r"#[0-9A-Fa-f]{6}", paint) else None


def covers(el: ET.Element, x: float, y: float) -> bool:
    tag, f = el.tag.removeprefix(SVG), lambda name, default=0.0: float(el.get(name, default))
    if tag == "rect":
        return f("x") <= x <= f("x") + f("width") and f("y") <= y <= f("y") + f("height")
    if tag == "circle":
        return (x - f("cx")) ** 2 + (y - f("cy")) ** 2 <= f("r") ** 2
    if tag == "ellipse":
        return ((x - f("cx")) / f("rx", 1)) ** 2 + ((y - f("cy")) / f("ry", 1)) ** 2 <= 1
    if tag == "polygon":
        points = [tuple(map(float, p.split(","))) for p in el.get("points", "").split()]
        inside = False
        for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1], strict=True):
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                inside = not inside
        return inside
    return False


def text_centre(el: ET.Element) -> tuple[float, float]:
    """About the middle of a text line: letters are taken as 0.55 em (Latin, digits) or 0.92 em (Hangul) wide."""
    size = float(el.get("font-size", 16))
    label = "".join(el.itertext())
    width = size * sum(0.92 if "가" <= c <= "힣" else 0.55 for c in label)
    x, y = float(el.get("x", 0)), float(el.get("y", 0))
    shift = {"middle": 0.0, "end": -width / 2}.get(el.get("text-anchor", "start"), width / 2)
    return x + shift, y - size * 0.35


def ground(shapes: list[ET.Element], x: float, y: float, tones: dict[str, str]) -> str:
    """The colour under a point after everything drawn so far."""
    colour = tones["bg"]
    for el in shapes:
        top = tone(el.get("fill", "#000000"), tones)
        if top and covers(el, x, y):
            colour = blend(top, colour, float(el.get("fill-opacity", 1)) * float(el.get("opacity", 1)))
    return colour


def lowest(paint: str, shapes: list[ET.Element], x: float, y: float) -> float:
    """The lower of the two contrasts of a text colour (light and dark theme) at a point."""
    out = []
    for tones in (DARK, LIGHT):
        colour = tone(paint, tones)
        out.append(contrast(colour, ground(shapes, x, y, tones)) if colour else 0.0)
    return min(out)


def drawn(root: ET.Element):
    """Every element in drawing order, without the definitions."""
    for el in root:
        if el.tag in (SVG + "defs", SVG + "title", SVG + "desc"):
            continue
        yield el
        if el.tag != SVG + "text":
            yield from drawn(el)


# ------------------------------------------------------------------ conversion
def nearest(colour: str) -> str:
    """The variable for a colour that COLOURS does not list: by hue, a soft ground when the colour is dark."""
    red, green, blue = (int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5))
    hue, light, saturation = colorsys.rgb_to_hls(red, green, blue)
    if saturation < 0.12:
        return "line" if light < 0.2 else "axis" if light < 0.45 else "text2" if light < 0.75 else "text"
    degrees = hue * 360
    accent = next(a for limit, a in ((18, "red"), (65, "amber"), (170, "green"), (250, "blue"), (300, "violet"), (345, "pink"), (361, "red")) if degrees < limit)
    return f"{accent}-soft" if light < 0.24 else accent


def paint_name(colour: str, tag: str, attribute: str, in_marker: bool) -> str:
    """The variable for a colour of a figure."""
    name = COLOURS.get(colour.lower()) or nearest(colour)
    if name in ACCENTS and attribute == "fill" and tag != "text" and not in_marker:
        return name + "-f"
    if name == "bg" and tag == "text" and attribute == "fill":
        return "ink"
    if name.endswith("-f") and (attribute == "stroke" or tag == "text"):
        return name[:-2]
    return name


def convert(svg: str, prefix: str, relabel=lambda s: s) -> tuple[str, list[str]]:
    """The figure in our colours and terms. `prefix` goes before every id, `relabel` rewrites a label."""
    notes: list[str] = []
    enlarged: list[str] = []
    kept: list[str] = []
    guessed: dict[str, str] = {}
    root = ET.fromstring(svg)
    for el in list(root):
        if el.tag in (SVG + "title", SVG + "desc"):
            root.remove(el)                                   # the page takes the description from the Markdown
    text = ET.tostring(root, encoding="unicode")
    used = set(re.findall(r"url\(#([^)]+)\)", text)) | set(re.findall(r'href="#([^"]+)"', text))
    for defs in root.iter(SVG + "defs"):
        for child in list(defs):
            if child.get("id") and child.get("id") not in used:
                defs.remove(child)
    for defs in [d for d in root if d.tag == SVG + "defs" and not len(d)]:
        root.remove(defs)
    markers = {id(e) for m in root.iter(SVG + "marker") for e in m.iter()}
    for el in root.iter():
        tag = el.tag.removeprefix(SVG)
        for name, value in list(el.attrib.items()):
            if name in ("fill", "stroke", "stop-color") and value.startswith("#"):
                value = value if len(value) == 7 else "#" + "".join(2 * c for c in value[1:4]) if len(value) == 4 else value[:7]
                mapped = paint_name(value, tag, name, id(el) in markers)
                if value.lower() not in COLOURS:
                    guessed[value] = mapped
                el.set(name, var(mapped))
            elif name in ("fill", "stroke") and value.startswith("rgb("):
                el.set("data-keep", "colour")                      # the lessons write the pixels of a picture this way
                kept.append(value)
            elif name == "id":
                el.set(name, f"{prefix}-{value}")
            elif "url(#" in value:
                el.set(name, re.sub(r"url\(#", f"url(#{prefix}-", value))
            elif name in NUMERIC:
                el.set(name, num(value))
        if tag in ("text", "tspan"):
            el.text = relabel(el.text) if el.text else el.text
            for child in el:
                child.tail = relabel(child.tail) if child.tail else child.tail
            if el.get("font-size") and float(el.get("font-size")) < SMALLEST:
                enlarged.append("".join(el.itertext())[:16])
                el.set("font-size", str(SMALLEST))
    if guessed:
        notes.append("colours taken by their hue, look at them: " + ", ".join(f"{k} as {v}" for k, v in guessed.items()))
    if kept:
        notes.append(f"{len(kept)} colours are part of the picture and stay in both themes: {', '.join(dict.fromkeys(kept))}")
    if enlarged:
        words = [w for w in dict.fromkeys(enlarged) if not re.fullmatch(r"[+−-]?[\d.]+", w)]  # noqa: RUF001
        notes.append(f"{len(enlarged)} labels enlarged to {SMALLEST}" + (f", look at: {', '.join(words)}" if words else " (numbers)"))
    shapes: list[ET.Element] = []
    for el in drawn(root):
        if el.tag != SVG + "text":
            shapes.append(el)
            continue
        paint = el.get("fill", "#000000")
        x, y = text_centre(el)
        if lowest(paint, shapes, x, y) < CONTRAST:
            better = next((n for n in ("ink", "text", "white", "text2") if lowest(var(n), shapes, x, y) >= CONTRAST), None)
            if better:
                el.set("fill", var(better))
            else:
                notes.append(f"no text colour reads well in both themes: {''.join(el.itertext())[:30]}")
    width, height = root.get("viewBox").split()[2:]
    root.attrib.pop("font-family", None)
    ordered = {"viewBox": root.get("viewBox"), "width": num(width), "height": num(height), "font-family": FONT}
    root.attrib.clear()
    root.attrib.update(ordered)
    out = ET.tostring(root, encoding="unicode").replace(" />", "/>")
    return re.sub(r">\s*\n\s*<", ">\n<", out).strip() + "\n", notes


# ------------------------------------------------------------------ checks and the page
def problems(svg: str) -> list[str]:
    found = []
    try:
        root = ET.fromstring(svg)
    except ET.ParseError as error:
        return [f"not well-formed: {error}"]
    if not (root.get("viewBox") and root.get("width") and root.get("height")):
        found.append("no viewBox, width or height")
    if re.search(r"<(script|foreignObject|image|style)\b|(?:href|src)=\"(?!#)|\son[a-z]+=", svg):
        found.append("a script, a picture, a style or an outside address")
    shapes: list[ET.Element] = []
    for el in drawn(root):
        if el.tag != SVG + "text":
            shapes.append(el)
            continue
        label = "".join(el.itertext())
        found += [f"text of {size} units: {label[:30]}" for size in (part.get("font-size") for part in el.iter()) if size and float(size) < SMALLEST]
        x, y = text_centre(el)
        low = lowest(el.get("fill", "#000000"), shapes, x, y)
        if low < CONTRAST:
            found.append(f"contrast {low:.1f} to 1: {label[:30]}")
    for el in root.iter():
        for name in ("fill", "stroke", "stop-color"):
            value = el.get(name, "")
            if value.startswith(("#", "rgb")) and not el.get("data-keep"):
                found.append(f"a colour without a variable: {name} {value}")
            elif VAR.fullmatch(value) and VAR.fullmatch(value).group(1) not in LIGHT:
                found.append(f"an unknown variable: {value}")
    return sorted(set(found))


def labels(svg: str) -> list[str]:
    """The text lines of a figure."""
    return ["".join(el.itertext()).strip() for el in ET.fromstring(svg).iter(SVG + "text")]


def inline(svg: str, alt: str) -> str:
    """The figure for the page: described for a screen reader, without the values the page's CSS sets."""
    svg = re.sub(r"var\((--lf-[a-z0-9-]+),\s*#[0-9A-Fa-f]{6}\)", r"var(\1)", svg.strip())
    svg = re.sub(r'\sfont-family="[^"]*"', "", svg, count=1)
    label = alt.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
    return svg.replace("<svg ", f'<svg role="img" aria-label="{label}" ', 1)


if __name__ == "__main__":
    bad = 0
    for name in sys.argv[1:]:
        for line in problems(Path(name).read_text(encoding="utf-8")):
            bad += 1
            print(f"{name}: {line}")
    print("OK" if not bad else f"{bad} problems")
    sys.exit(1 if bad else 0)
