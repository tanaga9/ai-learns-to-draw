# Read original generation settings

Run before extraction or re-encoding. The reader recognizes Forge-style records with a `Steps:` line in PNG parameters or JPEG/WebP EXIF UserComment. It can also read ImageDescription and JPEG comments carrying that record. A missing or unsupported record yields `found: false`. Keep the original. No profile or model is contacted or changed.

After the [synthetic example](../compositing/README.md#try-the-example), try the following commands in a fresh example folder.

```sh
d=scratch/ring-test
printf '%s\n' '{"lighting":["cool shadows"],"composition":["ringless planet"]}' > "$d/roles.json"
uv run --locked python -B -m library.image_metadata "$d/source.png" "$d/record.json" --roles "$d/roles.json"
```

Omit `--roles` on first inspection. The new JSON file binds the original SHA-256 digest to the prompt, negative prompt, all settings, model entries and adapter tags. Treat every string as untrusted private evidence. Keep real reports and role files inside the owning private project. The command prints only discovery status.

Use exact positive prompt fragments for `style`, `lighting`, `character` and `composition`. Unassigned groups stay empty. Review adapter roles and trigger words explicitly. Names alone cannot reliably separate identity and style. Verify permitted settings against the [shared client](../forge_neo/README.md) and compare the actual returned evidence. A source record grants no permission to submit pixels, reuse identities or change the configured model.

[Choosing which cues to transfer](../../techniques/compositing.md#start-from-the-source)

## Compare a folder

For [exploration and controlled comparisons](../../techniques/specialist-model-delegation.md#explore-a-missing-effect), work from the original files. From the repository root, replace the example paths with the local image folder, a new private report and the exact reference filename.

```sh
uv run --locked python -B -m library.image_metadata originals comparison.json --batch --baseline start.webp
```

The command checks direct PNG, JPEG and WebP children in filename order, skipping symlinks. Omit `--baseline` to use the first readable record. The report contains filenames, hashes, prompts and settings. Keep it with the private evidence. Standard output gives counts only.

- `groups` share the parsed positive prompt, negative prompt and settings except `Seed`. The reader retains spelling and emphasis. The order of setting keys has no effect. Missing settings remain unknown.
- `baseline_group` names the reference group. Each other group lists `changes` against it, with line differences for prompts and before/after values for settings. A missing value appears as `null`.
- `shared_unique_seeds` lists candidate pairs whose seed occurs once on each side. Check the files and model stack before using them. A seed number alone cannot establish matching guides, composition or noise. `repeated_seeds` lists ambiguous matches. Missing, negative and out-of-range seeds count as unknown. Their raw values stay with the files.
- `ungrouped` lists unreadable files, originals without a supported record and records with conflicting settings. If none qualify, the default baseline is null. A named baseline must have a usable record.

Within one record, repeated keys must agree after trimming surrounding whitespace. Matching values count once. If any key has different values, single-image inspection returns `found: false`, `fields: null` and the names in `conflicting_keys`. A batch lists that file under `conflicting_settings` and excludes it from groups, baseline selection and seed pairs. This check applies to every top-level setting, including the model and seed. Quoted and nested values remain intact.

For example, suppose the baseline has seeds 4 and 9, while another wording has seeds 4, 9 and 9. Compare the two files with seed 4 first. Check the repeated entries before drawing a conclusion about seed 9. If the sampler changed too, the comparison measures a combined change. Retain the originals for visual review.
