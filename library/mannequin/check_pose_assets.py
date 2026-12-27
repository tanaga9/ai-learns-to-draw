"""Blender background checks for pose exchange. Only generated test data."""

import hashlib
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pose_assets as assets
from check_pose import fixture, reject
from pose_panel import pose_assets, pose_categories
from pose_tools import restore, snapshot


def rows(matrix):
    return [list(row) for row in matrix]


def source(rig, path):
    bones = [
        {
            "name": b.name,
            "parent": b.parent.name if b.parent else None,
            "rest_matrix_local": rows(b.bone.matrix_local),
            "pose_matrix": rows(b.matrix),
            "matrix_basis": rows(b.matrix_basis),
        }
        for b in rig.pose.bones
    ]
    meta = {
        "id": "test",
        "name_ja": "test",
        "schema_version": 2,
        "up_axis": "Z",
        "forward_axis": "-Y",
        "units": "metres",
        "license": "test",
        "rigs": [{"rig_version": 1, "bones": bones}],
    }
    text = bpy.data.texts.new("rig.json")
    text.write(json.dumps(meta))
    bpy.data.libraries.write(str(path), {text})
    bpy.data.texts.remove(text)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(folder):
    p = fixture()
    rig = p.rig
    start = snapshot(rig)
    bone = rig.pose.bones["target"]
    bone.location.x = 0.04
    bpy.context.view_layer.update()
    expected = snapshot(rig)
    path = folder / "input.blend"
    digest = source(rig, path)
    restore(rig, start)

    def extract(sha):
        return assets.extract(
            rig,
            path,
            identifier="test",
            title="Reach",
            tags=["hand"],
            url="test",
            sha256=sha,
            category="立ち姿",
        )

    reject(p, lambda: extract("invalid"))
    record = extract(digest)
    assert snapshot(rig) == start and not bpy.data.texts.get("rig.json")
    assets.save(folder / "01.json", record)
    record = assets.read(folder / "01.json")
    assets.apply(rig, record)
    assert snapshot(rig) == expected
    restore(rig, start)
    reject(p, lambda: assets.apply(rig, dict(record, skeleton={})))
    image = bpy.data.images.new("Preview", width=128, height=128)
    image.filepath_raw = str(folder / "01.png")
    image.file_format = "PNG"
    image.save()
    legacy = dict(record, id="other", title="Other")
    del legacy["category"]
    assets.save(folder / "02.json", legacy)
    try:
        assets.install(rig, folder)
    except FileNotFoundError:
        assert not bpy.data.actions and snapshot(rig) == start
    else:
        raise AssertionError("Expected missing thumbnail")
    (folder / "02.png").write_bytes(b"broken preview")
    reject(p, lambda: assets.install(rig, folder))
    assert not bpy.data.actions
    # Blender 5.3 stores 63 usable bytes, including the two delimiters.
    assert len(assets.category_filter("姿" * 19).encode("utf-8")) == 63
    for invalid in (
        dict(record, id=""),
        dict(record, title=" "),
        dict(record, category="【bad】"),
        dict(record, category="姿" * 20),
    ):
        reject(p, lambda item=invalid: assets.make_asset(rig, item, folder / "01.png"))
        assert not bpy.data.actions
    # Blender caches failed thumbnail reads by path and modification time.
    (folder / "02.json").rename(folder / "03.json")
    image.filepath_raw = str(folder / "03.png")
    image.save()
    action, other = assets.install(rig, folder)
    assert action.name == "Reach 【立ち姿】" and "立ち姿" in action.asset_data.tags
    assert other.name == "Other" and assets.CATEGORY not in other
    assert pose_categories(pose_assets()) == ["立ち姿"]
    assert pose_assets("立ち姿") == [action] and pose_assets("立ち") == []
    assert pose_assets() == [other, action]
    assert action.preview.image_size[0] > 0 and "hand" in action.asset_data.tags
    assert other.asset_data and snapshot(rig) == start
    reject(p, lambda: assets.install(rig, folder))
    assert len(bpy.data.actions) == 2
    for b in rig.pose.bones:
        b.select = b.name == "upper"
    assets.apply_full(rig, action)
    assert snapshot(rig) == expected and rig.pose.bones["upper"].select and not bone.select
    bone.rotation_mode = "XYZ"
    reject(p, lambda: assets.apply_full(rig, action))
    print("Pose library checks passed")


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        check(Path(folder))
