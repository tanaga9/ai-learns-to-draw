"""Editable shadow groups clipped to one receiving surface."""
from math import isfinite

from .checks import color, positive, unit


class Shadows:
    """Draw in receiver coordinates. First use determines group stacking order."""

    kinds = ("form", "cast", "contact", "ao")

    def __init__(self, parent, receiver, name, *, ink):
        self.ink = color(ink)
        self.name = name
        self.inside = parent.clip(receiver, name).as_editor_layer()
        self._layers = {}
        self._falloff = None

    def layer(self, kind):
        """Use the underlying Layer for custom strokes, gradients or transforms."""
        if kind not in self.kinds:
            raise ValueError(f"Unknown shadow kind {kind!r}")
        if kind not in self._layers:
            self._layers[kind] = self.inside.layer(self.name + "-" + kind).as_editor_layer()
        return self._layers[kind]

    def set_strength(self, kind, strength):
        """Change the opacity of a whole group, preserving local variations."""
        opacity = unit(strength)
        self.layer(kind).element.set("opacity", opacity)

    def shape(self, kind, d, *, opacity=1):
        """Draw a designed shadow boundary on the receiver."""
        return self.layer(kind).path(d, fill=self.ink, opacity=opacity)

    def soft(self, kind, x, y, rx, ry, *, angle=0, opacity=1):
        """Add a fading elliptical patch, rotated around its centre in degrees."""
        if not all(map(isfinite, (x, y, angle))):
            raise ValueError("Expected finite position and rotation")
        positive(rx)
        positive(ry)
        unit(opacity)
        layer = self.layer(kind)
        if self._falloff is None:
            self._falloff = layer.document.radial_gradient(
                self.name + "-falloff", [(0, self.ink, 1), (1, self.ink, 0)]
            )
        patch = layer.ellipse(x, y, rx, ry, fill=self._falloff, opacity=opacity)
        if angle:
            patch.set("transform", f"rotate({angle} {x} {y})")
        return patch
