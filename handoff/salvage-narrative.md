# How CRI came to need salvaging

A short account of how the project arrived at its current shape, so a careful reader can understand both the doctrine and the codebase without being misled by either.

## What was built first

The codebase began as a small microservices platform: a gateway, a V.O.I.D. service, a M.I.N.D. service, a backend with a Neo4j graph database, and a separate dashboard. Each piece was scaffolded with reasonable intent, but most of the system was *anticipatory* — it described where the project might go before the local loop it was meant to serve had become independently meaningful.

In practice this produced six containers wrapping roughly 150 lines of real functionality. M.I.N.D. was empty stubs. The backend stored user and session nodes that nothing else in the system referenced. The gateway protected dummy routes with a hardcoded JWT secret. V.O.I.D. was the only service doing real work, and even there, the persist-and-visualize endpoints were generating throwaway random bits rather than saving the session that had actually run.

## What changed

In May 2026, the author spent several hours in a single contemplative arc with an AI conversation partner acting as a thinking partner — moving through questions about precognition, contemplative practice, and what it might mean to design an inquiry-instrument that does not pretend to contain what exceeds it.

The doctrine document at [../docs/cri_architectural_design_doctrine.md](../docs/cri_architectural_design_doctrine.md) was authored at the end of that arc.

The doctrine reads, in places, as a self-critique of what had already been built. Where the codebase was ecosystem-first, the doctrine insists on local-first. Where the codebase was service-sprawled, the doctrine insists on a small honest core. Where the codebase had begun to reach for astrological metadata and AI-driven meaning layers, the doctrine explicitly defers all of that until the instrument can support it honestly.

## What "salvage" means here

The salvage is the work of bringing the running code into accord with the doctrine the project now holds about itself.

It is not a repudiation of the earlier scaffolding. The earlier code carried real thinking about where CRI might go. It will not be deleted; it will be archived on a branch and may return, in some form, when there is a specific inquiry that warrants it.

What does change is the running system. V.O.I.D. is being pruned to stand on its own. The deferred layers are being moved off the runtime and into a clear "not now" category with measurable revisit conditions. The project's intent becomes: bring the instrument into honesty before bringing it into ambition.

## What this repo is doing about it

- The [doctrine](../docs/cri_architectural_design_doctrine.md) is the canonical spine.
- The codebase is being pruned toward V.O.I.D. standing alone (see [../instructions/phase1/pruning-plan.md](../instructions/phase1/pruning-plan.md)).
- Planning happens in [../threads/](../threads/); durable how-to lives in [../instructions/](../instructions/); concrete artifacts of executed work live in [../output/](../output/); this folder gives anyone landing cold a way in.
- The deferred layers are *deferred*, not deleted, with revisit conditions that are measurable rather than aspirational.

The project's intent is honest, modest, and slow. The instrument is meant to support reflection, not enforce interpretation.
