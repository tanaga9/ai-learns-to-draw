"""Registered raster layers and exact pixel checks in stored sRGB coordinates."""
from base64 import b64encode
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageFilter


def _check_samples(image):
    if image.mode not in ("1", "L", "LA", "P", "PA", "RGB", "RGBA"):
        raise ValueError("Convert to 8-bit sRGB before processing")
    # Pillow can expose a 16-bit colour PNG as RGB(A) even before decoding.
    # Check the IHDR bit depth while the original stream is still available.
    if image.format == "PNG" and getattr(image, "fp", None) is not None:
        stream = image.fp
        position = stream.tell()
        try:
            stream.seek(24)
            if stream.read(1) == b"\x10":
                raise ValueError("Convert 16-bit PNGs to 8-bit sRGB before processing")
        finally:
            stream.seek(position)


def _rgba(image):
    _check_samples(image)
    return image.convert("RGBA")


def still(source):
    """Read a single, already oriented frame. Never silently rescale or rotate."""
    with Image.open(source, formats=["PNG", "JPEG", "WEBP"]) as image:
        _check_samples(image)
        if getattr(image, "n_frames", 1) != 1 or image.getexif().get(274, 1) != 1:
            raise ValueError("Expected one still in display orientation")
        frame = image.copy()
    return frame


def registered(size, *images):
    if any(im.size != size for im in images):
        raise ValueError("All images must share the same frame")


def opaque_rgb(image):
    """Prepare stored 8-bit colour samples for detection and measurement."""
    _check_samples(image)
    if image.mode == "RGB" and "transparency" not in image.info:
        return image
    if image.convert("RGBA").getchannel("A").getextrema() != (255, 255):
        raise ValueError("Flatten the image on its intended background before measuring detail")
    return image.convert("RGB")


def stencil(mask, size, *, require_split=True):
    if mask.size != size or mask.mode != "L" or "transparency" in mask.info:
        raise ValueError("Mask must be opaque grayscale at the working size")
    bins = mask.histogram()
    if any(bins[1:255]) or (require_split and not (bins[0] and bins[255])):
        raise ValueError("Mask must be binary with the required black and white regions")
    return mask


def edit_mask(area, *, grow=0, protect=None):
    """Any nonzero coverage opens the area. Apply hard exclusions last."""
    if area.mode != "L" or "transparency" in area.info or type(grow) is not int:
        raise ValueError("Use grayscale coverage and an integer radius")
    mask = area.point(lambda v: 255 if v else 0)
    if abs(grow) > max(area.size):
        raise ValueError("Radius exceeds the frame")
    # Repeated square dilation or erosion. The image edge repeats outwards.
    if grow:
        op = ImageFilter.MaxFilter if grow > 0 else ImageFilter.MinFilter
        for _ in range(abs(grow)):
            mask = mask.filter(op(3))
    if protect is not None:
        mask.paste(0, mask=stencil(protect, area.size, require_split=False))
    return stencil(mask, area.size)


def changed(a, b):
    """One white pixel for any changed channel, including RGB under zero alpha."""
    registered(a.size, b)
    diff = ImageChops.difference(_rgba(a), _rgba(b))
    r, g, b, alpha = diff.split()
    return ImageChops.lighter(ImageChops.lighter(r, g), ImageChops.lighter(b, alpha)).point(
        lambda v: 255 if v else 0)


def _coverage(mask, size, protection):
    stencil(mask, size)
    if protection is None:
        return mask
    if protection.size != size or protection.mode != "L" or "transparency" in protection.info:
        raise ValueError("Protection must be opaque grayscale at the working size")
    return ImageChops.subtract(mask, protection)


def _blend(guide, result, coverage):
    guide, result = _rgba(guide), _rgba(result)
    if any(coverage.histogram()[1:255]):
        partial = coverage.point(lambda v: 255 if 0 < v < 255 else 0)
        alpha = ImageChops.darker(guide.getchannel("A"), result.getchannel("A"))
        if ImageChops.subtract(partial, alpha).getbbox():
            raise ValueError("Partial protection requires opaque pixels in both images")
    return Image.composite(result, guide, coverage)


def restore(guide, result, mask, *, protection=None):
    registered(guide.size, result)
    return _blend(guide, result, _coverage(mask, guide.size, protection))


