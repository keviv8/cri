---
name: Planning thread vs. Execution thread workflow
description: CRI work runs in two thread types — Planning (Dialogue) produces artifacts AND commits them at close; Execution (Do) makes code/runtime changes
type: feedback
originSessionId: 2dbd0099-184b-4465-8a9f-b23a7e85e34d
---

CRI work is split into two thread types. The user calls them **Dialogue** (Planning) and **Do** (Execution).

**Planning (Dialogue):**
- Produces planning artifacts (folder scaffolds, prompt packs, reasoning, decisions) under `threads/`, `instructions/`, `handoff/`, `output/`, `docs/`
- **Commits those artifacts at close**, in one commit per Dialogue session, named `phase N, plan-NNNN: <short>`. This is required, not optional — it gives the next Do session a clean tree
- MUST NOT edit service code, change `docker-compose.yml`, create or push branches, delete commits, or run destructive shell commands
- Full durable rules: `instructions/dialogue-common.md`

**Execution (Do):**
- Opens with a prompt pack as its brief
- Does the actual code changes, runtime edits, branch creation, commits with `phase N, exec-NNNN: <short>` messages
- Expects a clean working tree from the previous Dialogue's close-out; if not (Dialogue interrupted before close-out), does a defensive prep commit
- Full durable rules: `instructions/execution-common.md`

**Why:** Doctrine §12 ("more reversible, more legible") favors keeping planning and execution in separate containers with different attentional states. The original framing (2026-05-13) had Planning produce files without committing; that pushed friction onto every Do session in the form of a prep-commit ceremony and muddied each exec thread's narrative. After two recurring instances of that friction, the rule was revised on 2026-05-14: Planning commits its own artifacts at close. Commits aren't destructive — they're reversible — so this stays consistent with "Planning is reversible."

**How to apply:** In a Dialogue session, end with a close-out commit. In a Do session, expect a clean tree; prep-commit only as a defensive fallback if a Dialogue was interrupted. Never cross the streams: Dialogue doesn't touch service code or runtime; Do doesn't write planning narrative outside of its own exec thread file.
