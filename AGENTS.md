# Working in AI Learns to Draw

Write project material in English by default. Follow the user's language in conversation.

## Drawing work

- For variable line weight in SVG, consider [Faux G-Pen](techniques/strand-groups.md#faux-g-pen) before converting a stroke to a filled outline.
- Treat [kasure (dry brush)](techniques/strand-groups.md#kasure-dry-brush) as a drawing technique. Use deliberate gaps to suggest movement or texture. Preserve intentional breaks during cleanup.
- Build the image from explicit drawing operations. A reference can inform observation. Identify any reused geometry, tracing or generated imagery in the study notes so readers can interpret the result.
- For an original composition, design the large shapes first. For a local correction, preserve the rest of the drawing. Inspect the rendered result at the intended size and zoom in on the changed area.
- Keep an editable source and a representative preview together. Use relative paths and keep local account details out of shared files. Preserve existing artwork and references unless the user requests their removal.
- For a new experiment, start with [the study template](templates/study.md). Record observations separately from hypotheses. Link a technique note when the result might transfer to other work.
- Use the [drawing skill](.agents/skills/ai-drawing/SKILL.md) for the drawing workflow. Documentation-only tasks need no rendering unless they affect the displayed work.

## Publication boundaries

Keep three hand-picked studies in the project README. When adding a public study, update the [gallery catalogue](site/build.py) and check the [Pages preview](site/README.md). Change the README selection only when curating the picks.

Keep private studies in `private/`. When preparing public files, inspect the staged paths, text, links and previews for references to private work. Keep identifying details, derived previews and local paths out of public materials unless the user explicitly clears them for publication. Git ignore rules alone cannot prevent a disclosure in another file.

## Organization

Use studies/ for experiments, artworks/ for finished independent pieces, techniques/ for transferable notes and library/ for reusable tools. Create folders when they have content. Keep temporary renders in scratch/ and extra exports in exports/. These last two locations are ignored by Git.

For shared brush changes, render the studies that import the brush and compare them with their saved previews. Preserve intentional differences between historical studies and current tools.
