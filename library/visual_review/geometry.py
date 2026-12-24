"""Query librsvg ink bounds in native render coordinates."""
import ctypes as c
from ctypes.util import find_library
from math import ceil, floor, isfinite
from pathlib import Path
import shutil


class Rectangle(c.Structure):
    _fields_ = [(name, c.c_double) for name in ("x", "y", "width", "height")]


def _library(name, linux_name):
    if path := find_library(name):
        return c.CDLL(path)
    binary = Path(shutil.which("rsvg-convert") or "/usr/bin/rsvg-convert")
    for folder in (binary.parent.parent / "lib", binary.resolve().parent.parent / "lib"):
        path = folder / f"lib{name}.dylib"
        if path.is_file():
            return c.CDLL(str(path))
    return c.CDLL(linux_name)


def ink_box(svg, element, frame):
    rsvg = _library("rsvg-2", "librsvg-2.so.2")
    objects = _library("gobject-2.0", "libgobject-2.0.so.0")
    create = rsvg.rsvg_handle_new_from_data
    create.argtypes = [c.c_char_p, c.c_size_t, c.c_void_p]
    create.restype = c.c_void_p
    query = rsvg.rsvg_handle_get_geometry_for_layer
    query.argtypes = [c.c_void_p, c.c_char_p, c.POINTER(Rectangle),
                      c.POINTER(Rectangle), c.c_void_p, c.c_void_p]
    query.restype = c.c_int
    objects.g_object_unref.argtypes = [c.c_void_p]
    objects.g_object_unref.restype = None
    handle = create(svg, len(svg), None)
    if not handle:
        raise ValueError("Cannot read SVG geometry.")
    try:
        ink = Rectangle()
        viewport = Rectangle(0, 0, *frame)
        if not query(handle, ("#" + element).encode(), c.byref(viewport),
                     c.byref(ink), None, None):
            return None
        values = ink.x, ink.y, ink.x + ink.width, ink.y + ink.height
        if not all(map(isfinite, values)) or ink.width <= 0 or ink.height <= 0:
            return None
        x, y = max(0, floor(values[0]) - 1), max(0, floor(values[1]) - 1)
        right, bottom = min(frame[0], ceil(values[2]) + 1), min(frame[1], ceil(values[3]) + 1)
        return (x, y, right, bottom) if right > x and bottom > y else None
    finally:
        objects.g_object_unref(handle)
