# Publishing the sketchbook

The [gallery](https://tanaga9.github.io/ai-learns-to-draw/) and the three picks in the [project README](../README.md) are independent.

- **Add a public study.** Add one `Study` entry to the list in [build.py](build.py), in the desired gallery order. Use a unique numbered folder and a title on the first line of its README. Supply a cover, alt text and one or more artwork files with captions. The build copies only the listed artwork and covers plus the shared Canvas brush. Keep all file references relative. Review each new asset before publishing.
- **Change a pick.** Replace one column in the README table, including its title, image and notes link. Keep three picks. Adding a gallery entry does not require changing the table.
- **Preview.** From the repository root run `python3 site/build.py` (Python 3.9+) and open `scratch/pages/index.html`. The build replaces that output directory. Check the gallery, individual studies and any interactive controls.
- **Publish.** [GitHub Actions](../.github/workflows/pages.yml) rebuilds the site on pushes to main. The Pages source is GitHub Actions. Only the generated directory is deployed.
