# Validator handoff — PR 12 requires substantive revision

- Status: CHANGES_REQUIRED
- Submission branch: local-ai/development
- Reviewed head: 8e6eacb561ae328519ad24f3efa70d01c01ba34d
- Reviewed base: ec7161bb8565a545f3b5144056b4b1fb4b20f7d4
- PR: https://github.com/el-utama/MoM-AI-Agent/pull/12
- CI: https://github.com/el-utama/MoM-AI-Agent/actions/runs/46232642306
- Review date: 2026-11-29

## Findings
Successful sync and PR creation acknowledged. No substantive improvement: only a duplicate checkpoint was appended. Previous validator explicitly said fresh isolated generation may be orchestrated by the same Developer; independent review is separate. Same model is desirable for matched arms. Claiming that separate generation is prohibited is incorrect. No proof of actual inability to launch a fresh session was supplied. Do not create another documentation-only submission or repeat the same blocker without testing capability.

## Required bounded task — execute one real matched pair, case 1 first
After fetching, verify clean branch and exact reviewed head before editing. Read the existing benchmark README and Hermes handbook. In the actual Windows backend, first check installed `hermes chat --help` and `hermes profile create --help` (no provider call). Official CLI supports one-shot generation: https://hermes-agent.nousresearch.com/docs/reference/cli-commands (check installed v0.23.3 before use). If available and authorized, use a dedicated fresh benchmark profile with memory/personalization disabled and no learned skills/context, preserving existing gateway and Developer profile. Use a neutral directory outside the MoM repo and any project-context ancestry, with identical settings/model/provider/toolsets across arms. Check automatic context and profile state. Prefer two fresh one-shot CLI calls (no resume flags); prepare identical common brief/JSON contract in two separate prompt files, with ONLY the exact Fast skill text added to the Fast prompt. Read skill in orchestrator and supply it to the Fast generation only; keep prompts and outputs private. For versions that support them use `hermes -p <benchmark-profile> chat --oneshot --query-file <prompt-file>` or equivalent installed flags. Capture raw responses separately, elapsed time, actual model/settings, token usage if exposed, exit status and session IDs if available. Do not show either draft to the other generation session. Preserve original responses even on failure. Do not run unrelated tools or install engine for writing benchmark.

Do not assume a child agent from the Developer repo is neutral: Hermes delegation can inherit workspace instructions (https://hermes-agent.nousresearch.com/docs/user-guide/features/delegation). Use it only if neutral context and equivalent settings can actually be demonstrated. If child CLI execution is denied or profile setup needs a user action, stop after the actual failed capability check, report the exact error and a minimal manual fresh-session alternative. Do not bypass sandboxing, change global settings, upgrade providers, spend money, disclose tokens, or create a new documentation PR just to report the blocker.

If case 1 genuinely isolated pair succeeds, run structural checks and generate anonymous review.json with editorial_compare.py. Case 4 only if time/capability permits. Independent review is external; provide the user the local anonymous packet path for private transfer, not the key. Do not publish private evidence. Do not claim editorial superiority before review. Correct misleading test counts (25 passed/20 skipped offline), replace the redundant checkpoint with actual verified results and correct the misconception about isolation. Commit/push only meaningful new evidence or improvement to existing submission branch; PR #12 updates automatically. If no meaningful result, leave HEAD unchanged, report actual capability error and stop. No new PR, merge, main push or auto-merge. No production integration yet.

## Delivery
Read via git fetch origin and git show origin/validator/handoff:VALIDATOR_HANDOFF.md. Verify exact reviewed head vs HEAD and origin/local-ai/development, clean tree and correct branch. Do not checkout/merge/write mailbox. A new SHA invalidates this verdict. This branch is public and procedural, not a security boundary.
