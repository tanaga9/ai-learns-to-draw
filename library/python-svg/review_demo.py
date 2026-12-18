"""Compare the same two quadratic wings at different pressure peaks."""

from lantern import OUT, demo
from review import compare_crops, difference_bounds, render, render_crop


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    files = [OUT / "early.svg", OUT / "lantern.svg"]
    for path, profile in zip(files, ("early", "late")):
        demo(profile).save(path)
    bounds = (224, 103, 80, 44)
    compare_crops(files, bounds, scale=4).save(OUT / "wings.png")
    render_crop(files[1], (170, 70, 220, 120), scale=2).save(OUT / "sky.png")
    a, b = map(render, files)
    b.save(OUT / "lantern.png")
    print("All changes", difference_bounds(a, b))
    print(
        "Changes outside both birds",
        difference_bounds(a, b, ignore=[(188, 87, 122, 60)]),
    )


if __name__ == "__main__":
    main()
