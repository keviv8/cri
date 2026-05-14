# output/

Artifacts produced during or after Execution sessions. Distinct from [`../threads/`](../threads/) (the distilled planning/execution conversation log) and from [`../instructions/`](../instructions/) (durable how-to).

Examples of what belongs here:

- pre/post diff summaries after a prune or refactor
- screenshots of V.O.I.D. before and after a UI change
- comparison reports across baseline / meditative / control sessions, once those become meaningful
- exported session bundles for review or sharing
- session-data analyses produced for a specific question

Organized by phase. Files should be self-describing — name them so a cold reader can tell what they are without opening them.

Not for:

- raw runtime data — that lives under [`../void_service/data/`](../void_service/data/)
- planning or execution conversation logs — those live under [`../threads/`](../threads/)
- decisions and how-to — those live under [`../instructions/`](../instructions/)
