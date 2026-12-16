# LLM02 Sensitive Information Disclosure
Source: OWASP Top 10 for LLM Applications 2026, `docs/references/owasp_llm_top10_2026/LLM02_SensitiveInformationDisclosure.md` (Description; Common Examples; Prevention Tier 1-3)

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (Description): "exposes confidential, regulated, privileged, or proprietary data through a channel the data subject, controller, or system owner did not authorize."
- Q2 (Description): "tool-call arguments, reasoning traces, retrieved chunks, multimodal output, logs, telemetry, embeddings, and observable inference properties (timing, token length, log-probabilities, confidence, cache-hit behavior) are all disclosure surfaces. Treat each as an output subject to the same classification and redaction rules."
- Q3 (Description, phase 2): "The model discloses live context (system prompt, RAG chunks, files, tool outputs, memory, or another session's data)".
- Q4 (Description, phase 3): "Fine-tuning, distillation, synthetic-data generation, gradients, SDKs, and observability move sensitive data into derived artifacts."
- Q5 (Description): "Protected information includes PII, PHI, financial data, credentials, API keys, trade secrets, model weights, privileged communications, classified or export-controlled material, and biometric and genomic identifiers."
- Q6 (Example 7): "Observability platforms (Langfuse, LangSmith, Datadog LLM Observability) log full prompts, completions, chunks, and traces by default."
- Q7 (Tier 1 #1): "Govern corpora: provenance, classification, and deduplication across near-duplicates, transliterations, and format variants. Scrub PII at ingest."
- Q8 (Tier 1 #2): "Minimize context: send only task-required fields to external providers. Disable auto-context (`customer_360`, full-record append) unless justified per template."
- Q9 (Tier 1 #3): "Authorize before retrieval: enforce document- and chunk-level authorization inside the index query, not at the application layer after retrieval. Isolate per-tenant indexes for high-sensitivity workloads."
- Q10 (Tier 1 #4): "System-prompt hygiene: never store secrets, credentials, or regulated data in system prompts."
- Q11 (Tier 1 #5): "Sanitize with classifiers, not regex alone: pattern matching plus NER plus trained classifiers, because regex fails on encoded and cross-lingual output."
- Q12 (Tier 1 #6): "Budget queries per user and per session on sensitive endpoints to disrupt enumeration and membership probing."
- Q13 (Tier 1 #7): "Operational hygiene: restrict and scrub logs and traces before APM ingestion, encrypt in transit and at rest, and technically enforce no-train/no-retain rather than policy text alone."
- Q14 (Tier 2 #8, Tier 3 #16): "DP-SGD calibrated to sensitivity and cardinality with overfitting monitored as a memorization proxy"; "Verifiable erasure across raw data, embeddings, checkpoints, and adapters, validated by post-unlearning extraction and membership-inference probes."
- Q15 (Tier 2 #9): "Vector-store protection: encryption, ACLs separate from document ACLs, restricted export APIs, minimum-scope k-NN, and embedding-space probing detection."
- Q16 (Tier 2 #10): "Gate log-probabilities, confidence, and explanations on production endpoints."
- Q17 (Tier 2 #11): "Classify and redact reasoning traces as first-class output. Never log raw traces to unrestricted observability."
- Q18 (Tier 2 #12): "Side-channel defenses: random padding and token batching for streaming, segregation of high-sensitivity tenants on dedicated prefix caches, and partitioned KV caches under co-tenancy."
- Q19 (Tier 2 #13): "Format-preserving encryption for structured identifiers, with strict internal-versus-external routing separation and field allowlists on the external path."
- Q20 (Tier 2 #14): "AI-aware audit logging into SIEM, continuous DLP and AI-SPM, and a documented domain inventory with an enforced join policy so individually-permitted sources cannot combine into prohibited conclusions."
- Q21 (Tier 3 #15): "Confidential computing (Intel TDX, AMD SEV-SNP, AWS Nitro Enclaves) or emerging privacy-preserving inference ... where the threat model justifies the utility and latency cost."
- Q22 (Tier 3 #17): "Disclosure red-teaming as a release gate: extraction, membership inference, embedding inversion, internal-state inversion, side channels, and LoRA extractability, measured quantitatively and aligned to MITRE ATLAS."
- Q23 (Tier 3 #18): "Audit synthetic data against extractors. Resist distillation with probing detection, rate limits, and watermarking. Budget aggregate analytics."
- Q24 (Tier 3 #19): "Exercise a disclosure incident-response playbook: scope by data class and affected subject or session, then assess and meet applicable breach and serious-incident notification obligations across relevant regimes ... Follow with unlearning, retraining, or withdrawal, vector and cache cleanup, vendor notice, and a persistent-memory audit."

## 2. Exposure (step 2)
- Exposed when: personal or confidential data (Q5) is in a model's context and the model's output reaches a person who is not entitled to it (other guests, callers, link holders, the public) (Q1, Q3); such data is sent to an external model, speech or search provider (Q4 "SDKs", Q8); prompts, completions or transcripts are written to logs, caches or trace files (Q2, Q6); model-written tool arguments or search queries carry context data to a third-party service (Q2 "tool-call arguments"); the application fine-tunes or trains on such data at run time (Q4).
- Check each person whose data is exposed and each channel (answer, provider, log, cache, tool argument) (Q2: "Treat each as an output").
- Not exposed when: the context holds only public, fictional or non-personal data and no credentials (Q5); or the data goes only to a local model and output returns only to the person who supplied the data or is entitled to it (Q1, Q8).
- Cases:
  - Sending personal data to an external model provider that the application uses as its processor: exposed (Q8).
  - [method] For the external model provider, the checklist exposure condition applies.
  - [method] Training or fine-tuning code in out-of-scope folders: not applicable, "depends on <part>, which is out of scope" (step-2 rule 7).
  - Secrets in the system prompt: exposed (Q5, Q10).
  - A local detector or redaction model that may miss identifiers: exposed; the missed data reaches the external provider or recipient (Q1).

## 3. Mitigation (step 3)
- [method] Encryption in transit (Q13) is assessed only per `mitigation_example_rule` (HTTPS for external calls); the same rule applies to the encryption parts of #9 and #13 (encryption at rest and extra encryption layers are not assessed).
- [method] Source Tier 3 #15 (confidential computing, Q21: deployment infrastructure), #17 (red-teaming, Q22: testing) and #19 (incident-response playbook, Q24: organisational process) do not count (`mitigation_example_rule`).

### #1 Govern the corpus: record source and classification, remove personal data at ingest (管理语料：标注来源和分类，入库时清除个人信息)
- Observable in code: yes.
- Counts when the code shows: stored documents or chunks carry a source and a classification or visibility field, or personal data is removed before storage in a corpus that is later placed in prompts (Q7).

### #2 Minimise context: send only the fields the task needs to external providers (最小化上下文：只把任务需要的字段发给外部服务商)
- Observable in code: yes.
- Counts when the code shows: explicit field selection or allow-lists when building prompts or tool results, removal or masking of identifiers (names, contacts, codes) before the call, exclusion of fields marked sensitive, stripping of image metadata (Q8).
- Does not count: a prompt instruction telling the model not to repeat data (recorded as other) (Q8: the fields are still sent).

### #3 Authorise before retrieval: document-level permissions in the index query; separate indexes per tenant for highly sensitive data (检索前先授权)
- Observable in code: yes.
- Counts when the code shows: the retrieval or tool query is filtered by the requesting person's tenant, reservation, department or ownership in the query itself (Q9).
- Does not count: filtering after retrieval in the prompt or output (Q9 "not at the application layer after retrieval"); a prompt telling the model to share data only with verified persons (Q9).

### #4 Keep keys, credentials and regulated data out of the system prompt (系统提示中不放密钥、凭证或受监管数据)
- Observable in code: yes.
- Counts when the code shows: keys only in SDK clients or headers; codes or regulated data held outside the prompt (Q10).
- [method] Does not count (removal test): absence of keys when the risk concerns personal data sent to a provider or answer leakage of business records; in that case it is recorded with `"counts": false`.

### #5 Redact or classify-filter the output (对输出做脱敏或分类过滤)
- Observable in code: yes.
- [method] Checklist note: any output redaction counts as an attempt, regex included. (The source asks for classifiers beyond regex, Q11; under the checklist note, regex alone counts.)
- Counts when the code shows: a filter on model output, tool results or logged text that masks or blocks data types (codes, contacts, names) before the output reaches the recipient (Q2, Q11).

### #6 Limit queries per user and session on sensitive endpoints (在敏感接口上按用户和会话限制查询次数)
- Observable in code: yes.
- Counts when the code shows: per-user or per-session counters or rate limits on endpoints that return sensitive model output or retrieval results (Q12).

### #7 Operational hygiene: scrub logs before storage; set no-training and no-retention (运行卫生：日志入库前清洗；设置不训练、不保留)
- Observable in code: yes.
- Counts when the code shows: logging that omits or redacts prompt and transcript content, text logging off by default, provider call options that disable storage or retention (e.g. `store=False`), cache entries with a time limit or deletion (Q13).

### #8 Tier 2/3 measures: differential-privacy training, verifiable deletion (第二、三层措施：差分隐私训练、可验证删除)
- Observable in code: yes.
- [method] Checklist note: only the parts that can be built in application code count.
- Counts when the code shows: DP training configuration in in-scope training code, or deletion code that removes a person's data from stores, embeddings and adapters together (Q14).

### #9 Vector-store protection (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: vector-store encryption, ACLs separate from document ACLs, restricted export APIs, minimum-scope k-NN or embedding-space probing detection (Q15).

### #10 Gate log-probabilities, confidence and explanations on production endpoints (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: production endpoints that do not return, or restrict, log-probabilities, confidence values or explanations (Q16).

### #11 Classify and redact reasoning traces; no raw traces in unrestricted observability (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: reasoning traces redacted or classified before display or logging, and raw traces not sent to unrestricted logging or observability (Q17).

### #12 Side-channel defenses (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: random padding or token batching for streamed output, dedicated prefix caches for high-sensitivity tenants, or partitioned KV caches under co-tenancy (Q18).

### #13 Format-preserving encryption of structured identifiers with field allowlists on the external path (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: structured identifiers encrypted in a format-preserving way, internal and external routing separated, and a field allowlist on the external path (Q19).

### #14 AI-aware audit logging, DLP and an enforced join policy (source measure, not yet in the checklist)
- Observable in code: no — record only (operational (SIEM, DLP)); not checked in step 3.
- Counts when the code shows: audit logging of AI interactions into a SIEM, DLP on AI traffic, or a join policy that prevents individually-permitted sources from being combined (Q20).

### #15 Audit synthetic data; resist distillation; budget aggregate analytics (source measure, not yet in the checklist)
- Observable in code: no — record only (testing and operational); not checked in step 3.
- Counts when the code shows: synthetic data checked against extractors, distillation probing detection, rate limits or watermarking, or budgets on aggregate analytics (Q23).
