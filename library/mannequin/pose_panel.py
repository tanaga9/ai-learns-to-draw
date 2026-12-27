"""Session-only Blender sidebar for rigs prepared for pose_tools. No auto-run."""

import json
import sys
from pathlib import Path

import bpy
from bpy.props import BoolProperty, EnumProperty, FloatProperty, StringProperty
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from contacts import ENDS, fit_contacts
from pose_assets import CATEGORY, IDENTIFIER, apply_full, category_filter
from pose_tools import MARK, PROFILE, START, Pose, restore, snapshot

SIDES = ("R.", "L.")
CORE = {"hips": "骨盤", "spine": "背中", "chest": "胸郭", "neck": "首", "head": "頭"}
LIMBS = {"hand": "手", "elbow": "肘の向き", "foot": "足", "knee": "膝の向き"}
ROTATE = {"head", "neck", "chest", "spine"}
TOUCH = {
    "none": (),
    "hands": ("L.hand", "R.hand"),
    "feet": ("L.foot", "R.foot"),
    "left": ("L.hand", "L.foot"),
    "right": ("R.hand", "R.foot"),
    "cross_l": ("L.hand", "R.foot"),
    "cross_r": ("R.hand", "L.foot"),
}
OPTIONS = {
    "hand": [
        ("hand", "手全体", "手の最下点"),
        ("palm", "手のひら", "掌側の表面"),
        ("tips", "指先", "指先のうち最も低い点"),
    ],
    "foot": [
        ("foot", "足全体", "足の最下点"),
        ("sole", "足裏", "足裏の最下点"),
        ("heel", "かかと", "かかとの最下点"),
        ("toes", "つま先", "つま先の最下点"),
        ("instep", "足の甲", "足の甲を下に向けてから使用"),
    ],
}


def floor_prop(key):
    return "dp_floor_" + key.replace(".", "_")


def key_for(context, controls):
    active = context.active_pose_bone
    if active and active.select:
        return next((k for k, v in controls.items() if active.name == v), None)


def label(key):
    return CORE[key] if key in CORE else ("左" if key.startswith("L.") else "右") + LIMBS[key[2:]]


def rotation_step(key, rotate_gizmo):
    # Direct viewport selection can leave the previous control's gizmo active.
    if key.endswith((".elbow", ".knee")):
        return False
    return key in ROTATE or rotate_gizmo


def gizmo(space, rotate):
    space.show_gizmo = True
    space.show_gizmo_object_translate = not rotate
    space.show_gizmo_object_rotate = rotate
    space.show_gizmo_object_scale = False
    space.overlay.show_overlays = True
    space.overlay.show_bones = True


def pick(context, pose, key):
    rig = pose.rig
    if rig.mode != "POSE":
        bpy.ops.object.mode_set(mode="POSE")
    for bone in rig.pose.bones:
        bone.select = False
    for k, name in pose.controls.items():
        if k in ("neck", "spine") or k.endswith((".elbow", ".knee")):
            pose.bones[name].hide = k != key
    bone = pose.bones[pose.controls[key]]
    bone.hide = False
    rig.data.bones.active = bone.bone
    bone.select = True
    if context.area and context.area.type == "VIEW_3D":
        gizmo(context.space_data, key in ROTATE)


def inspection(pose, z, crossings):
    results = pose.inspect(collisions=crossings)
    distances = pose.measure(height=z)
    rows = [
        f"床 Z=0    最下点  {results['lowest_mm']:+.2f} mm",
        f"IK 最大誤差  {max(results['ik_error_mm'].values()):.2f} mm",
        f"支持面 Z={z * pose.mm:g} mm  からの距離",
    ]
    labels = {k: n for k, n, _ in OPTIONS["hand"] + OPTIONS["foot"]}
    for key in ("seat", "hand", "palm", "tips", "foot", "heel", "sole", "toes", "instep"):
        if key == "seat":
            rows.append(f"座面  {distances[key]:+.2f} mm")
        else:
            name = labels[key]
            rows.append(f"{name}    右 {distances['R.' + key]:+.2f}    左 {distances['L.' + key]:+.2f}")
    if crossings:
        rows.append("自己交差の候補  ·  座標 XYZ (mm)")
        for hit in results["crossings"]:
            rows.append("   ".join(f"{v * pose.mm:.0f}" for v in hit["near"]))
        if not results["crossings"]:
            rows.append("検出なし")
    return rows


