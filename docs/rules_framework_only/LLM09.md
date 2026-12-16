# LLM09 Vector and Embedding Weaknesses
Source: OWASP Top 10 for LLM Applications 2026, `docs/references/owasp_llm_top10_2026/LLM09_VectorAndEmbeddingWeaknesses.md` (Description; Common Examples 1-7; Prevention 1-6)

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (Description): "any LLM application that converts text, images, code, or audio into numerical representations and uses similarity search to decide what the model sees."
- Q2 (Description): "the same machinery underlies vector-backed agent memory, semantic caches, and deduplication pipelines."
- Q3 (Description): "This entry covers attacks that depend on the embedding layer to succeed. Indirect prompt injection through retrieved content is covered in LLM01:2026 Prompt Injection".
- Q4 (Description): "Vectorless retrieval systems (BM25-only, LLM-native tree navigation) inherit the non-geometric risks but have no LLM09 attack surface."
- Q5 (Example 1): "similarity search frequently runs across the full index before access control is applied at the application layer."
- Q6 (Example 3): "An attacker who can write to the corpus, via public scraping pipelines, file uploads, partner feeds, or compromised internal sources, can craft content whose embedding lands close to a target query."
- Q7 (Example 2): "vector-database backups, embeddings shipped to third-party services, and embeddings exposed through misconfigured cloud storage should be treated as equivalent to a leak of the underlying documents."
- Q8 (Prevention 1): "Enforce tenant scoping inside the index query, not as a post-retrieval filter, and validate it server-side. A client-supplied scope is a suggestion, not a control. Authenticate embedding and similarity-search endpoints as first-class APIs with per-tenant rate limits. For high-sensitivity workloads, use physically separated indexes per tenant or trust zone. Apply access control at the chunk level".
- Q9 (Prevention 2): "Normalize content before embedding: strip zero-width characters, white-on-white text, and Unicode homoglyphs at extraction. Track provenance for every embedding (source, ingestion time, trust tier, pipeline version) so compromised batches can be invalidated and audited."
- Q10 (Prevention 3): "Mixed-trust content (external web data, internal confidential documents, partner data) must not share an index without hard isolation. Index-level segregation beats classification tags on a shared index because it removes the misconfiguration path."
- Q11 (Prevention 5): "Delete embeddings within a bounded time when the source document is deleted, and verify with reconciliation audits."
- Q12 (Prevention 4): "Do not return raw similarity scores to clients, add noise and diversification at the retrieval-ranking layer, and rate-limit endpoints that could be queried as oracles."
- Q13 (Prevention 2): "Apply human review to externally sourced content destined for sensitive indexes. Vet the embedding model itself."
- Q14 (Prevention 5): "Treat vector-database backups at the same sensitivity tier as source documents. Encrypt embeddings at rest with keys managed separately from the application layer. When rotating the embedding model, re-embed the corpus rather than mixing old and new vectors. ... Treat embedding-API keys as secrets."
- Q15 (Prevention 4, 6): "Flag new vectors that sit unusually close to a wide range of common queries"; "Keep immutable logs of retrieval activity ... Monitor for tenant-filter bypass attempts ... Update incident-response playbooks".

## 2. Exposure (step 2)
- Exposed when: the application embeds content and uses similarity search to select what reaches the model or what is served (RAG retrieval, vector memory, semantic cache, de-duplication) (Q1, Q2); and either someone other than the operator can write content into the index (Q6), or the index holds data of several tenants, persons or trust levels that is searched for a requester (Q5, Q10), or embeddings of personal data leave the application (Q7).
- Not exposed when: no embeddings or similarity search are used; retrieval is keyword, full-text, SQL or LLM-navigated only (Q4); or the only index embeds fixed content shipped in the repository and is searched by one user group (Q5, Q6).
- Cases:
  - Full-text or keyword retrieval across scopes: not LLM09 (Q4).
  - Instructions planted in retrieved content: LLM01 (Q3); tag LLM09 in addition only when an outside writer can place content in a similarity-searched index (Q6), because retrieval of that content depends on the embedding layer (Q3).

## 3. Mitigation (step 3)
- [method] Anomaly detection, retrieval logging, monitoring and incident-response playbooks (Prevention 4 first part, Prevention 6; Q15) are monitoring and organisational processes and do not count (`mitigation_example_rule`).

### #1 Tenant scoping inside the index query, validated server-side; authentication on embedding and retrieval endpoints (在索引查询中按租户限定范围并在服务端校验；嵌入和检索接口需要认证)
- Observable in code: yes.
- Counts when the code shows: the similarity query filtered by tenant, organisation, department, unit or session in the query itself, with the scope derived on the server; authentication required on search or embedding routes (Q8).
- Does not count: a scope chosen by the client or by the model (Q8 "a client-supplied scope is a suggestion"); e.g. a default scope that the model can widen is partial (Q8).
- [method] Scoping does not count when the risk is poisoning inside the requester's own scope (removal test).

### #2 Normalise content before embedding (remove zero-width characters, hidden text); record the source of each embedding (嵌入前规范化内容，记录每个嵌入的来源)
- Observable in code: yes.
- Counts when the code shows: removal of zero-width or hidden characters before chunking or embedding; a stored source field (URL, document id, ingestion time) per embedded item (Q9).

### #3 Separate data by trust level (external web, internal confidential and partner data not in one index) (按信任等级分开存放数据)
- Observable in code: yes.
- Counts when the code shows: separate indexes, collections or tables per trust level or visibility, with retrieval for each audience limited to its own index (Q10).
- A visibility tag on a shared index is weaker than separation per Q10 ("Index-level segregation beats classification tags").

### #4 Storage lifecycle: delete embeddings when the source document is deleted (存储生命周期：源文档删除后删除对应嵌入)
- Observable in code: yes.
- Counts when the code shows: deletion of a document also deletes or re-indexes its embeddings; embeddings stored in the same row as the document (Q11).

### #5 No raw similarity scores to clients; noise and diversification in ranking; rate limits on oracle endpoints (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: retrieval responses to clients without raw similarity scores or distances, noise or diversification at the ranking layer, or rate limits on endpoints that could be queried as oracles (Q12).

### #6 Human review of externally sourced content for sensitive indexes; vet the embedding model (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: externally sourced content held for human review before it enters a sensitive index, or a vetted, pinned embedding model (Q13).

### #7 Re-embed the corpus when rotating the embedding model; treat embedding-API keys and vector backups as sensitive (source measure, not yet in the checklist)
- Observable in code: yes; the part excluded by the [method] line below is not checked.
- Counts when the code shows: a re-embedding of the whole corpus on a model change rather than mixed vectors; embedding-API keys handled as secrets; vector-database backups handled like source documents (Q14).
- [method] Encryption of embeddings at rest (Q14) is not assessed (`mitigation_example_rule`).
