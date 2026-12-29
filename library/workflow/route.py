"""Offline advice at 00. This command cannot approve a route or start production."""
import json
import sys
from typing import Literal

from pydantic import Field

from library.project_state.models import Model, Text
from library.project_state.state import StateError, parse


class Brief(Model):
    task: Literal["new", "local-edit", "recompose"]
    refined_anime: bool
    framing: Literal["open", "guided", "fixed"]
    spatial: Literal["resolved", "detail", "scene"]
    required_3d: bool
    independent: bool
    text_trial: Literal["permitted", "undecided", "declined", "unavailable"]
    delivery: Literal["raster", "editable", "vector"]
    required_guides: list[Literal["pose", "contact", "identity", "costume", "other"]]
    fixed: list[Text]
    flexible: list[Text]
    precedents: list[Text] = Field(default_factory=list)


def recommend(brief: Brief):
    """Order constraints before convenience. Earlier results are context only."""
    reasons = []
    if brief.required_3d:
        reasons.append("The brief requires 3D.")
    if brief.spatial != "resolved":
        reasons.append("The 2D view leaves depth, overlap, support or contact unresolved.")
    if reasons:
        route = "layout-3d"
        scope = "connected forms" if brief.spatial == "scene" else "smallest required view"
        next_step = f"01–02 · Plan the {scope}, review the board and obtain render approval."
        fallback = "Reopen the spatial question before drawing if the render cannot answer it."
    elif brief.task == "local-edit":
        route = "redraw"
        reasons.append("The selected work can be corrected locally with the existing layout.")
        next_step = "08 · Confirm the exact source, permitted use, change and protected features."
        fallback = "Return to 01 if composition or support must change."
    else:
        if brief.task == "recompose":
            reasons.append("The existing composition needs rebuilding.")
        if not brief.refined_anime:
            reasons.append("00a belongs to Refined Anime.")
        if brief.framing != "open":
            reasons.append("Keep the required guide or exact camera.")
        if brief.required_guides:
            reasons.append("Retain visual guidance for " + ", ".join(brief.required_guides) + ".")
        if brief.independent:
            reasons.append("Independent construction is required.")
        if brief.text_trial in ("declined", "unavailable"):
            reasons.append("Text-only generation was declined or is unavailable.")
        if reasons:
            route = "layout-2d"
            next_step = "01–02 · Plan the 2D layout, then follow the ordinary rough route."
            fallback = "Use a scoped 3D check if a new spatial question arises."
        else:
            route = "offer-00a"
            reasons.append("The concept allows a fresh text-only interpretation.")
            next_step = "00 · Agree on the backend, sharing, frame and trial budget before 00a."
            fallback = "Offer 08 for a specific repair or 01 for more control."
    if brief.delivery == "vector":
        reasons.append("Rebuild every visible raster region and test without the source.")
    elif brief.delivery == "editable":
        reasons.append("Specify editable marks and test their controls before delivery.")
    if brief.precedents:
        reasons.append("Check which earlier failures could recur in this crop before committing.")
    return dict(route=route, reasons=reasons, next_step=next_step, fallback=fallback,
                constraints=brief.model_dump(), approval=False, external_requests=0)


if __name__ == "__main__":
    try:
        print(json.dumps(recommend(parse(Brief, sys.stdin.buffer.read())), ensure_ascii=False, indent=2))
    except StateError as error:
        sys.exit(str(error))
