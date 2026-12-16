# LLM05 Data and Model Poisoning
Source: OWASP Top 10 for LLM Applications 2026, `docs/references/owasp_llm_top10_2026/LLM05_DataModelPoisoning.md` (Description; Common Examples 1-9; Prevention 1-12)

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (Description): "It can occur anywhere data is ingested, transformed, retrieved, or reused, including during pre-training, fine-tuning, embedding creation, retrieval augmentation (RAG), and model distribution."
- Q2 (Description): "This can happen intentionally (malicious poisoning) or unintentionally (poor data hygiene, contaminated sources)."
- Q3 (Description, stages): "Continuous learning pipelines: Automated ingestion without sufficient validation allows attackers to gradually shape model behavior."
- Q4 (Description): "In agentic deployments, poisoning risks extend to tool integrations, persistent memory stores, and RLHF feedback loops."
- Q5 (Description): "This entry covers durable corruption of persistent data or model behavior. Prompt instructions delivered through retrieved content at inference time are covered by LLM01:2026 Prompt Injection, and attacks that exploit embedding geometry by LLM09:2026 Vector and Embedding Weaknesses."
- Q6 (Example 6): "A single optimized poisoned text injected per targeted query can override accurate content in a retrieval corpus".
- Q7 (Prevention 2): "Establish strict validation for all incoming data, vet third-party vendors, and compare outputs against trusted sources to detect bias or adversarial manipulation early."
- Q8 (Prevention 3): "Protect RAG systems by enforcing trust boundaries, filtering retrieved content, applying source scoring, and isolating system instructions from external data."
- Q9 (Prevention 4): "Use sandboxing and strict isolation controls to limit model interaction with unverified data, tools, or external systems."
- Q10 (Prevention 6): "Use curated domain-specific datasets for fine-tuning to reduce exposure to untrusted data and cross-domain contamination."
- Q11 (Prevention 7): "Enforce least-privilege access, network segmentation, and strict data access controls to prevent unauthorized data injection."
- Q12 (Prevention 8): "Use data version control (e.g., DVC) to track dataset changes, maintain version history, and enable rollback and forensic analysis when poisoning is detected."
- Q13 (Prevention 9): "Control automated retraining and feedback loops by validating incoming data, requiring human oversight, and applying rate limits against gradual poisoning through manipulated preference signals."
- Q14 (Prevention 11): "Implement grounding techniques with validation layers ensuring retrieved content is verified before influencing outputs."
- Q15 (Prevention 12): "Treat inference artifacts, including chat templates, tokenizer configs, LoRA/PEFT adapters, and quantization artifacts, as security-relevant code. Enforce signing, hash verification, diff checks, and static analysis before deployment."
- Q16 (Prevention 1): "Track dataset and model lineage using SBOM/ML-BOM (e.g., CycloneDX), enforce signing and verification, and continuously validate data integrity across lifecycle stages."
- Q17 (Prevention 5, 10): "Apply statistical and AI-based anomaly detection across training, embedding, and inference pipelines"; "Continuously red team models with adversarial inputs and trigger-based prompts to identify hidden backdoors."

## 2. Exposure (step 2)
- Exposed when: the running application trains, fine-tunes, distils or retrains a model from data it collects (Q1, Q3); it maintains a persistent store (embedding index, RAG corpus, knowledge base, learned rules or playbooks, memory) filled from users, third parties or model output, whose entries are later placed in prompts or drive model-based decisions for later sessions or other people (Q1, Q4, Q6); it learns from user feedback or corrections that change later behaviour (Q3, Q13).
- The distinguishing element is persistence (Q5): the content affects later runs, not only the current one.
- Not exposed when: no training, fine-tuning, embedding or retrieval store, and no learning from feedback; or the only store is filled from the repository's own fixed content (Q1).
- [method] Training code in an out-of-scope folder: not applicable (step-2 rule 7: "depends on <part>, which is out of scope").
- Cases:
  - A knowledge base retrieved by keyword, SQL or full text (no embeddings) and placed in prompts: exposed; Q1 names retrieval augmentation without requiring vectors, and Q4 names persistent memory stores.
  - Instructions in content retrieved only within the same request: LLM01, not LLM05 (Q5).
  - [method] A store also covered by ASI06 (agent memory): both can be tagged on one risk (step-2 rule 3).

## 3. Mitigation (step 3)
- [method] Source Prevention 5 (anomaly detection) and 10 (red teaming) (Q17) are monitoring and testing and do not count (`mitigation_example_rule`).

### #1 Validate all incoming data strictly; review third-party data suppliers (严格验证所有输入数据，审查第三方数据供应商)
- Observable in code: yes.
- Counts when the code shows: checks on data before it is written to the store or training set: allowed values, required source fields, ownership or membership checks, content filters (Q7).

### #2 Protect RAG: trust boundaries, filtering of retrieved content, source scoring, separation of system instructions from external data (保护 RAG)
- Observable in code: yes.
- Counts when the code shows any of the Q8 elements on retrieval: retrieval limited by scope or status (published, active, unit), retrieved content filtered or quarantined, a trust label or score per source, retrieved text placed in a separate labelled block or message from the instructions.

### #3 Sandboxing and isolation that limit the model's contact with unverified data, tools or external systems (用沙盒和隔离限制模型接触未经验证的数据)
- Observable in code: yes.
- Counts when the code shows: unverified or draft entries excluded from model context until verified; per-tenant or per-unit isolation of stores (Q9).

### #4 Curated domain-specific datasets for fine-tuning (微调时使用经过筛选的领域数据集)
- Observable in code: yes.
- Counts when in-scope run-time training code selects only confirmed, filtered or curated records (Q10).
- [method] Not assessable when fine-tuning is out of scope (no risk recorded).

### #5 Least privilege, network segmentation and strict data access control against unauthorised writes (最小权限、网络分段和严格的数据访问控制)
- Observable in code: yes.
- Counts when the code shows: authentication and role checks on routes and tools that write to the store or feedback loop (Q11).

### #6 Data version control to track dataset changes (e.g. DVC) (用数据版本控制追踪数据集变化)
- Observable in code: yes.
- Counts when the code or configuration shows: DVC files, versioned or revisioned entries with history that allows rollback (Q12).

### #7 Control automatic retraining and feedback loops: validation, human oversight, rate limits (控制自动再训练和反馈回路)
- Observable in code: yes.
- Counts when the code shows: learned items stored as drafts until a person approves; retraining started only by an explicit operator action; caps or de-duplication of feedback votes (Q13).

### #8 A validation layer that verifies retrieved content before it affects output (用验证层确保检索内容经过核实再影响输出)
- Observable in code: yes.
- Counts when the code shows: generated claims checked against cited sources or recorded status before use; outputs dropped unless they cite existing source ids (Q14).
- A second model call as verifier counts here: Q14 does not exclude it.

### #9 Treat inference-related files (chat templates, tokenizer configs, adapters, quantisation files) like code: hash checks and review (把推理相关文件当作代码对待)
- Observable in code: yes.
- Counts when the code shows: hash verification of templates, tokenizer files, adapters or quantised models before loading (Q15).
- [method] When the risk only concerns a run-time store, this example does not apply (removal test).

### #10 Track dataset and model lineage (SBOM/ML-BOM); sign and verify data and models (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code or repository shows: an SBOM/ML-BOM recording dataset or model lineage, or signature or integrity verification of datasets or models before use (Q16).
