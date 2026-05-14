---
pack: exec-NNNN-<slug>
phase: <N>
created: <YYYY-MM-DD>
produces:
  - threads/phaseN/exec-NNNN-<slug>.md
  - <any expected output/ artifacts>
related:
  - <relevant doctrine sections>
  - <relevant instruction files>
  - <planning thread that produced this pack>
---

# Execution: <short title>

## You are

You are a Claude Code session running in the CRI repository as an **Execution** session ("Do"). Read [../../execution-common.md](../../execution-common.md) first — it has the rules that apply to every Execution session in this repo. Then return to this pack.

## Scope of this pack

One paragraph. What is this session supposed to accomplish? Be concrete. Name the files that should change.

## Context to read before acting

A short list of files with relative links that you need to read to do this work well. Don't restate their contents — point at them.

## What to do

Numbered steps. Each step is concrete enough to act on. If a step depends on a decision, link to the decision's instruction file rather than restating it.

## What not to do

Explicit boundaries. Things that would be tempting drift from the scope.

## Definition of done

What has to be true for this pack to be complete? Tests passing, a specific endpoint responding correctly, a specific file existing — measurable.

## What to write at the end

- A thread file at `../../threads/phaseN/exec-NNNN-<slug>.md` (use the thread template)
- Any artifacts under `../../output/phaseN/`
- An update to [../../handoff/current-state.md](../../handoff/current-state.md) if the snapshot has shifted
