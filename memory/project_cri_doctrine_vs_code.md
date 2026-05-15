---
name: CRI doctrine vs. current implementation
description: The doctrine doc (added 2026-05-13) is a self-critique of the existing over-architected stack; tension is the key project context
type: project
originSessionId: 2dbd0099-184b-4465-8a9f-b23a7e85e34d
---
On 2026-05-13 the user added `docs/cri_architectural_design_doctrine.md` (v0.1-draft, "living doctrine"). It functions as a governing orientation for CRI but explicitly disagrees with the current code state.

Doctrine says: V.O.I.D. must be independently meaningful before M.I.N.D. is architecturally central (§4.1); small honest core before sprawl (§4.2); instrumentation before mythology (§4.5); service sprawl, graph-first user models, astrology-led UX, and platform-scale architecture before local-loop stability are all "not now" (§11.4).

Current code is the inverse: 6-service docker-compose stack (gateway / void_service / mind_service / backend / Neo4j / dashboard), with NATS messaging, vector stores, per-user AI agents, a M.I.N.D. Super Agent, and astrological metadata named in the roadmap. README also uses sensationalist acronym expansions ("Vibrational Oracle and Insight Device") that §13.2 of the doctrine warns against.

**Why:** The user is steering the project philosophically and the doctrine is the newer, governing voice. The gap is intentional — the doctrine names what the codebase has drifted into.

**How to apply:** When proposing changes, default to local-first / small-honest-core posture. Flag service sprawl, premature metaphysical features, and astrology-led UX as doctrine violations. When suggesting roadmap, prefer pruning toward V.O.I.D. standing on its own over expanding M.I.N.D. or the platform. Treat the §9 "Three Coherences" (self / alignment / prayer) as internal framing only — never propose it as UX copy or feature names.
