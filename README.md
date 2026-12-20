<div align="center">

# Production AI & System Design Blueprints

**End-to-End Architecture Designs, Trade-Off Analyses & Production Reliability Patterns**

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/LangGraph-Agentic_AI-1C3C3C?style=flat" alt="LangGraph" />
  <img src="https://img.shields.io/badge/PostgreSQL-PgBouncer-4169E1?style=flat&logo=postgresql&logoColor=white" alt="PostgreSQL" />
  <img src="https://img.shields.io/badge/Redis-BullMQ-DC382D?style=flat&logo=redis&logoColor=white" alt="Redis" />
  <img src="https://img.shields.io/badge/AWS-ECS%20%7C%20ALB-232F3E?style=flat&logo=amazonaws&logoColor=white" alt="AWS" />
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License: MIT" />
</p>

</div>

---

## About This Repository

A living collection of production-grade **AI & Distributed System Design** blueprints built around real-world constraints—covering multi-tenant isolation, burst smoothing, deterministic guardrails, idempotent delivery, and full-stack observability.

---

## Architecture Index

| # | Blueprint | Core Patterns | Deep Dive |
| :--- | :--- | :--- | :--- |
| **01** | **Dynamic Scheduled AI Agent Platform** | Two-Stage Precompute, `SKIP LOCKED`, Transactional Outbox, LangGraph (`PostgresSaver` + `interrupt`), `delivery_ledger` Idempotency, OTel + Langfuse | [Read Blueprint](./01-scheduled-ai-agent-platform/README.md) |
| **02** | **Hybrid RAG & FactGraph Guardrails** | Query Rewriting, Dense + BM25 + RRF, Cross-Encoder Rerank, Deterministic FactGraph Gates, Ragas Feedback Loop | [Read Blueprint](./02-hybrid-rag-factgraph/README.md) |
| **03** | **RAG Evaluation Diagnostic (Ragas)** | `Faithfulness`, `Context Precision`, `Context Recall`, Hallucination vs. Silent Recall-Miss Triage, CI/CD Thresholds | [View Lab](./evals/ragas/README.md) |

---

## Featured Blueprint: 01 — Dynamic Scheduled AI Agent Platform

Multi-tenant B2B SaaS architecture supporting **50,000 users** and **10,000 daily scheduled agent jobs** with a **60% morning burst (8:00–9:00 AM local time)**.

<img src="./01-scheduled-ai-agent-platform/architecture.png" alt="Dynamic Scheduled AI Agent Platform Architecture" width="100%" />

### Key Engineering Decisions
- **Two-Stage Execution:** Decouples heavy LLM reasoning (`7:45–7:58 AM` precompute) from time-aligned `8:00 AM` delivery.
- **Zero Duplicate Notifications:** Enforced via deterministic `idempotency_key` (`job_run_id + scheduled_minute`) + `delivery_ledger`.
- **Immutable Agent Versioning:** Each scheduled run pins an immutable `agent_version` (`v1/v2/v3`) so mid-run edits never corrupt in-flight executions.
- **Strict Tenant Isolation:** `tenant_id` and RBAC permissions are injected from verified JWT/DB context—never passed by the LLM.

---

## Related Technical Writing

**Agentic Architecture & Evaluation**
- **Medium:** [Building Multi-Tenant MCP Servers for Production LangGraph Agents (Without Breaking Security or Context)](https://medium.com/@girisankar005/building-multi-tenant-mcp-servers-for-production-langgraph-agents-a11d07325034)
- **Medium:** [Why "Faithfulness = 1.0" Can Still Hide a Broken RAG App: A Hands-On Guide to Ragas](https://medium.com/@girisankar005/why-faithfulness-1-0-can-still-hide-a-broken-rag-app-a-hands-on-guide-to-ragas-e5347f5aaa3a)

**RAG Deep-Dive Series (Blueprint 02)**
- **Medium:** [Understanding the Modern RAG Workflow: How AI Retrieves and Generates Knowledge](https://medium.com/@girisankar005/understanding-the-modern-rag-workflow-how-ai-retrieves-and-generates-knowledge-189757f22786)
- **Medium:** [Chunking Strategies in RAG: How Splitting Text Shapes Retrieval and Embeddings](https://medium.com/@girisankar005/%EF%B8%8F-chunking-strategies-in-rag-how-splitting-text-shapes-retrieval-and-embeddings-630b4c89f609)
- **Medium:** [Embeddings in RAG: Turning Chunks into Mathematical Meaning](https://medium.com/@girisankar005/embeddings-in-rag-turning-chunks-into-mathematical-meaning-161c7202a026)
- **Medium:** [Retrieval in RAG: How Embeddings Find the Right Answer](https://medium.com/@girisankar005/retrieval-in-rag-how-embeddings-find-the-right-answer-196783a9f208)
- **Medium:** [Query Rewriting: Turning a User Question into a Better Search](https://medium.com/@girisankar005/query-rewriting-turning-a-user-question-into-a-better-search-f7f1d179e40c)
