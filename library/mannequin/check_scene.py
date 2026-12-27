"""Run a headless scene-builder integration check with the supplied Blender."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

from PIL import Image

HERE = Path(__file__).resolve().parent
PRESETS = HERE / "scene_presets.json"


def run(blender, *args, error=None):
    result = subprocess.run(
        [blender, "-b", "--factory-startup", "--disable-autoexec", "--python-exit-code", "1",
         *args], capture_output=True, text=True, timeout=90,
    )
    if error:
        assert result.returncode and error in result.stdout + result.stderr, result
    else:
        assert result.returncode == 0, result.stdout + result.stderr
    return result.stdout


def check_camera(blender, root):
    def path(name):
        return root / (name + ".blend")

    before, same, moved, shifted, border, crop = map(path, ("before", "same", "moved", "shifted", "border", "crop"))
    run(blender, "--python-expr", """
import bpy, sys
from pathlib import Path

def save(name):
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]) / (name + ".blend")))

cam = bpy.context.scene.camera
save("before")
cam.name = "Renamed only"
save("same")
cam.location.z += 1
save("moved")
cam.data.shift_x += .05
save("shifted")
render = bpy.context.scene.render
render.use_border = True
render.border_max_x = .8
render.use_crop_to_border = False
save("border")
render.use_crop_to_border = True
save("crop")
bpy.data.objects["Cube"].location.z += .5
save("figure")
render.resolution_percentage = 50
save("resized")
bpy.data.objects["Light"].data.energy *= .5
save("relit")
tree = bpy.context.scene.world.node_tree
strength = tree.nodes["Background"].inputs["Strength"]
strength.default_value += .3
save("world")
bpy.context.scene.view_settings.exposure += .5
save("exposure")
override = bpy.context.scene.world.copy()
override.node_tree.nodes["Background"].inputs["Strength"].default_value += 1
bpy.context.view_layer.world_override = override
save("layer-world")
bpy.context.view_layer.world_override = None
render.image_settings.color_management = "OVERRIDE"
save("override")
render.image_settings.view_settings.exposure += 1
save("output-exposure")
render.image_settings.color_management = "FOLLOW_SCENE"
bpy.data.objects["Light"].users_collection[0].hide_render = True
save("hidden")
tree.links.new(tree.nodes.new("ShaderNodeValue").outputs[0], strength)
save("custom")
""", "--", str(root))

    def compare(first, second, error=None, *, viewpoint=False, match=False):
        options = ["--viewpoint"] if viewpoint else ["--match-setup"] if match else []
        return run(blender, "-P", str(HERE / "check_camera.py"), "--",
                   str(first), str(second), *options, error=error)

    compare(before, same, "Saved camera unchanged")
    compare(before, root / "missing.blend", "Ask the user to save")
    compare(before, root / "file_autosave.blend", "recovery data")
    assert '"changed": ["transform"]' in compare(before, moved, viewpoint=True)
    assert '"changed": ["projection"]' in compare(moved, shifted)
    compare(moved, shifted, "Saved viewpoint unchanged", viewpoint=True)
    assert '"changed": ["border"]' in compare(shifted, border)
    assert '"changed": ["border"]' in compare(border, crop)
    compare(border, crop, "Saved viewpoint unchanged", viewpoint=True)
    assert '"changed": []' in compare(crop, path("figure"), match=True)
    for first, second, field in (
        ("before", "moved", "transform"), ("moved", "shifted", "projection"), ("border", "crop", "border"),
        ("figure", "resized", "output"), ("resized", "relit", "lights"), ("relit", "world", "world"),
        ("world", "exposure", "display"), ("exposure", "layer-world", "world"),
        ("override", "output-exposure", "display"), ("exposure", "hidden", "lights"),
    ):
        compare(path(first), path(second), "Saved setup differs in " + field, match=True)
    compare(before, path("custom"), "Inspect the custom world lighting manually", match=True)
    backup = root / "scene.blend1"
    backup.write_bytes(moved.read_bytes())
    alias = root / "working.blend"
    alias.symlink_to(backup)
    compare(before, alias, "recovery data")


def build(blender, out, *args, pose="shoulder-touch", light="window-left", error=None, source=None):
    run(blender, "-P", str(HERE / "scene_builder.py"), "--", *(source or ("--demo",)),
        "--out", str(out), "--pose", pose, "--light", light, *map(str, args), error=error)


def read(path):
    return json.loads(path.read_text())


def view_file(folder, camera, kind):
    return folder / read(folder / "index.json")["views"][camera][kind]


def check_lighting(path, size, masks):
    meta = read(path)
    assert meta["size"] == size
    assert set(meta["passes"]) == {"render", "value", "direct", "ao", "depth", "normal"}
    assert set(meta["masks"]) == set(masks)
    for key, name in meta["passes"].items():
        with Image.open(path.parent / name) as image:
            assert image.size == tuple(size)
            lo, hi = image.convert("L").getextrema()
            assert hi > lo, key
            if key in ("value", "ao", "depth"):
                assert image.getchannel("R").tobytes() == image.getchannel("G").tobytes()
    for key, data in meta["masks"].items():
        with Image.open(path.parent / data["file"]) as image:
            assert image.size == tuple(size)
            counts = image.convert("L").histogram()
            assert counts[255] == data["visible_pixels"] > 0
            assert counts[0] + counts[255] == size[0] * size[1]
            if key == "heads":
                assert image.getbbox()[3] < size[1] / 2
    assert not list(path.parent.rglob("*.exr"))


def check(blender, root):
    config = read(PRESETS)
    config["size"] = [240, 160]
    config["points"]["torso-centre"] = {"object": "Lead torso", "surface": True}
    preset = root / "presets.json"
    config["cameras"]["index"] = config["cameras"]["front"]
    preset.write_text(json.dumps(config))
    collision = root / "collision"
    build(blender, collision, "--config", preset, "--camera", "index")
    catalog = collision / "index.json"
    entry = read(catalog)["views"]["index"]
    points = collision / entry["points"]
    assert points != catalog
    assert "friend-palm" in read(points)["points"]
    assert (collision / entry["overlay"]).is_file()

    del config["cameras"]["index"]
    preset.write_text(json.dumps(config))
    touch = root / "touch"
    build(blender, touch, "--config", preset, "--render")
    front, oblique = (read(view_file(touch, camera, "points")) for camera in ("front", "oblique"))
    assert set(read(touch / "index.json")["views"]) == {"front", "oblique"}
    for name, view in (("front", front), ("oblique", oblique)):
        assert view["contacts"]["palm-to-shoulder"]["state"] == "within_tolerance"
        assert view["points"]["lead-crown"]["state"] == "unchecked"
        assert view["points"]["friend-palm"]["state"] in ("clear", "occluded")
        assert view["points"]["torso-centre"]["state"] == "occluded"
        svg = ET.parse(view_file(touch, name, "overlay")).getroot()
        assert svg.get("viewBox") == "0 0 240 160"
        for circle in svg.iter("{http://www.w3.org/2000/svg}circle"):
            assert [float(circle.get(k)) for k in ("cx", "cy")] == view["points"][circle.get("data-name")]["xy"]
        png = view_file(touch, name, "render").read_bytes()
        assert int.from_bytes(png[16:20], "big") == 240
        assert int.from_bytes(png[20:24], "big") == 160
    assert front["points"]["lead-shoulder"]["xyz"] == oblique["points"]["lead-shoulder"]["xyz"]
    assert front["points"]["lead-shoulder"]["xy"] != oblique["points"]["lead-shoulder"]["xy"]
    assert "lighting" not in read(touch / "index.json")["views"]["front"]
    lit = root / "lit"
    build(blender, lit, "--config", preset, "--lighting-guides")
    for camera in ("front", "oblique"):
        check_lighting(view_file(lit, camera, "lighting"), config["size"], config["shadow_masks"])
    wrong = root / "wrong-mask"
    preset.write_text(json.dumps(dict(config, shadow_masks={"shoe": {"objects": ["Missing"]}})))
    build(blender, wrong, "--config", preset, "--lighting-guides", error="Missing objects entry")
    assert not wrong.exists()
    preset.write_text(json.dumps(config))

    lift = root / "lift"
    build(blender, lift, "--config", preset, "--camera", "oblique",
          pose="hand-lifted", light="window-right")
    view = read(view_file(lift, "oblique", "points"))
    assert view["lighting"] == "window-right"
    assert view["contacts"]["palm-to-shoulder"]["state"] == "separated"
    for key in ("friend-palm", "friend-elbow", "friend-wrist"):
        assert view["points"][key]["xyz"] != oblique["points"][key]["xyz"]
    for key in ("friend-temple-a", "friend-temple-b"):
        assert view["points"][key] == oblique["points"][key]
        assert front["points"][key]["xy"] != oblique["points"][key]["xy"]
    assert view["points"]["lead-shoulder"] == oblique["points"]["lead-shoulder"]
    assert set(read(lift / "index.json")["views"]) == {"oblique"}
    build(blender, lift, error="Choose a new output directory")

    config["points"]["friend-palm"]["bone"] = "missing"
    preset.write_text(json.dumps(config))
    bad = root / "bad"
    build(blender, bad, "--config", preset, error="Missing joint for friend-palm")
    assert not bad.exists()

    scene = root / "rig.blend"
    run(blender, "--python-expr", """
