# Blueprint 02: Hybrid RAG & FactGraph Guardrails

Production-grade retrieval and generation architecture combining **Query Rewriting**, **Hybrid Search (Dense + BM25 + RRF)**, **Cross-Encoder Reranking**, deterministic **FactGraph claim verification**, and an offline **Ragas evaluation loop**.

<img src="./hybrid-rag-factgraph-architecture.png" alt="Dynamic Scheduled AI Agent Platform Architecture" width="100%" />

## Pipeline Stages & Engineering Decisions

1. **Query Rewriting (`HyDE` / Multi-Query)**  
   Transforms short or ambiguous user questions into stronger semantic + lexical queries before hitting the index.
2. **Parallel Hybrid Retrieval (Dense + BM25)**  
   - **Dense Vector Search** (`Qdrant` / `pgvector`) captures semantic meaning and paraphrases.  
   - **BM25 Keyword Search** catches exact codes, acronyms, clause numbers, and product IDs that embeddings miss.
3. **Reciprocal Rank Fusion (RRF)**  
   Merges ranked lists from both retrievers without needing fragile score normalization across different scales.
4. **Cross-Encoder Rerank (`Top-K` Filtering)**  
   Re-scores the merged candidates together with the query so the highest-signal chunks land at the top—avoiding *Lost-in-the-Middle* noise and raising **Context Precision**.
5. **LLM Generation (Strict Grounding Prompt)**  
   Generates answers constrained strictly to retrieved chunks with inline source citations.
6. **FactGraph Guardrails (Deterministic Claim Check)**  
   Verifies claims, citations, numbers, and policy constraints before returning output. Unsupported answers route to a **Safe Fallback / Refusal** branch rather than reaching the user.
7. **Offline CI/CD Evaluation Loop ([Ragas Lab](../evals/ragas/README.md))**
   Scores `Faithfulness`, `Context Precision`, and `Context Recall` against golden test sets before prompt, chunking, embedding, or reranker changes ship.

## Deep-Dive Technical Series

- [Understanding the Modern RAG Workflow: How AI Retrieves and Generates Knowledge](https://medium.com/@girisankar005/understanding-the-modern-rag-workflow-how-ai-retrieves-and-generates-knowledge-189757f22786)
- [Chunking Strategies in RAG: How Splitting Text Shapes Retrieval and Embeddings](https://medium.com/@girisankar005/%EF%B8%8F-chunking-strategies-in-rag-how-splitting-text-shapes-retrieval-and-embeddings-630b4c89f609)
- [Embeddings in RAG: Turning Chunks into Mathematical Meaning](https://medium.com/@girisankar005/embeddings-in-rag-turning-chunks-into-mathematical-meaning-161c7202a026)
- [Retrieval in RAG: How Embeddings Find the Right Answer](https://medium.com/@girisankar005/retrieval-in-rag-how-embeddings-find-the-right-answer-196783a9f208)
- [Query Rewriting: Turning a User Question into a Better Search](https://medium.com/@girisankar005/query-rewriting-turning-a-user-question-into-a-better-search-f7f1d179e40c)
- [Why "Faithfulness = 1.0" Can Still Hide a Broken RAG App: A Hands-On Guide to Ragas](https://medium.com/@girisankar005/why-faithfulness-1-0-can-still-hide-a-broken-rag-app-a-hands-on-guide-to-ragas-e5347f5aaa3a)