def verify(guide, result, mask, exported, *, protection=None):
    """Check hard locks, fully editable pixels and any partial blends separately."""
    registered(guide.size, result, exported)
    coverage = _coverage(mask, guide.size, protection)
    protected = coverage.point(lambda v: 255 if v == 0 else 0)
    editable = coverage.point(lambda v: 255 if v == 255 else 0)

    def count(a, b, region):
        return ImageChops.multiply(changed(a, b), region).histogram()[255]

    report = dict(protected=protected.histogram()[255], raw_drift=count(guide, result, protected),
                  protected_drift=count(guide, exported, protected),
                  editable_drift=count(result, exported, editable))
    if protection is not None:
        partial = coverage.point(lambda v: 255 if 0 < v < 255 else 0)
        report.update(locked_inside=report["protected"] - mask.histogram()[0],
                      blended=partial.histogram()[255],
                      blended_drift=count(_blend(guide, result, coverage), exported, partial))
    return report


def export_drift(report):
    """Count mismatches on the final export. The raw return may have drifted."""
    return report["protected_drift"] + report["editable_drift"] + report.get("blended_drift", 0)


def png(image):
    data = BytesIO()
    copy = image.copy()
    copy.info.clear()
    copy.save(data, "PNG")
    return data.getvalue()


def save_restored(folder, guide, result, mask, *, protection=None):
    output = Path(folder)
    data = png(restore(guide, result, mask, protection=protection))
    report = verify(guide, result, mask, still(BytesIO(data)), protection=protection)
    if export_drift(report):
        raise ValueError("PNG failed the pixel check")
    output.mkdir(parents=True, exist_ok=False)
    (output / "protected.png").write_bytes(data)
    (output / "check.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def planes(background, lead, addition, front, shadow=None):
    """Split one registered addition by depth. Keep a receiver-clipped shadow."""
    registered(lead.size, background, addition, front)
    stencil(front, lead.size, require_split=False)
    clear = Image.new("RGBA", lead.size)
    lead, addition = _rgba(lead), _rgba(addition)
    if shadow is None:
        shadow = clear
    else:
        registered(lead.size, shadow)
        shadow = _rgba(shadow)
        # Keep the shadow's strength independent of partial receiver coverage.
        shadow.paste((0, 0, 0, 0), mask=lead.getchannel("A").point(lambda a: 0 if a else 255))
    return {"background": _rgba(background),
            "rear": Image.composite(clear, addition, front), "lead": lead,
            "shadow": shadow, "front": Image.composite(addition, clear, front)}


ADDITION = {"rear", "shadow", "front"}


def render(layers, *, visible=True):
    background, lead = layers["background"], layers["lead"]
    if not visible:
        return Image.alpha_composite(background, lead)
    # Shade the surface colour first, then composite its coverage exactly once.
    shadow = layers["shadow"]
    shaded = Image.composite(shadow.convert("RGB"), lead.convert("RGB"), shadow.getchannel("A"))
    shaded.putalpha(lead.getchannel("A"))
    frame = Image.alpha_composite(background, layers["rear"])
    frame = Image.alpha_composite(frame, shaded)
    return Image.alpha_composite(frame, layers["front"])


def save_scene(folder, layers):
    """Embed the planes as separate SVG images and export the two review states."""
    w, h = layers["background"].size
    hidden = png(render(layers, visible=False))
    if changed(still(BytesIO(hidden)), Image.alpha_composite(layers["background"], layers["lead"])).getbbox():
        raise ValueError("Hiding the addition did not restore the starting frame")
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
           f'width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
           '<style>.addition { display: inline }</style>']

    def image(key, layer):
        group = ' class="addition"' if key in ADDITION else ''
        payload = b64encode(png(layer)).decode("ascii")
        return (f'<image id="{key}"{group} width="{w}" height="{h}" '
                f'xlink:href="data:image/png;base64,{payload}"/>')

    # Apply the lead's alpha to the group so the shadow remains editable in SVG.
    coverage = Image.new("RGBA", (w, h), "white")
    coverage.putalpha(layers["lead"].getchannel("A"))
    svg.extend([
        f'<defs><mask id="receiver" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}">',
        image("coverage", coverage), "</mask></defs>",
        image("background", layers["background"]), image("rear", layers["rear"]),
        '<g mask="url(#receiver)">', image("lead", layers["lead"].convert("RGB")),
        image("shadow", layers["shadow"]), "</g>", image("front", layers["front"]),
    ])
    output = Path(folder)
    output.mkdir(parents=True, exist_ok=False)
    (output / "layers.svg").write_text("\n".join([*svg, "</svg>"]))
    (output / "scene.png").write_bytes(png(render(layers)))
    (output / "without.png").write_bytes(hidden)
