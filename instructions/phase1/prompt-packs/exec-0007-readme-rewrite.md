---
pack: exec-0007-readme-rewrite
phase: 1
created: 2026-05-14
produces:
  - threads/phase1/exec-0007-readme-rewrite.md
  - rewritten README.md
  - updated handoff/current-state.md
related:
  - ../../../docs/cri_architectural_design_doctrine.md (§3, §11.4, §11.5, §13.2)
  - ../../execution-common.md
  - ../pruning-plan.md
  - ../../../threads/phase1/plan-0007-draft-exec-0007.md
  - ../../../threads/phase1/exec-0006-local-html-ui.md
---

# Execution: rewrite README.md to match the doctrine

## You are

A Claude Code session running in the CRI repository as an **Execution** session ("Do"). **Before doing anything, read [../../execution-common.md](../../execution-common.md).** The rules there apply throughout this pack.

## Scope

The root `README.md` is the most-visited file in the repository. Today it carries pre-doctrine language that the doctrine §13.2 explicitly tells the project to avoid: "Vibrational Oracle and Insight Device" / "Metaconscious Integration and Nexus Device" (authority inflation, sensationalism), and a description of a six-service microservices platform that hasn't existed since `exec-0001`. It also calls the project "Collective Resonance Interface" rather than the doctrine's "Conscious Resonance Initiative."

This pack rewrites it. One file changes substantively (README.md) and one small downstream update (handoff/current-state.md to strike the now-done bullet).

**What the new README must do**:

1. Use **Conscious Resonance Initiative** (matching the doctrine, not the older "Collective Resonance Interface").
2. **Drop all expanded acronyms** — V.O.I.D. and M.I.N.D. appear as names only, never expanded. Doctrine §13.2.
3. **Describe what V.O.I.D. actually does today** (after `exec-0001` through `exec-0006`). Single Docker container, UI at localhost:8001, per-session sidecar folders.
4. **Honor the working inquiry exactly as the doctrine states it** (§3). Hold the question open. Don't promise effects; don't dismiss them either.
5. **Point cold readers at the doctrine and `handoff/`** rather than restate what those documents already say well.
6. **State explicitly what's deferred** (§11.4) and what's "maybe never" (§11.5).
7. **Match the voice the rest of the repo has settled into** — personal in voice, public in care; calm, sober, doctrine-aligned.

**What the new README must not do**:

- Mention NATS, Neo4j, vector stores, AI agents, M.I.N.D. as currently-built features. All deferred per §11.4.
- Include the obsolete six-service health-check script. None of those endpoints exist anymore.
- Make any claim about what the bits will or won't show. The inquiry is *held*, not pre-answered.
- Use sensationalist or authority-inflating language. No "Vibrational Oracle." No "powerful platform." No "advanced consciousness research framework."
- Add a license section. Open release is a phase-4 concern; the README can stay license-silent for now.

**Out of scope**:

- Removing `/session/stream`. That's `exec-0008`.
- Updating any other docs (handoff/, instructions/, threads/) — they already use doctrine-aligned language.
- Adding screenshots or images.
- Translating into other languages.

## Context to read before acting

1. [../../execution-common.md](../../execution-common.md)
2. [../../../docs/cri_architectural_design_doctrine.md](../../../docs/cri_architectural_design_doctrine.md) — at least §3, §11.4, §11.5, §13
3. The current [../../../README.md](../../../README.md) — what you're replacing
4. [../../../handoff/start-here.md](../../../handoff/start-here.md) and [../../../handoff/what-is-cri.md](../../../handoff/what-is-cri.md) — the tone the rewrite should match
5. [../../../handoff/current-state.md](../../../handoff/current-state.md) — you'll update this

## Pre-flight

Per [../../execution-common.md](../../execution-common.md):

