# threads/

A chronological record of the conversations that produced CRI's decisions. Two kinds of threads live here:

- **`plan-NNNN-<slug>.md`** — a planning thread distilled. Decisions, tradeoffs, open questions. Produced by a Planning Claude Code session. No code changes happen in a planning thread; the artifacts that result are written here and in [../instructions/](../instructions/).
- **`exec-NNNN-<slug>.md`** — an execution thread distilled. What was actually done, what changed, what came up. Produced by an Execution Claude Code session that ran from a prompt pack in [../instructions/](../instructions/).

Threads are organized by phase. See [../handoff/phases.md](../handoff/phases.md) for what each phase covers.

## Conventions

- `NNNN` is a monotonic four-digit counter within the phase
- Slugs are short and descriptive
- Threads are written *at the end* of a session, not during. The thread file is a **distilled record**, not a raw transcript
- A thread should fit in roughly one screen of reading. Anything longer belongs as a separate artifact (e.g., a generated report under [../output/](../output/))
- Every thread ends with a **breadcrumb**: one short paragraph naming the current state and what the next thread should pick up

The breadcrumb matters because cadence is daily blocks with intermittent breaks. Resumption-after-a-break should be cheap.

## Files at the root

- [_template.md](_template.md) — skeleton each new thread starts from
- `0000-the-long-night.md` — the origin record for the doctrine; **gitignored**, present only on the author's machine
