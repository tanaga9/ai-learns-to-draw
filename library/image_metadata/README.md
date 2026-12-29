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
