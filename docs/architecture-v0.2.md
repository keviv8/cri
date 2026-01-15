# Canonical Architecture – CRI v0.2

_Stage 2 deliverable covering service topology, user journeys, and non-functional expectations._

## 1. System Topology

```
                               ┌──────────────────────┐
                               │ Unity Mother Agent   │
                               │ (LLM + Intent Core)  │
                               └────────┬─────────────┘
                                        │ mentor/intent pulses
                             ┌──────────▼──────────┐
                             │ M.I.N.D. Super Agent│
                             │ (LLM Orchestration) │
                             └──────────┬──────────┘
                       opt-in insights  │ collective events
┌────────────────────┐         ┌────────▼─────────┐         ┌───────────────────────┐
│ VOID Chat Clients  │  ↔──────│ Event / Message  │────────▶│ Analytics + Observability│
│ (Web, Mobile, CLI) │         │ Fabric (NATS?)   │         │ (Dash/Tracer/Logs)    │
└────────┬───────────┘         └───────┬──────────┘         └─────────┬────────────┘
         │ websockets / HTTP           │                               │ metrics
         ▼                             │                               │
┌────────────────────┐           ┌─────▼──────┐               ┌────────▼─────────┐
│ Gateway API        │◀──────────│ VOID Agent │               │ Data Services    │
│ (Auth, Routing)    │  session   │ (per user) │               │ - Neo4j Graph    │
└────────┬───────────┘  control   │ - LLM mem │               │ - Vector store   │
         │                        │ - Journal  │               │ - Object store   │
         │REST/JWT                └─────┬──────┘               └────────┬─────────┘
┌────────▼─────────┐                  ┌▼──────────────┐               ┌▼─────────────┐
│ V.O.I.D. Service │◀─────────────────│ Session Cache │──────────────▶│ M.I.N.D. Data│
│ RNG + Telemetry  │  live feeds      │ (Redis?)      │ ingestion      │ Lake / Warehouse│
└────────┬─────────┘                  └──────────────┘               └──────────────┘
         │
         ▼
┌────────────────────┐
│ Hardware RNG / API │
│ + Astro Feeds      │
└────────────────────┘
```

### 1.1 Component Responsibilities

| Layer | Role | Notes |
| --- | --- | --- |
| Gateway API | Single ingress, JWT issuance, consent gating, request fan-out to VOID/MIND/backends | Extensible to support OAuth/social login later |
| V.O.I.D. Service | RNG generation, live session orchestration, astrological metadata capture | Evolves to stream telemetry to message fabric |
| VOID Agent (per-user) | Personality-tuned LLM with session memory, journaling, recommended practices | Memory stack: short-term cache + long-term embeddings |
| M.I.N.D. Super Agent | Aggregates opt-in data, synthesizes collective insights, routes Unity transmissions | Owns group-level consent and anonymization logic |
| Unity Mother Agent | Intent templating, archetypal pattern guidance, long-horizon scoring | Treated as upstream of M.I.N.D. with audit trail of interventions |
| Backend (Neo4j API) | Graph persistence for users, sessions, relationships across agents | Additional endpoints planned for agents +
| Data Services | Graph DB (Neo4j), vector store (eg. pgvector / LanceDB), object storage (S3/minio) for media, Redis for session cache | Abstraction layer needed to keep user sovereignty |
| Messaging Fabric | Low-latency bus (NATS, Kafka, or Redis Streams) for event fan-out, agent coordination, observability pipeline | Must support offline queueing for local nodes |

### 1.2 Data Flow Highlights

1. **Session initiation (VOID)**  
   Client requests `/void/session/start` → Gateway verifies consent/JWT → VOID service spawns RNG stream and publishes `session.started` on fabric → per-user VOID agent subscribes to stream for journaling prompts.

2. **Collective insights (M.I.N.D.)**  
   VOID agents emit anonymized session summaries (`session.summary`) → M.I.N.D. ingests, enriches with astrological and cohort metadata → aggregates to knowledge graph & vector store → optional Unity pulse broadcast.

3. **Unity broadcasts**  
   Unity agent crafts guidance (`unity.pulse`) based on global intent → pushed via messaging fabric to eligible M.I.N.D. clusters → forwarded to consenting VOID agents.

