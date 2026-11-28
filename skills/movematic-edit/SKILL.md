---
name: movematic-edit
description: Safely inspect and edit existing MoveMatic MVM documents using the local MoM CLI.
---
Read ../../AGENTS.md, ../../PROJECT_MEMORY.md and ../../knowledge/README.md. Inspect the source with python3 mom.py inspect FILE. For unique text edits use python3 mom.py text SOURCE OUTPUT --scene N --layer N --value TEXT (one-based). Keep original unchanged. Run unit tests and compare parsed output; ensure only intended field changed. Ask for native preview when unavailable. Other properties require verified mappings before implementation. Return output location and validation status.
