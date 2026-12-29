# Local foreground extraction

Start with a single opaque sRGB picture at its stored orientation. The [compositing example](../compositing/README.md#try-the-example) produces a source and a saved coverage mask. Run from the repository root.

```sh
d=scratch/ring-test
uv run --locked python -B -m library.cutout "$d/source.png" "$d/saved" --matte "$d/matte.png" --ground 24 39 69
```

For a new automatic mask on macOS 14 or later, use the installed Swift compiler and Apple Vision. This selects all detected foreground instances together. A missing compiler, unavailable model or empty detection stops the command. A saved matte works without Swift or Vision.

```sh
uv run --locked python -B -m library.cutout "$d/source.png" "$d/automatic" --vision
```

The fresh folder contains the incoming `input-mask.png`, final `alpha.png`, `cutout.png` with straight alpha and `check.png` over light and dark backgrounds. Use the result in the [editable assembly](../compositing/README.md#assemble-a-scene). Revisit the source for metadata.

- Without a ground, apply the supplied single-channel 8-bit coverage and leave RGB untouched.
- For a known flat background, `--ground R G B` estimates foreground colour on translucent edges. Very low alpha amplifies noise, so the inverse is bounded. Opaque samples keep their colour.
- With a ground, `--tolerance N` removes matching four-connected areas touching zero coverage. N is Euclidean distance in 8-bit RGB. Optional `--min-gap N` also removes matching components of at least N pixels, even if enclosed. It can erase similarly coloured details. Try on a copy and inspect thin contours, loops, clothing and gaps.
- A complex background, a gradient or low local contrast may need a separately prepared matte. Keep tuned geometry with the artwork. Do not treat a soft matte as a binary inpaint stencil.

[Technique and limits](../../techniques/compositing.md#start-from-the-source)
