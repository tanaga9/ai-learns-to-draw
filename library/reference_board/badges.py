"""Native tldraw shapes and read-only placement hints for illustration boards."""

BADGES = (
    ("pick", "✓", "green"),
    ("hold", "?", "orange"),
    ("skip", "×", "red"),
)


def _label(text):
    return {"type": "doc", "content": [
        {"type": "paragraph", "content": [{"type": "text", "text": text}]}
    ]}


def badge_tray(prefix, x, y, *, labels=("Use", "Hold", "Skip"), counts=(6, 3, 3)):
    """Return createShapes input for a fresh tray at page coordinates (x, y)."""
    if not prefix or len(labels) != 3 or len(counts) != 3:
        raise ValueError("Supply a unique prefix and three labels and counts")
    shapes = []
    for (key, mark, color), label, count in zip(BADGES, labels, counts):
        if type(count) is not int or count < 1:
            raise ValueError("Each badge count must be a positive integer")
        shapes.append(dict(id=f"shape:{prefix}-key-{key}", type="text", x=x, y=y + 9,
                           props=dict(font="sans", size="s", autoSize=False, w=88,
                                      richText=_label(label))))
        x += 94
        for i in range(1, count + 1):
            shapes.append(dict(id=f"shape:{prefix}-{key}-{i}", type="geo", x=x, y=y,
                               isLocked=False, props=dict(
                                   geo="ellipse", w=42, h=42, scale=0.75, fill="solid", color=color,
                                   labelColor="black", size="s", font="sans", dash="solid",
                                   richText=_label(mark))))
            x += 60
        x += 48
    return shapes


def _overlaps(a, b):
    return (a["x"] < b["x"] + b["w"] and b["x"] < a["x"] + a["w"]
            and a["y"] < b["y"] + b["h"] and b["y"] < a["y"] + a["h"])


def badge_overlaps(page):
    """List all possible image targets. Inspect the preview to interpret the marks."""
    shapes = page["shapes"]
    if (page["coordinateSpace"] != "page" or page["offset"] or page["nextOffset"] is not None
            or len(shapes) != page["total"] or len({s["id"] for s in shapes}) != len(shapes)):
        raise ValueError("Use a complete page observation at one revision")
    images = [s for s in shapes if s["type"] == "image"]
    marks = []
    for shape in shapes:
        if shape["type"] != "geo" or shape["props"].get("geo") != "ellipse":
            continue
        symbol = shape.get("text")
        if symbol not in {mark for _, mark, _ in BADGES}:
            continue
        bounds = shape["bounds"]
        targets = [s["id"] for s in images if _overlaps(bounds, s["bounds"])]
        marks.append(dict(badge=shape["id"], symbol=symbol, bounds=bounds, images=targets))
    return dict(revision=page["revision"], page=page["currentPageId"], marks=marks)