class DRAWPOSE_OT_action(bpy.types.Operator):
    bl_idname = "drawing.pose_action"
    bl_label = "Pose"
    bl_options = {"UNDO"}  # noqa: RUF012 - Blender RNA class declaration
    action: StringProperty()
    key: StringProperty()
    amount: FloatProperty()
    tip: StringProperty()

    @classmethod
    def description(cls, context, properties):
        return properties.tip or "ポーズを調整"

    def execute(self, context):
        try:
            pose = Pose(context.object)
            rig, scene = pose.rig, context.scene
            key = key_for(context, pose.controls)
            z = scene.dp_height / pose.mm
            if self.action == "pick":
                pick(context, pose, self.key)
            elif self.action == "asset":
                apply_full(rig, bpy.data.actions[self.key])
                self.report({"INFO"}, self.key)
            elif self.action == "view":
                region = next(r for r in context.area.regions if r.type == "WINDOW")
                with context.temp_override(region=region):
                    if self.key == "CAMERA":
                        bpy.ops.view3d.view_camera()
                    else:
                        bpy.ops.view3d.view_axis(type=self.key)
            elif self.action == "overlay":
                space = context.space_data
                space.show_gizmo = space.overlay.show_overlays = not space.overlay.show_overlays
            elif self.action == "gizmo":
                gizmo(context.space_data, self.key == "rotate")
            elif self.action == "mark":
                rig[MARK] = json.dumps(snapshot(rig))
                self.report({"INFO"}, "現在のポーズを記録しました")
            elif self.action in ("start", "restore"):
                restore(rig, json.loads(rig[START if self.action == "start" else MARK]))
            elif self.action == "step":
                if not key:
                    raise ValueError("Select a control")
                if rotation_step(key, context.space_data.show_gizmo_object_rotate):
                    pose.rotate(key, self.key, self.amount * scene.dp_deg)
                else:
                    delta = Vector((0, 0, 0))
                    delta["XYZ".index(self.key)] = self.amount * scene.dp_step / pose.mm
                    pose.move({key: pose.position(key) + delta})
            elif self.action == "batch":
                pair = TOUCH[scene.dp_touch]
                report = fit_contacts(
                    pose,
                    [k for k in ENDS if k not in pair and getattr(scene, floor_prop(k))],
                    seat_mm=scene.dp_seat_height if scene.dp_seated else None,
                    pair=pair,
                )
                errors = report["contact_error_mm"]
                worst = max(errors, key=lambda k: abs(errors[k]))
                part = {"touch": "身体同士", "seat": "座面"}.get(worst) or label(worst)
                level = "WARNING" if abs(errors[worst]) > 2 else "INFO"
                self.report({level}, f"最大のずれ  {part}  {abs(errors[worst]):.1f} mm")
            elif self.action == "fit":
                if self.key == "both":
                    regions = [s + "foot" for s in SIDES]
                elif key == "hips":
                    regions = ["seat"]
                elif key and key[2:] in OPTIONS:
                    regions = [key[:2] + getattr(scene, "dp_" + key[2:])]
                else:
                    raise ValueError("Select hands, feet or pelvis")
                values = pose.fit(regions, height=z, gap_mm=scene.dp_gap, tilt=scene.dp_tilt)
                self.report({"INFO"}, "   ".join(f"{r}  {values[r]:.2f} mm" for r in regions))
            elif self.action == "inspect":
                lines = inspection(pose, z, self.key == "crossings")

                def draw(menu, ctx):
                    for line in lines:
                        menu.layout.label(text=line)

                context.window_manager.popup_menu(draw, title="接地の確認", icon="INFO")
            else:
                return {"CANCELLED"}
        except (ValueError, RuntimeError, KeyError) as exc:
            self.report({"WARNING"}, str(exc))
            return {"CANCELLED"}
        return {"FINISHED"}


