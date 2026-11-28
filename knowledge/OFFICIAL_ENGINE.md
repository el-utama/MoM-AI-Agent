# Official engine integration
Source: user-supplied official movematic.zip, inspected 2026-11-28. No explicit license file was found in archive; do not redistribute upstream code/assets without permission. Extract locally under .local/movematic/ (gitignored). Keep SKILL.md, reference/movematic.md and scripts/{mvm.py,schema.json,fonts.json} together. Read upstream reference in full before authoring. SHA256 of inspected mvm.py: 45c146959de6c089819bafe962c1861f0b79dedad430c214d09ec5adcc300461.

Use official CLI rather than legacy mom.py for new authoring:
- python3 .local/movematic/scripts/mvm.py new OUT.mvm --width 1080 --height 1920 --fps 60 --duration 5
- python3 .local/movematic/scripts/mvm.py info FILE.mvm
- python3 .local/movematic/scripts/mvm.py read FILE.mvm --scene 0
- python3 .local/movematic/scripts/mvm.py patch SOURCE.mvm ops.json --scene 0 -o NEW.mvm
- python3 .local/movematic/scripts/mvm.py validate NEW.mvm --lint

Official indices are zero-based (legacy CLI one-based). Always use a fresh output path; never use --force or --overwrite. Inspect IDs rather than guessing. Patches can mirror shared layers across scenes; inspect unintended changes. File authoring has no live playhead or selection. Supported image embedding includes PNG/JPEG/SVG; leave existing linked audio/video alone. Text Trim uses bundled font metrics, unknown fonts use fallback estimates. Native app can silently drop malformed records; validation is mandatory. Warnings are not necessarily a nonzero exit code; inspect report.

Evidence: official new and validate --lint succeeded on an empty portrait scene locally. Native rendering not tested. Legacy CLI retained for regression only.
