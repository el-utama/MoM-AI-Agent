# Official MoveMatic reference — pinned source and lookup

The full upstream reference is distributed in the official MoveMatic skill ZIP, not tracked in this public repository. The pinned upstream file is:

```text
.local/movematic/reference/movematic.md
SHA-256: c3bf0d4673e85b337fde308d9593053e09fd345589db822128e23c45b78e2a82
```

Official bundle: https://bendansby.com/apps/movematic/movematic-skill.zip

In each local checkout, install the user's downloaded official ZIP once:

```sh
python3 director.py install /absolute/path/to/movematic-skill.zip
python3 director.py preflight
python3 director.py reference
```

The last command prints the exact absolute reference path after verifying its pin. It does not download, modify or print the reference. A missing or mismatched file is a real prerequisite failure; do not substitute an invented format, an unpinned bundle or an arbitrary MVM generator. .local is ignored by Git, so remote GitHub-only clients cannot see installed files; they need the local bundle and executable environment for a verified build.

For normal V2 video production, the tracked [creative plan contract](CREATIVE_PLAN.md) is the complete bounded authoring interface. Agents supply script, semantic phrases and art direction; the compiler uses the pinned CLI/schema/font metrics and validates output. They do not author raw MVM operations or need to reread the full upstream reference on each bounded compiler call. For direct/raw MVM authoring, custom effects, legacy editing or upstream format questions, locate and read the official reference in full before acting. The official reference is the format authority. The tracked contract is MoM's own documentation, not a copy of the upstream manual.

Do not commit the full bundle or its contents without redistribution authorization. If an authorized reference copy is provided, verify its digest and record its provenance; keep the executable bundle pinned separately.