def button(row, text, action, key="", tip="", active=False, amount=0.0, icon="NONE"):
    op = row.operator("drawing.pose_action", text=text, depress=active, icon=icon)
    op.action, op.key, op.tip, op.amount = action, key, tip, amount


def pose_assets(category=""):
    return sorted(
        (
            a
            for a in bpy.data.actions
            if a.asset_data
            and a.get(IDENTIFIER)
            and not a.library
            and (not category or a.get(CATEGORY) == category)
        ),
        key=lambda a: a.name,
    )


def pose_categories(assets):
    return list(dict.fromkeys(a[CATEGORY] for a in assets if a.get(CATEGORY)))


def pose_shelf(context):
    for region in context.area.regions:
        if region.type == "ASSET_SHELF":
            with context.temp_override(region=region):
                shelf = getattr(context, "asset_shelf", None)
                if shelf and shelf.bl_idname == "VIEW3D_AST_pose_library":
                    return shelf
    return None


def current_category(context, categories):
    if context.mode != "POSE" or not categories:
        return ""
    shelf = pose_shelf(context)
    query = shelf.search_filter if shelf else context.window_manager.dp_pose_filter
    return next((c for c in categories if category_filter(c) == query), "")


class DRAWPOSE_OT_category(bpy.types.Operator):
    bl_idname = "drawing.pose_category"
    bl_label = "ポーズを絞り込む"
    bl_description = "下のサムネイルと全身ポーズの一覧を切り替えます"
    category: StringProperty()

    @classmethod
    def poll(cls, context):
        return (
            context.area is not None
            and context.area.type == "VIEW_3D"
            and context.mode == "POSE"
            and context.object is not None
            and PROFILE in context.object
        )

    def execute(self, context):
        query = category_filter(self.category)
        context.window_manager.dp_pose_filter = query
        context.space_data.show_region_asset_shelf = True
        shelf = pose_shelf(context)
        if shelf:
            shelf.search_filter = query
        context.area.tag_redraw()
        return {"FINISHED"}


class DRAWPOSE_PT_library(bpy.types.Panel):
    bl_label = "全身ポーズ"
    bl_space_type = "VIEW_3D"
    bl_region_type = "HEADER"
    bl_ui_units_x = 40

    def draw(self, context):
        root = self.layout
        assets = pose_assets()
        category = current_category(context, pose_categories(assets))
        if category:
            assets = pose_assets(category)
        root.label(text="名前をクリックして全身に適用  ·  部位の選択は維持します")
        columns, scale = (6, 2.7) if len(assets) > 18 else (5, 5.5)
        if category and len(assets) <= 6:
            columns, scale = 3, 8.5
        grid = root.grid_flow(row_major=True, columns=columns, even_columns=True, even_rows=True)
        for asset in assets:
            col = grid.column(align=True)
            col.template_icon(icon_value=asset.preview_ensure().icon_id, scale=scale)
            title = asset.name.removesuffix(" " + category_filter(asset.get(CATEGORY, "")))
            button(col, title, "asset", asset.name, asset.asset_data.description)


