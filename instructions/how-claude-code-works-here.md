# How Claude Code works in this repo

CRI uses Claude Code as a thinking and execution partner. Work is split into two kinds of sessions.

## Planning sessions

A Planning session ("Dialogue") produces planning artifacts and **commits them at close**. The full rules are in [dialogue-common.md](dialogue-common.md). It can read freely; it can create files under [`threads/`](../threads/), [`instructions/`](../instructions/), [`output/`](../output/), [`handoff/`](../handoff/), and [`docs/`](../docs/). It **does not**:

- edit V.O.I.D. or any other service code
- change `docker-compose.yml`
- create, delete, or push branches
- delete commits or rewrite history
- run destructive shell commands

The output of a Planning session is:

- a thread file at `threads/phaseN/plan-NNNN-<slug>.md` distilling the conversation
- any durable decisions added or updated under `instructions/phaseN/`
- if the next move is execution, a prompt pack at `instructions/phaseN/prompt-packs/exec-NNNN-<slug>.md`
- **one close-out commit** bundling all of the above, with message `phase N, plan-NNNN: <short>` (see [dialogue-common.md](dialogue-common.md) — *Close-out*)

The close-out commit is what gives Do sessions a clean tree to start from.

## Execution sessions

An Execution session opens with a prompt pack as its starting brief and reads [execution-common.md](execution-common.md) for the rules that apply to every Execution session. The pack itself is a self-contained instruction set that references the doctrine and the relevant decisions, rather than restating them. The session does the actual work — code changes, file deletions, compose edits, commits.

At the end, the Execution session writes:

- a thread file at `threads/phaseN/exec-NNNN-<slug>.md` distilling what happened
- any artifacts under `output/phaseN/`
- an update to [`../handoff/current-state.md`](../handoff/current-state.md) if the snapshot has shifted

## Naming and lexicon

The author calls these two kinds of sessions **Dialogue** (planning) and **Do** (execution). The file-naming conventions in this repo stay `plan-NNNN` and `exec-NNNN` regardless of the chat-session label.

| Kind | Pattern | Author's term |
| --- | --- | --- |
| Planning thread | `threads/phaseN/plan-NNNN-<slug>.md` | Dialogue |
| Execution thread | `threads/phaseN/exec-NNNN-<slug>.md` | Do |
| Prompt pack | `instructions/phaseN/prompt-packs/exec-NNNN-<slug>.md` | — |
| Instruction | `instructions/phaseN/<topic>.md` | — |
| Output artifact | `output/phaseN/<descriptive-name>.<ext>` | — |

`NNNN` is a monotonic four-digit counter within phase. Slugs are short and descriptive.

## Memory

Each Claude Code session in this directory writes long-lived notes to a memory store outside the repo (`~/.claude/projects/-Users-vkolla-PycharmProjects-cri/memory/`). Memory complements the in-repo record but is not authoritative. Anything that matters to future readers — including future Claude sessions — belongs in this repo, not only in memory.

## Why the split

Doctrine §12 asks for the more reversible and more legible path. Planning is reversible; execution is not. Holding them in different containers lets each carry the attentional state it deserves.

The author also runs CRI in daily blocks with intermittent breaks. The split, combined with the breadcrumb at the bottom of every thread file, makes resumption-after-a-break cheap.
