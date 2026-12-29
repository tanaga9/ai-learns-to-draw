"""Read verified Project State reviews for a local workflow preview."""
import json
import sys

from library.project_state import StateError, load, status

APPROVAL_IDS = {"direction", "layout-approval", "early-txt2img"}


def snapshot(root, ids):
    project = load(root)
    records = []
    other_reviews = []
    production = project.production
    approval_scope = "production"
    if not production:
        approval_scope = "unregistered"
    elif production.exploration_only:
        approval_scope = "exploration"
    for key, item in project.goals.items():
        goal, suffix, instance = key.partition("_")
        if goal not in ids or (suffix and (not instance or goal in APPROVAL_IDS)):
            continue
        info = status(root, key)
        if info["revision"] != project.revision:
            raise StateError("revision_changed", key, "Refresh the preview.")
        reviews = {}
        if info["state"] not in {"blocked", "needs_evidence"}:
            for role, review in info["current_decisions"].items():
                request = review["request"]
                reviews[role] = request["decision"]
                if request["early"]:
                    reviews[role] += " for " + request["early"]["route"] + " (" + request["evidence"][0] + ")"
        # A limited brief can use the same direction ID as a full production brief.
        target = other_reviews if goal in APPROVAL_IDS and approval_scope != "production" else records
        target.append({"goal": goal, "id": key, "scope": item.scope,
                       "state": info["state"], "reviews": reviews,
                       "rejection": bool(info["unresolved_human_rejection"])})
    return {"revision": project.revision, "records": records,
            "approval_scope": approval_scope, "other_reviews": other_reviews}


if __name__ == "__main__":
    try:
        print(json.dumps(snapshot(sys.argv[1], set(json.load(sys.stdin)))))
    except StateError as error:
        sys.exit(str(error))