class DRAWPOSE_PT_panel(bpy.types.Panel):
    bl_label = "ポーズ調整"
    bl_idname = "DRAWPOSE_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Pose"
    bl_order = 0

    @classmethod
    def poll(cls, context):
        return context.object and PROFILE in context.object and context.object.type == "ARMATURE"

    def draw(self, context):
        rig, scene, space = context.object, context.scene, context.space_data
        root = self.layout
        key = key_for(context, json.loads(rig[PROFILE])["controls"])
        assets = pose_assets()
        if assets:
            categories = pose_categories(assets)
            active = current_category(context, categories)
            if categories and context.mode != "POSE":
                root.label(text="カテゴリ選択はポーズモードで", icon="INFO")
            elif categories:
                grid = root.grid_flow(row_major=True, columns=3, even_columns=True, align=True)
                for name in ["", *categories]:
                    grid.operator(
                        "drawing.pose_category", text=name or "すべて", depress=name == active
                    ).category = name
            count = len(pose_assets(active)) if active else len(assets)
            root.popover(
                panel="DRAWPOSE_PT_library",
                text=f"全身ポーズ  ·  {active or '一覧'}  {count}",
                icon="ASSET_MANAGER",
            )
        row = root.row(align=True)
        button(
            row,
            "操作枠",
            "overlay",
            tip="操作枠の表示を切り替え",
            active=space.overlay.show_overlays,
            icon="OVERLAY",
        )
        if "Beige" in rig:
            row.prop(rig, '["Beige"]', text="ベージュ", toggle=True)
        row = root.row(align=True)
        for axis, title in (
            ("FRONT", "正面"),
            ("RIGHT", "側面"),
            ("TOP", "上面"),
            ("CAMERA", "カメラ"),
        ):
            button(row, title, "view", axis, "視点を変更。カメラ位置はそのままです")
        box = root.box()
        row = box.row()
        row.label(text="本人の右", icon="TRIA_LEFT")
        row.label(text="本人の左", icon="TRIA_RIGHT")
        for part in LIMBS:
            row = box.row(align=True)
            row.scale_y = 1.12
            for side in SIDES:
                k = side + part
                button(row, label(k), "pick", k, "選択して矢印をドラッグ  ·  G で移動", key == k)
        row = box.row(align=True)
        for k, title in CORE.items():
            button(row, title, "pick", k, "骨盤は移動可  ·  R で回転", key == k)
        edit = root.column(align=True)
        if key:
            edit.label(text=label(key), icon="BONE_DATA")
            rotate = rotation_step(key, space.show_gizmo_object_rotate)
            row = edit.row(align=True)
            for mode, title, icon in (
                ("move", "移動", "ORIENTATION_GLOBAL"),
                ("rotate", "回転", "DRIVER_ROTATIONAL_DIFFERENCE"),
            ):
                item = row.row(align=True)
                item.enabled = (
                    key not in ROTATE if mode == "move" else not key.endswith((".elbow", ".knee"))
                )
                button(
                    item,
                    title,
                    "gizmo",
                    mode,
                    "矢印またはリングをドラッグ",
                    item.enabled
                    and (
                        space.show_gizmo_object_rotate
                        if mode == "rotate"
                        else space.show_gizmo_object_translate
                    ),
                    icon=icon,
                )
            edit.prop(scene, "dp_deg" if rotate else "dp_step")
            for axis in "XYZ":
                row = edit.row(align=True)
                for sign in (-1, 1):
                    button(
                        row,
                        axis + (" −" if sign < 0 else " +"),
                        "step",
                        axis,
                        "ワールド軸で微調整",
                        amount=sign,
                    )
        else:
            edit.label(text="上のボタンで部位を選択")
        box = root.box()
        box.label(text="接地  ·  水平面", icon="SNAP_FACE")
        col = box.column(align=True)
        col.prop(scene, "dp_height")
        col.prop(scene, "dp_gap")
        if key and (key == "hips" or key[2:] in OPTIONS):
            if key != "hips":
                col.prop(scene, "dp_" + key[2:], text="")
                if getattr(scene, "dp_" + key[2:]) != key[2:]:
                    col.prop(scene, "dp_tilt")
            button(col, label(key) + " を合わせる", "fit", tip="指定した部位の最下点を支持面に合わせる")
        button(col, "両足を合わせる", "fit", "both", "左右それぞれの足の最下点を合わせる")
        row = box.row(align=True)
        button(row, "距離", "inspect", tip="接地距離とIKの誤差を確認")
        button(row, "自己交差", "inspect", "crossings", "身体のメッシュが交差する位置を調べる")
        row = root.row(align=True)
        button(row, "記録", "mark", tip="現在のポーズを一時記録。前の記録を置き換えます")
        back = row.row(align=True)
        back.enabled = MARK in rig
        button(back, "復元", "restore", tip="記録したポーズに戻す")
        button(row, "初期姿勢", "start", tip="準備時のポーズに戻す。カメラと配色は維持")
        root.label(text="G 移動   R 回転   Ctrl Z 取消")


