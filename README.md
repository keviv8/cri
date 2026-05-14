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
