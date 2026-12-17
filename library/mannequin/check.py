"""Run with system Python and a Blender executable. No third-party packages."""
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent


def blender(*args, error=None):
    result = subprocess.run(
        [sys.argv[1], "-b", "--factory-startup", "--disable-autoexec",
         "--python-exit-code", "1", *args],
        capture_output=True, text=True)
    log = result.stdout + result.stderr
    if error is None:
        assert result.returncode == 0, log
    else:
        assert result.returncode != 0 and error in log, log


def run(folder, *args, error=None, source=("--demo",)):
    blender("-P", str(HERE/"guides.py"), "--", *source, "--out", str(folder),
            *args, error=error)


def check_render(root):
    # A small opaque sphere on transparent film gives us a measurable PNG anchor.
    scene = root/"shot.blend"
    blender("--python-expr", """
import bpy, sys
s = bpy.context.scene
s.timeline_markers.new("cut", frame=s.frame_current).camera = s.camera
s.render.film_transparent = True
s.render.use_stamp = s.render.use_stamp_filename = s.render.use_stamp_note = True
s.render.stamp_note_text = "PRIVATE_TEST_NOTE"
s.render.stamp_font_size = 12
bpy.data.objects.remove(bpy.data.objects["Cube"], do_unlink=True)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.15, location=(.6, -.4, .25))
bpy.context.object.name = "Target"
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1])
""", "--", str(scene))
    cfg = root/"shot.json"
    cfg.write_text(json.dumps(dict(size=[192, 144], target=[0, 0, 0], distance=5,
                                   lens_mm=48, views=[[0, 0], [90, 0]],
                                   points={"centre": {"object": "Target"}})))
    folder = root/"renders"
    run(folder, "--config", str(cfg), "--render", source=("--blend", str(scene)))
    # Use Blender's PNG decoder so this test needs no external image library.
    blender("--python-expr", """
import bpy, json, sys
from pathlib import Path
errors = []
for i in range(2):
    png = Path(sys.argv[-1])/f"view-{i:02d}.png"
    raw = png.read_bytes()
    if b"shot.blend" in raw or b"PRIVATE_TEST_NOTE" in raw:
        errors.append(f"{png.name}: source filename or note in PNG metadata")
    img = bpy.data.images.load(str(png))
    w, h = img.size
    x, y = json.loads(png.with_suffix(".json").read_text())["points"]["centre"]["xy"]
    # Blender's pixel buffer starts at bottom left. Ignore edge antialiasing.
    dots = [(j % w + .5, h - j // w - .5)
            for j, alpha in enumerate(img.pixels[:][3::4]) if alpha > .5]
    if any(v < 24 or v > h-24 for u, v in dots):
        errors.append(f"{png.name}: unexpected stamp in transparent margin")
    middle = [(u, v) for u, v in dots if 24 <= v <= h-24]
    if not middle or any(abs(sum(axis)/len(middle)-expected) > 1
                         for axis, expected in zip(zip(*middle), (x, y))):
        errors.append(f"{png.name}: rendered sphere disagrees with projected centre")
if errors:
    raise AssertionError(errors)
""", "--", str(folder))


def inspect(folder):
    frames = []
    for i in range(4):
        base = folder/f"view-{i:02d}"
        points = json.loads(base.with_suffix(".json").read_text())["points"]
        svg = ET.parse(base.with_suffix(".svg"))
        assert len(svg.findall(".//{*}circle")) == len(points) == 8
        for group in svg.findall("{*}g"):
            state = group.get("id")
            assert (group.get("display") == "none") == (state in {"outside", "occluded"})
            for dot in group.findall("{*}circle"):
                record = points[dot.get("data-name")]
                assert record["state"] == state
                assert record["xy"] == [float(dot.get(attr)) for attr in ("cx", "cy")]
        frames.append(points)
    front, turn, side, above = frames
    assert all(p['state']=='clear' for p in front.values())
    assert front["bridge"]["xy"] == [240, 270]
    assert front["top"]["xy"][1] < 270 < front["chin"]["xy"][1]
    # Horizontal sensor fit, fixed depth and known test geometry.
    expected = 240 + 480*86/36 * (.71*.5)/(5-.70*math.cos(math.pi/6))
    assert abs(front["near"]["xy"][0]-expected) < .002
    assert turn["tip"]["xy"][0] < turn["bridge"]["xy"][0]
    assert side["far"]["state"] == "occluded" and side["near"]["state"] == "clear"
    assert not ET.parse(folder/"view-02.svg").findall(".//{*}polyline")
    assert above["tip"]["xy"][1] > front["tip"]["xy"][1]
    for points in frames:
        assert all(p["xyz"] == front[k]["xyz"] for k,p in points.items())
    sheet = ET.parse(folder/"preview.svg")
    ids = [e.get('id') for e in sheet.iter() if e.get('id')]
    assert len(set(ids)) == len(ids) == 5 * len(frames)


if __name__ == "__main__":
    if len(sys.argv)!=2 or not __debug__:
        raise SystemExit("Use python3 check.py /path/to/blender without -O")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        check_render(root)
        run(root/"demo")
        inspect(root/"demo")
        run(root/"demo", error="FileExistsError")
        cfg = json.loads((HERE/"block.json").read_text())
        cfg["points"]["near"]["vertex"] = -1
        override = root/"override.json"
        override.write_text(json.dumps(cfg))
        run(root/"bad", "--config", str(override), error="Invalid vertex")
        cfg["points"] = {"origin & centre": {"object":"Block"},
                         "high": {"object":"Block", "vertex":384}}
        cfg["links"] = []
        cfg["lens_mm"] = 300
        override.write_text(json.dumps(cfg))
        run(root/"tight", "--config", str(override))
        points = json.loads((root/"tight/view-00.json").read_text())["points"]
        assert points["high"]["state"] == "outside"
        assert points["origin & centre"]["state"] == "unchecked"
        ET.parse(root/"tight/view-00.svg")
    print("Projection, visibility, SVG, PNG alignment, stamp, framing and failure checks passed.")
