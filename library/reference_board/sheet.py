"""Create a local contact sheet with matching crops and their sources."""
from pathlib import Path
import tempfile

from PIL import Image, ImageDraw, ImageOps

from library.project_state.state import StateError
from library.visual_review import _render, _source


def _place(board, image, x, y, width, height):
    thumb = ImageOps.contain(image, (width, height))
    left = x + (width - thumb.width) // 2
    top = y + (height - thumb.height) // 2
    board.paste(thumb, (left, top), thumb)
    return left, top, thumb.width, thumb.height


def contact_sheet(root, project, rows):
    width, height, row_height = 720, 170, 214
    board = Image.new("RGB", (width, 38 + row_height * len(rows)), "#f4f2ed")
    draw = ImageDraw.Draw(board)
    draw.text((16, 12), "Reference crop", fill="#202630")
    draw.text((360, 12), "Source in context", fill="#202630")
    for index, row in enumerate(rows):
        data, suffix, frame, local = _source(root, project, row["source"], row["source_revision"])
        if local and row["sharing"] == "public":
            raise StateError("sharing_changed", row["id"], "Refresh the reference query.")
        if frame[0] * frame[1] > 24_000_000:
            raise ValueError("Source is too large for a contact sheet.")
        try:
            image = _render(data, suffix, frame, 1)
        except Image.DecompressionBombError as exc:
            raise ValueError("Source is too large for a contact sheet.") from exc
        crop = row["crop"]
        box = None
        if crop:
            x, y = crop["x"], crop["y"]
            box = x, y, x + crop["width"], y + crop["height"]
        top = 38 + row_height * index
        draw.text((16, top), row["id"], fill="#202630")
        _place(board, image.crop(box) if box else image, 16, top + 19, 328, height)
        left, y, w, h = _place(board, image, 360, top + 19, 344, height)
        if box:
            draw.rectangle(tuple(round(n) for n in (
                left + box[0] * w / frame[0], y + box[1] * h / frame[1],
                left + box[2] * w / frame[0], y + box[3] * h / frame[1],
            )), outline="#aa3377", width=2)

    scratch = root / "scratch"
    if scratch.is_symlink():
        raise StateError("unsafe_path", "scratch", "Use a real scratch directory inside the project.")
    scratch.mkdir(exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=scratch, prefix="references-", suffix=".png",
                                     delete=False) as stream:
        path = Path(stream.name)
        try:
            board.save(stream, format="PNG")
        except Exception:
            path.unlink(missing_ok=True)
            raise
    return path.relative_to(root).as_posix()
