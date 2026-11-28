# 01 — Dynamic Scheduled AI Agent Platform

Architecture blueprint for a multi-tenant B2B SaaS platform where users create custom natural-language scheduled AI agents (e.g., *"Every weekday at 8:00 AM IST, check my new legal filings, summarize risks, and email me a digest"*).

<img src="./architecture.png" alt="Dynamic Scheduled AI Agent Platform Architecture" width="100%" />

---

## 1. Scale, Constraints & Guarantees
- **Users & Load:** 50,000 users, ~10,000 daily scheduled agent runs, ~50 RPS live UI traffic.
- **Burst Profile:** ~60% of scheduled jobs target **8:00–9:00 AM** in each user's local timezone.
- **Non-Negotiables:** Strict multi-tenant isolation, zero duplicate deliveries, and graceful recovery from LLM `429`/provider outages.

---

## 2. Four-Plane Architecture

### 1. Control Plane (FastAPI + AWS L7 ALB + Agent Version Registry)
- A **Setup Agent** clarifies ambiguous user prompts (*scope, time, recipients*), validates **RBAC permissions**, and presents a confirmation card before persisting.
- **Immutable Agent Versioning (`v1, v2, v3`):** Edits create a new version so in-flight scheduled runs never break mid-execution.
- **Timezone-Safe Schedules:** Stored in **PostgreSQL (via PgBouncer)** with `cron_expr`, `iana_tz`, and `next_run_at_utc` (avoiding DST and month-length drift).

### 2. Scheduling & Orchestration Plane (Two-Stage Precompute + Outbox)
- **Preparation Scheduler** (HA, 2 pods polling with `SELECT ... FOR UPDATE SKIP LOCKED`) picks jobs 15 minutes early (`7:45–7:58 AM`) and writes atomically to `job_runs` + `outbox_table`.
- **Outbox Dispatcher** publishes to **Redis / BullMQ** with deterministic dedup keys (`job_id + scheduled_minute`), smoothing the 8:00 AM burst.
- **Delivery Scheduler** triggers time-aligned delivery at 8:00 AM sharp.

### 3. Execution Plane (Autoscaling LangGraph Workers)
- **LangGraph `StateGraph` + `PostgresSaver`:** Supports checkpointing, retries, and `interrupt()` human-approval gates for unapproved external actions.
- **Zero LLM-Trusted Auth:** `tenant_id` and `allowed_tools` are injected from DB/JWT context—never chosen by the model.
- **Guardrails:** Read-only RAG/MCP tools -> `FactGraph` + Pydantic `DraftQcGate` -> saves result into `prepared_outputs` (`READY`).

### 4. Delivery & Observability Plane
- **Isolated Channel Adapters (Email / Slack / WhatsApp):** Check `delivery_ledger` (`idempotency_key`) before sending, protected by a **Circuit Breaker + exponential backoff + jitter**.
- **Telemetry:** **OpenTelemetry** exports queue lag and P95/P99 latency to **Prometheus + Grafana**, and per-span token cost/evals to **Langfuse**.

---

## 3. Edge Cases & Mitigations

| Failure Scenario | Mitigation |
| :--- | :--- |
| **Scheduler or worker crash mid-run** | Transactional Outbox retry + `PostgresSaver` checkpoint resume + `idempotency_key` |
| **8:00 AM LLM `429` rate-limit spike** | 15-min precompute buffer + jitter + worker token-bucket rate limiter |
| **Config edited while job is queued** | Immutable `agent_version` pinned per `job_run` |
| **Duplicate email/Slack delivery** | `delivery_ledger` unique constraint on `(job_run_id, channel)` |
| **External email/Slack API outage** | Circuit Breaker + bounded retries + DLQ + `FAILED` status tracking |
