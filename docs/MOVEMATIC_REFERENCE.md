# Official MoveMatic reference

The owner has placed the official skill bundle at `references/movematic/`:

- [Reference manual](../references/movematic/reference/movematic.md)
- [Official skill](../references/movematic/SKILL.md)
- `scripts/mvm.py`, `scripts/fonts.json`, `scripts/schema.json`

The source URL is https://bendansby.com/apps/movematic/movematic-skill.zip. All five files must match the existing SHA-256 pins in director.py; do not change upstream files or pins to force acceptance. The tracked directory takes precedence over a legacy .local/movematic installation. A present but incomplete or modified tracked bundle fails preflight, rather than silently falling back.

```sh
python3 director.py preflight
python3 director.py reference
```

The reference command prints the verified absolute path. GitHub-only agents can read the linked manual directly; they still need executable Python access to generate and validate a project. No separate ZIP download/install is required for current clones. Older checkouts without the tracked directory can still use the pinned legacy ZIP installer. The native MoveMatic application remains necessary for playback/export.

For normal V2 production use [the bounded creative plan contract](CREATIVE_PLAN.md), without loading the entire upstream manual. For advanced direct/raw MVM authoring, legacy editing or format work, read the official reference as required by the applicable skill. Do not invent unsupported fields.

The owner uploaded the official files; redistribution licensing has not been independently verified. Preserve upstream content and attribution.
