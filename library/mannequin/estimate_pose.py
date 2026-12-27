"""Extract a single full-body reference in camera coordinates, outside Blender."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageOps

from library.mannequin.approval import require_layout_approval

# Anatomical sides, never screen sides. Indices for BlazePose and COCO WholeBody.
PAIRS = {
    "Ear": ((7, 8), (3, 4)),
    "Arm": ((11, 12), (5, 6)),
    "ForeArm": ((13, 14), (7, 8)),
    "Hand": ((15, 16), (9, 10)),
    "UpLeg": ((23, 24), (11, 12)),
    "Leg": ((25, 26), (13, 14)),
    "Foot": ((27, 28), (15, 16)),
    "Toe": ((31, 32), (17, 20)),
    "Heel": ((29, 30), (19, 22)),
    "Index": ((19, 20), (99, 120)),
}


def digest(path):
    with path.open("rb") as f:
        h = hashlib.sha256()
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
        return h.hexdigest()


def named(xy, xyz, scores, backend):
    indices = {"Nose": 0}
    for part, pairs in PAIRS.items():
        indices.update(zip(("Left" + part, "Right" + part), pairs[backend]))
    centre = (xyz[indices["LeftUpLeg"]] + xyz[indices["RightUpLeg"]]) / 2
    camera = (xyz - centre) * [1, -1, -1]
    return {
        k: {"xy": xy[i].tolist(), "xyz": camera[i].tolist(), "score": float(scores[i])}
        for k, i in indices.items()
    }


class MediaPipe:
    def __init__(self, path):
        import mediapipe as mp

        self.mp = mp
        vision = mp.tasks.vision
        self.task = vision.PoseLandmarker.create_from_options(
            vision.PoseLandmarkerOptions(
                base_options=mp.tasks.BaseOptions(model_asset_path=str(path)), num_poses=1
            )
        )

    def __call__(self, rgb):
        image = self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=rgb)
        result = self.task.detect(image)
        if not result.pose_world_landmarks:
            raise ValueError("No pose detected")
        screen = result.pose_landmarks[0]
        return named(
            np.array([[v.x, v.y] for v in screen]),
            np.array([[v.x, v.y, v.z] for v in result.pose_world_landmarks[0]]),
            [min(v.visibility, v.presence) for v in screen],
            0,
        )

    def close(self):
        self.task.close()


def image_scale(xy, depth):
    """Approximate metres/pixel for weak perspective using typical limb lengths."""
    ratios = []
    for i, j, length in ((5, 7, 0.29), (7, 9, 0.25), (11, 13, 0.43), (13, 15, 0.43), (5, 11, 0.48)):
        for k in (0, 1):
            width = np.linalg.norm(xy[i + k] - xy[j + k])
            dz = depth[i + k] - depth[j + k]
            if width > 1 and abs(dz) < 0.95 * length:
                ratios.append(np.sqrt(length**2 - dz**2) / width)
    if len(ratios) < 3:
        raise ValueError("Could not recover scale from limb detections")
    return np.median(ratios)


class RTMW3D:
    def __init__(self, path):
        import onnxruntime as ort

        self.session = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])
        (self.input,) = self.session.get_inputs()
        if self.input.shape[1:] != [3, 384, 288]:
            raise ValueError("Expected a 384 x 288 RTMW3D model")

    def __call__(self, rgb):
        import cv2

        h, w = rgb.shape[:2]
        scale = min(288 / w, 384 / h) / 1.25
        offset = np.array([144, 192]) - scale * np.array([w, h]) / 2
        cropped = cv2.warpAffine(rgb, np.column_stack((np.eye(2) * scale, offset)), (288, 384))
        tensor = (cropped - [123.675, 116.28, 103.53]) / [58.395, 57.12, 57.375]
        outputs = self.session.run(
            None, {self.input.name: tensor.transpose(2, 0, 1)[None].astype(np.float32)}
        )
        return self.decode(outputs, scale, offset, w, h)

    @staticmethod
    def decode(outputs, scale, offset, w, h):
        if [a.shape for a in outputs] != [(1, 133, n) for n in (576, 768, 576)]:
            raise ValueError("Expected three 133-joint SimCC heads")
        if not all(np.isfinite(a).all() for a in outputs):
            raise ValueError("Non-finite RTMW3D output")
        # RTMLib RTMPose3d convention. X/Y bins are image coordinates, Z is relative depth.
        x, y, z = [a[0].argmax(axis=1) / 2 for a in outputs]
        scores = np.minimum(outputs[0][0].max(axis=1), outputs[1][0].max(axis=1))
        # This top-down model also produces peaks on empty crops. Check only the
        # twelve major body joints, so face and finger scores cannot mask a miss.
        if np.count_nonzero(scores[5:17] >= 0.5) < 6:
            raise ValueError("Too few reliable body landmarks in the person crop")
        depth = (z / 192 - 1) * 2.1744869
        pixels = (np.column_stack((x, y)) - offset) / scale
        xyz = np.column_stack((pixels * image_scale(pixels, depth), depth))
        return named(pixels / [w, h], xyz, scores, 1)

    def close(self):
        self.session = None


def overlay(image, points):
    """Plot anatomical left in turquoise, right in orange and weak points in white."""
    image = image.convert("RGB")
    image.thumbnail((1440, 1440))
    out = Image.blend(image, Image.new("RGB", image.size, "#fbfbfc"), 0.27)
    draw = ImageDraw.Draw(out)
    width = max(1, round(max(image.size) / 115))

    def point(key):
        return tuple(int(x * dim) for x, dim in zip(points[key]["xy"], image.size))

    def line(keys, color):
        path = [point(k) for k in keys]
        draw.line(path, "#192c3a", width=round(width * 1.6), joint="curve")
        draw.line(path, color, width=width, joint="curve")

    for part in ("UpLeg", "Arm"):
        line(["Left" + part, "Right" + part], "#ffffff")
    for side, color in (("Right", "#ff9e43"), ("Left", "#16dfd1")):
        keys = [side + k for k in ("Hand", "ForeArm", "Arm", "UpLeg", "Leg", "Foot", "Toe")]
        line(keys, color)
        for key in keys:
            x, y = point(key)
            r = round(width * 1.2)
            draw.ellipse(
                (x - r, y - r, x + r, y + r),
                fill=color if points[key]["score"] >= 0.5 else "#fff",
                outline="#172a39",
                width=max(1, round(width * 0.4)),
            )
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("backend", choices=["mediapipe", "rtmw3d"])
    parser.add_argument("model", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("images", type=Path, nargs="+")
    parser.add_argument(
        "--overlay", action="store_true", help="Save a diagnostic JPEG containing the input"
    )
    args = parser.parse_args()
    require_layout_approval(args.out / "landmarks.json")
    if not args.model.is_file():
        parser.error("Supply a local model file")
    targets = [args.out / f"{path.stem}-{args.backend}.json" for path in args.images]
    if args.overlay and any(p.with_suffix(".jpg").exists() for p in targets):
        parser.error("An overlay already exists")
    if len(set(targets)) != len(targets) or any(p.exists() for p in targets):
        parser.error("Choose distinct input stems and a fresh output directory")
    args.out.mkdir(parents=True, exist_ok=True)
    model_hash = digest(args.model)
    estimator = (MediaPipe if args.backend == "mediapipe" else RTMW3D)(args.model)
    failed = False
    try:
        for path, target in zip(args.images, targets):
            try:
                with Image.open(path) as im:
                    rgb = np.asarray(ImageOps.exif_transpose(im).convert("RGB"))
                record = {
                    "schema": "camera-pose/1",
                    "backend": args.backend,
                    "model_sha256": model_hash,
                    "image_sha256": digest(path),
                    "size": list(rgb.shape[1::-1]),
                    "points": estimator(rgb),
                }
                data = json.dumps(record, indent=2, allow_nan=False)
                with target.open("x", encoding="utf-8") as f:
                    f.write(data + "\n")
                if args.overlay:
                    with target.with_suffix(".jpg").open("xb") as f:
                        overlay(Image.fromarray(rgb), record["points"]).save(f, "JPEG", quality=95)
                print(target)
            except (ValueError, OSError) as exc:
                print(f"{path}: {exc}")
                failed = True
    finally:
        estimator.close()
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