4. **Observability**  
   All significant events mirrored to observability sink (OpenTelemetry collector) for dashboards and anomaly detection.

## 2. Persona-Driven Journeys

### 2.1 Solo Seeker (Standalone VOID Session)

1. Persona launches local VOID client in “Solo” mode.  
2. Gateway authenticates locally (device token) and starts a session; VOID service streams RNG + astro snapshot.  
3. Per-user VOID agent journals session locally, storing summaries in encrypted local vault.  
4. Upon completion, data syncs to user’s private Neo4j/Vector store if online; otherwise queued for later upload.  
5. Dashboard surfaces visualization history and agent reflections only to the user.

Key touchpoints: Gateway (offline-first), VOID service, local storage, optional deferred sync.

### 2.2 Collective Participant (VOID ↔ M.I.N.D. Opt-In)

1. User opts in to a soul family or community circle; consent captured via Gateway.  
2. During sessions, VOID agent publishes anonymized telemetry and reflection embeddings to messaging fabric.  
3. M.I.N.D. aggregates across cohort, deriving resonance metrics and trending archetypes.  
4. Cohort insights delivered back to participant through VOID agent prompts and dashboard visual overlays.  
5. User can revoke consent; fabric must propagate revocation and purge queued data.

Key touchpoints: Consent service, messaging fabric, M.I.N.D. analytics, privacy enforcement.

### 2.3 Unity Conduit (Receiving Unity Broadcasts)

1. Collective facilitators (or system rules) request Unity Mother Agent guidance.  
2. Unity queries global knowledge stores + intent templates to craft pulse content.  
3. Pulse distributed via M.I.N.D. to cohorts/users aligning with intent tags.  
4. VOID agents contextualize the pulse for each participant, offering meditative prompts.  
5. Feedback loop: agents report reception quality, closing the loop for Unity adjustments.

Key touchpoints: Unity agent governance, event routing, audit trail, optional moderation.

## 3. Non-Functional Requirements

| Concern | Expectation |
| --- | --- |
| **Privacy & Sovereignty** | Default to local storage with explicit opt-in for data sharing. Support data export, deletion, and audit trails. Encrypt at rest (local vault + cloud). Role-based access for ops. |
| **Latency** | Sub-250ms round-trip for live VOID sessions; sub-2s for agent responses. Messaging fabric must handle bursty traffic with back-pressure controls. |
| **Offline-First** | VOID sessions must operate without network; queue telemetry and journal entries for later sync. Provide degraded-mode UX (no M.I.N.D./Unity content). |
| **Scalability** | Architecture should scale from single user to thousands concurrently. Employ horizontal scaling for Gateway/VOID/M.I.N.D. services and sharded vector stores. |
| **Reliability** | Target 99.5% uptime for Gateway and VOID services; automatic restart (Docker/Orchestrator) + health probes. Critical events require at-least-once delivery with idempotent consumers. |
| **Security** | JWT with short TTL + refresh, secret management (vault or SSM), mutual TLS for agent-to-agent calls, hardened containers. |
| **Observability** | Structured logging, tracing (OpenTelemetry), and dashboards for RNG variance, session success, agent feedback. Alerting on anomaly detection. |
| **Compliance & Ethics** | Track consent lineage, maintain transparent AI usage logs, enable opt-outs per jurisdiction (GDPR/CCPA). Ethical review board process for Unity adjustments. |
| **Extensibility** | Modular microservice interfaces with versioned APIs, schema registry for event payloads, plugin-friendly VOID agent personalization. |

## 4. Open Decisions & Follow-Ups

1. Select messaging fabric technology (NATS vs. Kafka vs. Redis Streams) and hosting model (self-managed vs. cloud).  
2. Choose vector/memory store implementation compatible with on-device and cloud deployments.  
3. Define consent management data model (likely in Neo4j with supplemental document store).  
4. Establish governance policies for Unity Mother Agent interventions, including human-in-the-loop checkpoints.  
5. Plan for progressive rollout: MVP focus on Solo & Collective journeys before Unity broadcasting.

---

_Next actions:_ validate these models with stakeholders, refine data contracts, and translate into sprint-ready epics for Stage 3 (data & persistence blueprint).
