# Native avatar asset library
Ten reusable characters are source-controlled in ../../cast.py and ../../avatar.py. catalog.json lists stable names, visual identity, expression presets and export commands. This is a reproducible asset library, not a folder of checked-in generated binaries. No reference or generated images are required. Install the pinned official MoveMatic bundle first (see ../../docs/GETTING_STARTED.md).
```sh
mkdir -p .local/output
for name in orbit mika leo nia kai sora momo pip fenn boo; do
  python3 cast.py ".local/output/${name}.mvm" --character "$name" || break
done
python3 cast.py .local/output/avatar_showcase.mvm
```
Use new output filenames. Each rig is a native editable group with deterministic identity, expression and gesture channels. Source data can be reused by importing cast.rig(name, instance) and cast.apply(root, cues, duration). To export a native JSON definition locally, use Python from the repo root:
```sh
python3 -c 'import cast,json; print(json.dumps(cast.rig("mika"),indent=2))' > .local/output/mika.json
```
Keep personal avatar references and user-specific derivatives local unless explicitly authorized for the public repository.
