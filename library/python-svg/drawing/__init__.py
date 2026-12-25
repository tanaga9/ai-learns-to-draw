"""Small, editable SVG drawings built with the standard library."""

from base64 import b64encode
from io import BytesIO
from math import isfinite
from xml.etree import ElementTree as ET

from svg_pen import canvas

from .checks import color as hex_color
from .checks import identifier, positive, unit, validate


class Layer:
    """An explicit parent. Keep its handle to add marks later."""

    def __init__(self, document, element):
        self.document = document
        self.element = element

    def layer(
        self, name, *, before=None, translate=(0, 0), rotate=0, scale=1, opacity=1
    ):
        """Place local geometry by scaling, rotating about its origin, then translating."""
        x, y = translate
        sx, sy = scale if isinstance(scale, (tuple, list)) else (scale, scale)
        if not all(map(isfinite, (x, y, rotate, sx, sy))) or not sx or not sy:
            raise ValueError("Expected finite transform and nonzero scales")
        node = ET.Element("g", id=identifier(name), opacity=unit(opacity))
        if (x, y, rotate, sx, sy) != (0, 0, 0, 1, 1):
            node.set(
                "transform", f"translate({x} {y}) rotate({rotate}) scale({sx} {sy})"
            )
        if before is None:
            self.element.append(node)
        else:
            for i, sibling in enumerate(self.element):
                if sibling.tag == "g" and sibling.get("id") == before:
                    self.element.insert(i, node)
                    break
            else:
                raise ValueError(f"No sibling layer {before!r}")
        return Layer(self.document, node)

    def mirror_x(self, name, axis):
        return self.layer(name, translate=(2 * axis, 0), scale=(-1, 1))

    def as_editor_layer(self, *, visible=True):
        """Expose a group (including a clipped one) in Inkscape's layer panel."""
        if self.element.tag != "g":
            raise ValueError("Expected a layer group")
        self.document.element.set("xmlns:inkscape", "http://www.inkscape.org/namespaces/inkscape")
        self.element.set("inkscape:groupmode", "layer")
        self.element.set("inkscape:label", self.element.get("id"))
        self.set_visible(visible)
        return self

    def set_visible(self, visible):
        if visible:
            self.element.attrib.pop("display", None)
        else:
            self.element.set("display", "none")

    def place_raster(self, image):
        """Reuse a raster definition in this layer's coordinates."""
        if image not in self.document.defs or image.tag != "image":
            raise ValueError("Expected a raster from this drawing")
        return ET.SubElement(self.element, "use", {"xlink:href": "#" + image.get("id")})

    def _shape(self, tag, coords, *, fill="none", stroke="none", width=1, opacity=1):
        return ET.SubElement(
            self.element,
            tag,
            fill=fill,
            stroke=stroke,
            opacity=unit(opacity),
            attrib={
                "stroke-width": positive(width),
                **{k: str(v) for k, v in coords.items()},
            },
        )

    def path(self, d, **paint):
        return self._shape("path", {"d": d}, **paint)

    def ellipse(self, x, y, rx, ry, **paint):
        return self._shape(
            "ellipse",
            {"cx": x, "cy": y, "rx": positive(rx), "ry": positive(ry)},
            **paint,
        )

    def circle(self, x, y, r, **paint):
        return self._shape("circle", {"cx": x, "cy": y, "r": positive(r)}, **paint)

    def rect(self, x, y, w, h, **paint):
        return self._shape(
            "rect",
            {"x": x, "y": y, "width": positive(w), "height": positive(h)},
            **paint,
        )

    def clip(self, shape, name):
        """Share the original sibling's geometry with a clipped group."""
        if shape not in self.element or shape.tag not in (
            "path",
            "circle",
            "ellipse",
            "rect",
        ):
            raise ValueError("Clip with a shape in the same layer")
        identifier(name)
        if "id" not in shape.attrib:
            shape.set("id", name + "-boundary")
        clip = ET.SubElement(self.document.defs, "clipPath", id=name + "-clip")
        ET.SubElement(clip, "use", {"xlink:href": "#" + shape.get("id")})
        inside = self.layer(name)
        inside.element.set("clip-path", f"url(#{name}-clip)")
        return inside


class Drawing(Layer):
    def __init__(self, width, height, title=""):
        root = canvas(positive(width), positive(height), title)
        root.attrib.update(
            {
                "xmlns:xlink": "http://www.w3.org/1999/xlink",
                "stroke-linecap": "round",
                "stroke-linejoin": "round",
            }
        )
        super().__init__(self, root)
        self.defs = ET.SubElement(root, "defs")

    def embed_raster(self, name, filename):
        """Embed a registered full-frame still once. Pillow is optional for vector work."""
        from PIL import Image

        identifier(name)
        frame = (float(self.element.get("width")), float(self.element.get("height")))
        with Image.open(filename, formats=("PNG", "JPEG", "WEBP")) as source:
            if getattr(source, "is_animated", False) or source.size != frame:
                raise ValueError("Expected one still matching the drawing frame")
            if source.getexif().get(274, 1) != 1:
                raise ValueError("Normalize image orientation before registration")
            pixels = source.convert("RGBA")
        pixels.info.clear()
        data = BytesIO()
        pixels.save(data, format="PNG")
        href = "data:image/png;base64," + b64encode(data.getvalue()).decode("ascii")
        return ET.SubElement(self.defs, "image", {"id": name, "xlink:href": href,
                                                 "width": str(pixels.width),
                                                 "height": str(pixels.height)})

    def _gradient(self, kind, name, stops, **coords):
        if (
            isinstance(stops, str)
            or len(stops) < 2
            or not all(map(isfinite, coords.values()))
        ):
            raise ValueError("Use finite coordinates and at least two stops")
        node = ET.Element(
            kind, id=identifier(name), attrib={k: str(v) for k, v in coords.items()}
        )
        previous = 0
        for i, stop in enumerate(stops):
            offset, shade, alpha = (
                (i / (len(stops) - 1), stop, 1) if isinstance(stop, str) else stop
            )
            if offset < previous:
                raise ValueError("Gradient offsets must be nondecreasing")
            ET.SubElement(
                node,
                "stop",
                offset=unit(offset),
                attrib={"stop-color": hex_color(shade), "stop-opacity": unit(alpha)},
            )
            previous = offset
        self.defs.append(node)
        return f"url(#{name})"

    def linear_gradient(self, name, stops, *, start=(0, 0), end=(0, 1)):
        x1, y1 = start
        x2, y2 = end
        return self._gradient("linearGradient", name, stops, x1=x1, y1=y1, x2=x2, y2=y2)

    def radial_gradient(self, name, stops, *, center=(0.5, 0.5), radius=0.5):
        cx, cy = center
        positive(radius)
        return self._gradient("radialGradient", name, stops, cx=cx, cy=cy, r=radius)

    def validate(self):
        return validate(self.element)

    def save(self, filename):
        notes = self.validate()
        ET.ElementTree(self.element).write(
            filename, encoding="utf-8", xml_declaration=True
        )
        return notes