import bpy, sys
bpy.ops.object.armature_add()
rig = bpy.context.object
rig.name = "FixtureRig"
s = bpy.context.scene
s.render.engine = "CYCLES"
s.cycles.samples = 2
s.render.resolution_x, s.render.resolution_y = 120, 88
s.render.resolution_percentage = 100
s.camera.name = "Saved view"
bpy.context.window.view_layer = s.view_layers.new("Saved lighting")
mesh = bpy.data.objects["Cube"].data
mesh.materials.clear()
for name in ("Sides", "Top"):
    mesh.materials.append(bpy.data.materials.new(name))
for face in mesh.polygons:
    face.material_index = int(face.normal.z > .9)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1])
""", "--", str(scene))
    config["points"] = {"joint": {"object": "FixtureRig", "bone": "Bone"}}
    config["occluders"] = []
    config["contacts"] = {}
    config["poses"]["shoulder-touch"] = {"rotations": [["FixtureRig", "Bone", [12, 0, 0]]]}
    preset.write_text(json.dumps(config))
    prior = scene.read_bytes()
    output = root / "rig"
    build(blender, output, "--config", preset, "--camera", "front", source=("--blend", str(scene)))
    assert read(view_file(output, "front", "points"))["points"]["joint"]["state"] == "unchecked"
    saved = root / "saved"
    masks = {"whole": {"objects": ["Cube"]}, "top": {"materials": ["Top"]},
             "sides": {"objects": ["Cube"], "materials": ["Sides"]}}
    preset.write_text(json.dumps({"shadow_masks": masks}))
    run(blender, "-P", str(HERE / "lighting_guides.py"), "--", "--blend", str(scene),
        "--config", str(preset), "--out", str(saved))
    check_lighting(saved / "lighting.json", [120, 88], masks)
    meta = read(saved / "lighting.json")
    assert meta["camera"] == "Saved view"
    assert meta["layer"] == "Saved lighting"
    pixels = {key: data["visible_pixels"] for key, data in meta["masks"].items()}
    assert pixels["top"] + pixels["sides"] == pixels["whole"]
    assert scene.read_bytes() == prior


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        check_camera(sys.argv[1], Path(tmp))
        check(sys.argv[1], Path(tmp))
    print("Scene Builder integration checks passed.")