- `git status` — should be clean.
- `git log --oneline -5` — top commit should be `exec-0006` (and the plan-0007 close-out from this Dialogue just above it).
- `curl -s http://localhost:8001/healthz` — should return the JSON running-message (not strictly required for this pack since no code changes, but confirms the runtime is healthy in case you want to sanity-check the README's instructions).
- `wc -l README.md` — note the current length (around 100 lines pre-rewrite).

## What to do

### 0. Prep commit (defensive fallback — usually a no-op)

If pre-flight showed clean, skip.

### 1. Replace `README.md`

Replace the entire contents of [../../../README.md](../../../README.md) with:

```markdown
# Conscious Resonance Initiative

CRI is a small local instrument for disciplined inquiry into the relationship between conscious intention, observer state, and probabilistic systems.

The project is built around a working question:

> Can conscious intention, observer state, or meditative coherence be studied in relation to probabilistic systems in a disciplined, repeatable, and meaningful way?

The question is held open. Strong effects, weak effects, ambiguous effects, null effects, effects that are psychologically meaningful but statistically subtle, effects that are statistically interesting but interpretively unresolved — all are allowed.

The full architectural and design doctrine lives at [docs/cri_architectural_design_doctrine.md](docs/cri_architectural_design_doctrine.md). Read that for the *why* of the design.

## What runs today

V.O.I.D., the local node, runs as a single Docker container. From a small UI at [http://localhost:8001/](http://localhost:8001/), a participant can:

- choose a session type — baseline, meditative, or control
- capture an intention before starting
- run a timed session that generates random bits
- capture reflection notes on stopping
- browse past sessions and view a descriptive comparison across types

Each session persists locally as a folder under `void_service/data/sessions/<id>/`, containing `sequence.csv`, `meta.json`, and an optional `notes.md`. Nothing leaves your machine.

## Running it

Prerequisites: Docker and Docker Compose.

From the repository root:

```bash
docker-compose up --build -d
```

Then open [http://localhost:8001/](http://localhost:8001/) in a browser.

Health check:

```bash
curl -s http://localhost:8001/healthz
# {"message":"V.O.I.D. Service is Running!"}
```

## Reading the repo

- [docs/cri_architectural_design_doctrine.md](docs/cri_architectural_design_doctrine.md) — the canonical spine
- [handoff/start-here.md](handoff/start-here.md) — a five-minute orientation for anyone landing cold
- [handoff/what-is-cri.md](handoff/what-is-cri.md), [handoff/current-state.md](handoff/current-state.md), [handoff/phases.md](handoff/phases.md) — what CRI is, what runs today, what's planned, in more detail
- [instructions/](instructions/) — durable how-to and prompt packs for the planning / execution workflow
- [threads/](threads/) — chronological planning and execution log

## What's deferred

Per doctrine §11.4, CRI defers — explicitly and without apology — a collective layer (M.I.N.D.), cross-participant aggregation, cloud sync, AI agents, astrological metadata, NATS messaging, vector stores, and anything beyond the local instrument. Each may return when a concrete inquiry warrants it, not speculatively.

The doctrine's §11.5 ("maybe never") is worth reading too: CRI does not require proving a final Theory of Everything, validating all symbolic systems, or carrying the metaphysical weight of all of consciousness research, in order to count as meaningful.

## Voice

The repo is written for an unfolding audience — first its author, then a small intimate circle, eventually anyone on the open web. Personal in voice, public in care.
```

The triple-backtick `bash` blocks inside the Markdown must be preserved exactly. If your editor escapes them, double-check before saving — `cat README.md` to confirm.

### 2. Verify the rewrite

Run the following checks. **All must pass** before proceeding to commit:

```bash
# Bad-acronym expansions are gone
grep -in "vibrational" README.md           # expected: no matches
grep -in "metaconscious" README.md         # expected: no matches
grep -in "oracle and insight" README.md    # expected: no matches
grep -in "integration and nexus" README.md # expected: no matches

# Pre-doctrine name is gone
grep -in "Collective Resonance Interface" README.md  # expected: no matches

# Doctrine-aligned name is present
grep -n "Conscious Resonance Initiative" README.md   # expected: at least one match (the H1 area)

# Old service references that no longer exist on main are gone
grep -in "neo4j" README.md         # expected: no matches
grep -in "nats" README.md          # expected: no matches
grep -in "gateway" README.md       # expected: no matches
grep -in "mind service" README.md  # expected: no matches
grep -in "dashboard" README.md     # expected: no matches (the standalone dashboard service)

# Endpoints actually exist on the live runtime
curl -s http://localhost:8001/healthz | python3 -m json.tool
# expected: {"message": "V.O.I.D. Service is Running!"}
```

If any check fails, **stop**. Don't commit. Surface the failure.

Spot-check the markdown by `cat README.md` — confirm the headers render in your terminal output as `#`, `##` style. If you have access to a markdown renderer (the user does in their IDE), the author may want to render-check after the commit lands.

### 3. Update `handoff/current-state.md`

Find the bullet in *What's planned — phase 1 (current)* that reads:

> - Rewrite the root [../README.md](../README.md) to match the doctrine's tone (`exec-0007`; current acronym expansions break §13.2)

Strike it (or remove it entirely — either is fine since this is the last `exec-0007` work). Update the *Last updated* line to today's date and reference `exec-0007-readme-rewrite`.

The rest of the file does not need changing — none of the README's content rewrite implies a runtime change, so *What runs* and *What's deferred* stay as they were.

### 4. Write the thread file

`threads/phase1/exec-0007-readme-rewrite.md`, using the template. The breadcrumb names `exec-0008-stream-cleanup` (or whatever the next Dialogue settles on) as the next pack, with one sentence on what it does (retire `/session/stream`).

Record explicitly in *Decisions*:
- That the name is now "Conscious Resonance Initiative" (matching the doctrine), not "Collective Resonance Interface."
- That no acronym expansions appear anywhere in the file.
- The verification grep results (all empty matches as expected).

### 5. Stage and commit

**Stage by name.**

```bash
git add README.md
git add handoff/current-state.md
git add threads/phase1/exec-0007-readme-rewrite.md
git status   # three files staged; nothing else
```

If anything unexpected shows as staged (e.g., a `void_service/data/sessions/*` file), **unstage** with `git restore --staged`.

Then commit:

```bash
git commit -m "$(cat <<'EOF'
phase 1, exec-0007: rewrite README.md to match the doctrine

Per docs/cri_architectural_design_doctrine.md §3, §11.4, §11.5, §13.2
and instructions/phase1/pruning-plan.md.

- Drops "Vibrational Oracle and Insight Device" and "Metaconscious
  Integration and Nexus Device" expansions (§13.2 violations).
- Uses "Conscious Resonance Initiative" (matching the doctrine, not
  "Collective Resonance Interface" from the pre-doctrine README).
- Describes what V.O.I.D. actually does today: single Docker
  container, local UI at localhost:8001, per-session sidecar folders,
  baseline / meditative / control session types, descriptive
  comparison.
- Quotes the working inquiry verbatim from doctrine §3 — the question
  held open; strong, weak, ambiguous, and null effects all allowed.
- Points cold readers at the doctrine, handoff/, and the planning log
  instead of restating what they already cover.
- Removes the obsolete six-service health-check section (gateway,
  M.I.N.D., backend, Neo4j, dashboard — all archived in exec-0001).
- Names what's deferred under §11.4 and §11.5 explicitly.

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
EOF
)"
```

Do **not** push `main` without explicit user confirmation.

## What not to do

- Do not add a license section, screenshots, badges, or any decorative chrome.
- Do not add a "Contributing" section. Phase 4 concern.
- Do not mention any service besides V.O.I.D. as currently-built.
- Do not change `handoff/`, `instructions/`, `threads/`, `output/`, the doctrine, or any code under `void_service/`. Only `README.md` and the one bullet in `handoff/current-state.md`.
- Do not remove `/session/stream` or any code in this pack. That's `exec-0008`.
- Do not modify file metadata, headers in linked docs, or anything outside the explicit scope.
- Do not use `git add -A` or `git add -u`. Stage by name.
- Do not push `main`.

## Definition of done

All of these must be observably true:

- [ ] `README.md` matches the target content in step 1 exactly.
- [ ] All eight grep checks in step 2 return the expected results (six no-match, one match for the new name, zero matches for the old service names).
- [ ] `handoff/current-state.md` no longer has the `exec-0007` README-rewrite bullet, and its *Last updated* line names today's date and `exec-0007-readme-rewrite`.
- [ ] `threads/phase1/exec-0007-readme-rewrite.md` exists with a real breadcrumb naming the next pack (`exec-0008-stream-cleanup` or similar).
- [ ] One commit on `main` with the message from step 5, staging exactly three files. No `void_service/data/*` files committed.
- [ ] `main` not pushed without explicit user confirmation.

## What to write at the end

Per [../../execution-common.md](../../execution-common.md):

1. Thread file: `threads/phase1/exec-0007-readme-rewrite.md`
2. Updated: [../../../handoff/current-state.md](../../../handoff/current-state.md)
3. No `output/phase1/` artifacts expected.
