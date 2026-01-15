# Architecture Validation Plan – CRI v0.2

Stage-2 follow up to align the canonical architecture with key stakeholders and to converge on technology selections for the messaging fabric and agent memory stores.

## 1. Stakeholder Alignment Map

| Stakeholder Group | Primary Concerns | Artifacts Needed |
| --- | --- | --- |
| Product / Vision (Vivek + experience designers) | Integrity of soul-driven intent, UX for solo vs. collective journeys, Unity governance | Journey maps, consent narratives, Unity intervention policy |
| Engineering (platform, data, ML) | Operability, scaling path, developer ergonomics | Service topology, infra costs, integration playbook |
| Research & Consciousness Science | Data fidelity, experiment repeatability, ethical review cadence | RNG telemetry specs, anonymization strategy, audit trails |
| Legal / Privacy | User sovereignty, cross-border compliance, opt-in workflows | Consent schema, data retention policy, breach playbooks |
| Community Facilitators / Beta Guides | Ease of provisioning communities, insight delivery cadence | Cohort tooling storyboard, Unity pulse process |

### Validation Cadence

1. Share `docs/architecture-v0.2.md` with annotated summary (see §5).  
2. Host a 60-minute review focusing on messaging fabric & memory store implications.  
3. Capture sign-off + outstanding questions in decision log (ADR-001, ADR-002).  
4. Schedule proof-of-concept spikes (see §4) and time-box feedback loops.

## 2. Decision Criteria

### 2.1 Messaging Fabric Evaluation Grid

| Criterion | Weight | NATS JetStream | Apache Kafka | Redis Streams |
| --- | --- | --- | --- | --- |
| Latency / Throughput | 0.25 | **Low latency** (<1ms) with moderate throughput; clustering optional | High throughput, higher latency; requires tuning | Low latency but single-threaded per shard; best for smaller loads |
| Operability (self-host + managed) | 0.20 | Lightweight binary; easy Docker/K8s; Synadia managed option | Heavier ops, zookeeper-less mode still complex | Already running Redis? else new dependency; clustering adds ops |
| Offline / Edge Friendliness | 0.20 | Can run co-located on device or single node; JetStream stores locally | Designed for data center; poor edge story | Redis can run embedded; persistence needs RDB/AOF management |
| Delivery Guarantees | 0.15 | At-least/Exactly-once via JetStream ack; ordered consumer groups | Strong at-least-once; exactly-once with Kafka Streams | At-least-once; manual consumer offsets |
| Ecosystem / SDKs | 0.10 | Mature clients (Go, Python, JS, Rust); good streaming semantics | Huge ecosystem, connectors, schema registry support | Broad language support; fewer streaming patterns |
| Cost / Footprint | 0.10 | Small footprint, low RAM CPU | Larger cluster required; higher infra cost | Lightweight but requires high availability planning |

**Score (0-5)**:  
NATS ≈ 4.3, Kafka ≈ 3.4, Redis Streams ≈ 3.6.

### Recommendation

Adopt **NATS JetStream** as the unified messaging fabric for MVP:
- Meets latency goals for live RNG feedback and agent prompts.
- Deployable both locally (solo sessions) and in cloud clusters; eases offline-first requirement.
- JetStream persistence ensures at-least-once delivery without heavy ops overhead.

Risks & Mitigations:
- Fewer out-of-the-box connectors than Kafka → plan an integration gateway pattern for legacy sinks.
- Need to enforce schema discipline → introduce lightweight contract registry (e.g., AsyncAPI + codegen).

### 2.2 Memory Store (Per-User & Collective) Evaluation

| Criterion | Weight | LanceDB (device) | pgvector (Postgres) | Qdrant |
| --- | --- | --- | --- | --- |
| Offline / Local Capability | 0.25 | **Embedded**, no server, supports arrow data | Requires Postgres instance; heavy for device | Edge builds available but not trivial |
| Cloud Scaling & Multi-tenant | 0.20 | Not ideal for shared cloud | Excellent with managed Postgres services | Strong horizontal scaling, managed Cloud Qdrant |
| Query Features (filters, hybrid search) | 0.15 | Basic cosine/dot product | Vector + SQL filters, hybrid search via SQL | Rich filtering, payload metadata |
| Integration Effort | 0.15 | Python/JS SDKs; straightforward for agents | We already lean on psycopg2; reuse stack | Requires new service + client libs |
| Cost / Ops | 0.15 | Minimal local cost | Managed offerings affordable; reuse DB skills | Additional infra, stateful cluster |
| Data Portability / Sovereignty | 0.10 | Files per user, easy export | Standard SQL exports/backups | Requires API-based export; manageable |

**Score (0-5)**:  
LanceDB ≈ 4.4 (for device use), pgvector ≈ 4.0 (for cloud/shared), Qdrant ≈ 3.6.

### Recommendation

Adopt a **dual-tier memory architecture**:
1. **On-device:** LanceDB (or equivalent Apache Arrow-based store) for VOID agent short + mid-term memory, stored in encrypted vault. Supports offline-first, low-resources, and user sovereignty.
2. **Cloud/cohort:** Postgres + pgvector extension for aggregated embeddings and M.I.N.D. analytics. Aligns with existing Python stack (`psycopg2-binary`) and simplifies transactional consistency with consent records.

Future consideration: Introduce Qdrant or managed vector DB if cohort scale outgrows pgvector performance.

## 3. Stakeholder Questions

1. **Product / Vision**  
   - How should Unity pulses be rate-limited to avoid overwhelm?  
   - What UI affordances signal when data leaves the device?
2. **Engineering**  
   - Are we comfortable introducing NATS as a new dependency? Ownership model?  
   - Do we need multi-region replication in MVP or can we start single-region?
3. **Research / Ethics**  
   - What metadata must accompany RNG streams for experimental validity?  
   - Define anonymization thresholds before data enters pgvector/M.I.N.D.
4. **Legal / Privacy**  
   - Confirm data classification: what is considered PII vs. spiritual telemetry?  
   - Review retention timeline for Unity-generated guidance.
5. **Community Facilitators**  
   - What tooling is needed to interpret collective insights derived from pgvector clusters?  
   - Preferred cadence for Unity broadcast scheduling?

## 4. Validation Activities

| Activity | Owner | Due | Notes |
| --- | --- | --- | --- |
| Messaging Fabric PoC (NATS JetStream with VOID + Gateway) | Platform Eng | +2 weeks | Demo live session events and replay |
| LanceDB Prototype on Device | VOID Agent team | +2 weeks | Encrypt local store, test offline re-sync |
| pgvector Schema Draft | Data Eng | +3 weeks | Model sessions, reflections, consent links |
| Consent & Governance Workshop | Product + Legal | +3 weeks | Align on opt-in UX and Unity guardrails |
| Decision Record Publication (ADR-001 Fabric, ADR-002 Memory) | Architecture | +3.5 weeks | Capture final sign-off |

## 5. Communication Packet

Deliver the following to stakeholders ahead of review:
1. Executive summary (1-pager) derived from this plan and `architecture-v0.2`.  
2. Slides/visual: topology diagram + event flow (reuse ASCII or create Miro).  
3. PoC roadmap (section §4).  
4. FAQ: synthesize §3 questions with provisional answers.

---

_Upon sign-off, proceed to Stage 3 (Data & Persistence Blueprint) with the decisions above treated as constraints._
