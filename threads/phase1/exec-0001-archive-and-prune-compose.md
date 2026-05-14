---
thread: exec-0001-archive-and-prune-compose
phase: 1
date: 2026-05-14
participants: author, Claude (Execution)
related:
  - ../../instructions/phase1/prompt-packs/exec-0001-archive-and-prune-compose.md
  - ../../instructions/phase1/pruning-plan.md
  - ../../docs/cri_architectural_design_doctrine.md
  - ../../handoff/current-state.md
  - plan-0001-pruning-and-scaffold.md
---

# Archive the platform layer; prune compose to V.O.I.D.-only

## Frame

First Do session of phase 1. The pruning plan and scaffolding from `plan-0001` were drafted but not yet committed; the runtime still ran the pre-doctrine six-service stack. This pack brought the runtime into accord with doctrine §4.1, §4.2, and §11.4 by archiving the platform layer on a branch and reducing `docker-compose.yml` to V.O.I.D. only.

## What happened

- **Pre-flight surfaced a scope question.** The planning scaffold from `plan-0001` (doctrine doc, `handoff/`, `instructions/`, `threads/`, `output/`, the `.gitignore` entry for the long-night record) was untracked. The pack itself lived in this untracked tree. Following the pack literally would have committed an exec thread referencing artifacts not in history. Author was consulted; chose to land a separate prep commit on `main` *before* creating the archive branch.
- **Prep commit** (`e83829e`): `scaffold: doctrine, planning folders, gitignore long-night`. Staged `.gitignore`, `docs/cri_architectural_design_doctrine.md`, and the four planning folders. `threads/0000-the-long-night.md` was correctly excluded by gitignore. No service code touched.
- **Archive branch.** `git checkout -b platform-archive` from the prep commit, then back to `main`. Pushed to `origin/platform-archive` (remote `https://github.com/keviv8/cri.git` was configured, so the branch went up).
- **Stack stop.** `docker-compose down` removed six stopped containers (`cri-gateway-1`, `cri-mind-service-1`, `cri-backend-1`, `cri-neo4j`, `cri-void-service-1`, `cri-dashboard-1`) and the `cri_default` network. Note: pre-flight `docker-compose ps` had shown nothing — by default `ps` only lists running containers, so the stopped-but-not-removed state was invisible until `down` was called. Worth knowing for future Do sessions.
- **Compose rewrite.** `docker-compose.yml` reduced to a single `void-service` block with `container_name: cri-void`, the same `./void_service:/app` bind mount as before, `restart: unless-stopped`, and no top-level `volumes:` section.
- **Source removal.** `git rm -r gateway mind_service backend dashboard` removed 15 files across the four services. They remain available on `platform-archive`.
- **Volume removal.** `docker volume rm cri_neo4j_data cri_neo4j_logs` succeeded (both volumes existed).
- **Build and verify.** `docker-compose up --build -d` built `cri-void-service:latest` from cache (only the `COPY . .` layer was new because of the planning-folder additions) and started `cri-void`. `docker-compose ps` showed exactly one container, `Up`. `curl -s http://localhost:8001/` returned `{"message":"V.O.I.D. Service is Running!"}`. Both definition-of-done checks passed.
- **State files.** Updated `handoff/current-state.md` (Last-updated line, *What runs*, *What's planned*, *What's deferred*). Wrote this thread file.

## Decisions

1. Land a prep commit before the archive branch, rather than bundle the scaffold into `exec-0001`'s commit or proceed past it. Reason: keeps the exec-0001 commit narrow (its stated scope is archive + prune), and matches `plan-0001`'s decision that the scaffold belongs in git.
2. Push `platform-archive` to `origin` immediately. Reason: pack mandate when a remote is configured; also makes the archive durable beyond this laptop.
3. Hold `main` push for explicit author confirmation. Reason: execution-common.md §"Branching" — destructive changes get explicit user approval before publishing.

## Open questions

- `void_service/data/binary_chart.png` and `void_service/data/rng_data.csv` are still unstaged at thread-write time. The pack tolerates them; if they're swept in by `git add -u` at the commit step, they'll land alongside the platform deletions. That's effectively fine but worth noting — they're stale visualization artifacts from earlier runs of the discard-and-regenerate `/visualizations` bug.
- `docker-compose ps` in pre-flight gave a false sense of an empty runtime (containers were created but stopped, not removed). Future Do sessions should use `docker-compose ps -a` or `docker ps -a --filter "name=cri"` in pre-flight for the full picture.
- Local `cri-void-service:latest` image cache contains a layer from before the scaffold was added to the build context. Not a problem for runtime, just an observation: build context now includes the planning folders because they sit at the repo root. Compose `context: ./void_service` keeps the image clean — verified, the new image was built from `./void_service` only, not the repo root.

## Breadcrumb

The runtime is V.O.I.D.-only. The platform layer is preserved on `origin/platform-archive`. `main` carries the prune commit but has not been pushed; the author will publish it when ready. The next Do session is **`exec-0002-fix-void-persistence`**: make `stop_session` save the actual session bits (not freshly-generated random bits) and make `/visualizations` plot the actual session. That pack still needs to be drafted in a Dialogue thread before it can run.
