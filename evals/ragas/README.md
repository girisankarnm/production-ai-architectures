# Ragas RAG Evaluation & Failure-Mode Diagnostic

Minimal runnable evaluation harness demonstrating how to separate **retrieval failures** from **generation failures** using [Ragas](https://docs.ragas.io/) (`Faithfulness`, `LLMContextPrecisionWithReference`, and `LLMContextRecall`).

> Full walkthrough & setup notes: [Why "Faithfulness = 1.0" Can Still Hide a Broken RAG App](https://medium.com/@girisankar005/why-faithfulness-1-0-can-still-hide-a-broken-rag-app-a-hands-on-guide-to-ragas-e5347f5aaa3a)

## Actual Test Results (4 Synthetic Diagnostic Cases)

| Sample | Scenario | Faithfulness | Context Precision | Context Recall | Layer to Fix |
| --- | --- | :---: | :---: | :---: | --- |
| 1 | Healthy pass (tour cancellation) | 1.00 | 1.00 | 1.00 | Baseline pass |
| 2 | Hallucination (shuttle baggage) | 0.00 | 1.00 | 1.00 | **Generator** (grounding prompt / claim check) |
| 3 | Noisy ranking (EU ETS invoicing) | 1.00 | 0.33 | 1.00 | **Retriever ranking** (reranker / metadata filter) |
| 4 | Missing fact (flight delay > 4h) | 1.00 | 0.00 | 0.00 | **Retriever coverage** (chunking / `top_k`) |

**Key takeaway:** In Sample 4, `Faithfulness` stays `1.00` because the model did not hallucinate outside its context—it simply never received the missing fact. Monitoring faithfulness alone hides silent retrieval misses.

## Run Locally

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Mac / Linux:
# source .venv/bin/activate

pip install --prefer-binary -r requirements.txt