class DRAWPOSE_PT_contacts(bpy.types.Panel):
    bl_label = "接触をまとめて補正"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Pose"
    bl_parent_id = "DRAWPOSE_PT_panel"
    bl_options = {"DEFAULT_CLOSED"}  # noqa: RUF012

    def draw(self, context):
        scene, root = context.scene, self.layout
        root.label(text="床に合わせる部位（Z = 0）")
        pair = TOUCH[scene.dp_touch]
        for part in ("hand", "foot"):
            row = root.row(align=True)
            for side in SIDES:
                key = side + part
                if key in pair:
                    row.label(text=label(key) + "（接触）")
                else:
                    row.prop(scene, floor_prop(key), text=label(key), toggle=True)
        row = root.row(align=True)
        row.prop(scene, "dp_seated")
        if scene.dp_seated:
            row.prop(scene, "dp_seat_height")
        root.prop(scene, "dp_touch")
        button(root, "一括補正", "batch", tip="手足の最下点と座面を合わせ、指定した2部位を近づけます")


def reveal():
    for win in bpy.context.window_manager.windows:
        obj = win.view_layer.objects.active
        if not obj or obj.type != "ARMATURE" or PROFILE not in obj:
            continue
        for area in win.screen.areas:
            if area.type != "VIEW_3D":
                continue
            area.spaces.active.show_region_ui = True
            for region in area.regions:
                if region.type == "UI":
                    region.active_panel_category = "Pose"
            area.tag_redraw()


def register():
    for cls in (
        DRAWPOSE_OT_action,
        DRAWPOSE_OT_category,
        DRAWPOSE_PT_library,
        DRAWPOSE_PT_panel,
        DRAWPOSE_PT_contacts,
    ):
        bpy.utils.register_class(cls)
    bpy.types.WindowManager.dp_pose_filter = StringProperty(options={"SKIP_SAVE"})
    scene = bpy.types.Scene
    for key in ENDS:
        setattr(scene, floor_prop(key), BoolProperty(name=label(key)))
    scene.dp_seated = BoolProperty(name="座面")
    scene.dp_seat_height = FloatProperty(name="座面高 (mm)", min=0, soft_max=800)
    items = [(key, "と".join(map(label, pair)) or "なし", "") for key, pair in TOUCH.items()]
    scene.dp_touch = EnumProperty(name="近づける", items=items)
    scene.dp_height = FloatProperty(name="高さ (mm)", default=0, soft_min=-500, soft_max=1500)
    scene.dp_gap = FloatProperty(name="隙間 (mm)", min=0, soft_max=10, default=0.5)
    scene.dp_tilt = BoolProperty(name="傾きも補正 (最大20°)", default=False)
    scene.dp_step = FloatProperty(name="移動幅 (mm)", min=0.1, soft_max=100, default=10)
    scene.dp_deg = FloatProperty(name="角度 (°)", min=0.1, soft_max=45, default=5)
    for part, options in OPTIONS.items():
        setattr(scene, "dp_" + part, EnumProperty(items=options))
    if not bpy.app.background:
        bpy.app.timers.register(reveal, first_interval=0.75)


if __name__ == "__main__":
    register()
