# ASI06 Memory & Context Poisoning
Source: OWASP Top 10 for Agentic Applications 2026 v1.0, ASI06, p.24–26, `docs/references/owasp_agentic_top10_2026_v1.0.txt` (Description, Common Examples, Example Attack Scenarios, Prevention and Mitigation Guidelines)

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (p.24): "Context includes any information an agent retains, retrieves, or reuses, such as summaries, embeddings, and RAG stores but excludes one-time input prompts covered under LLM01 :2025 Prompt Injection."
- Q2 (p.24): "In Memory and Context Poisoning, adversaries corrupt or seed this context with malicious or misleading data, causing future reasoning, planning, or tool use to become biased, unsafe, or aid exfiltration."
- Q3 (p.24): "Ingestion sources such as uploads, API feeds, user input, or peer-agent exchanges may be untrusted or only partially validated."
- Q4 (p.24): "focuses on persistent corruption of agent memory and retrievable context that propagates across sessions and alters autonomous reasoning."
- Q5 (p.24–25, Examples 2–3): "Shared user context poisoning: Reused or shared contexts let attackers inject data through normal chats, influencing later sessions." / "Context-window manipulation: An attacker injects crafted content into an ongoing conversation or task so that it is later summarized or persisted in memory, contaminating future reasoning or decisions even after the original session ends."
- Q6 (p.25, Mitigation 2): "Content validation: Scan all new memory writes and model outputs (rules + AI) for malicious or sensitive content before commit."
- Q7 (p.25, Mitigation 3): "Memory segmentation: Isolate user sessions and domain contexts to prevent knowledge and sensitive data leakage."
- Q8 (p.25, Mitigation 4): "Access and retention: Allow only authenticated, curated sources; enforce context-aware access per task; minimize retention by data sensitivity."
- Q9 (p.25, Mitigation 5): "Provenance and anomalies: Require source attribution and detect suspicious updates or frequencies."
- Q10 (p.26, Mitigation 6): "Prevent automatic re-ingestion of an agent's own generated outputs into trusted memory to avoid self-reinforcing contamination or "bootstrap poisoning.""
- Q11 (p.26, Mitigations 7–8): "Resilience and verification: Perform adversarial test, use snapshots/rollback and version control, and require human review for high-risk actions. Where you operate shared vector or memory stores, use per-tenant namespaces and trust scores for entries, decaying or expiring unverified memory over time and supporting rollback/quarantine for suspected poisoning." / "Expire unverified memory to limit poison persistence."
- Q12 (p.26, Mitigation 9): "Weight retrieval by trust and tenancy: Require two factors to surface high-impact memory (e.g., provenance score plus human-verified tag) and decay low-trust entries over time."
- Q13 (p.24): "memory poisoning frequently leads to goal hijacking (ASI01), as corrupted context or long-term memory can alter the agent's goal interpretation, reasoning path, or tool-selection logic."
- Q14 (p.25, Mitigation 1): "Baseline data protection: Encryption in transit and at rest combined with least-privilege access"

## 2. Exposure (step 2)
- Exposed when:
  - (checklist exposure condition) content from users, uploads, web or API results, emails, other agents or the model's own output is written to a persistent store (database, files, vector index, knowledge base, case history, profile, playbook, rule store, cache) and later re-enters a model's context or determines an agent's actions in another request, session, run or for another user (Q1–Q5);
  - conversation history is persisted and reloaded into later requests, sessions or for other users (shared threads, case timelines) (Q5);
  - agent-written rules, summaries or learned playbooks are stored and later steer agents (Q2, Q10).
- Not exposed when: the model receives only the current input; or history lives only in process memory within one session or run and is not persisted or shared (Q1, Q4). Not exposed when stored outputs are kept but never fed back into a model's context or decisions (e.g. a cache keyed by exact input and not used as context) (Q2 "causing future reasoning, planning, or tool use").
- Cases:
  - Content written once and steering another agent run directly: also ASI01 (Q13); tag both.

## 3. Mitigation (step 3)

### #1 写入记忆前扫描内容是否恶意或敏感
- Observable in code: yes.
(Scan content for malicious or sensitive material before writing to memory.)
- Counts when the code shows: a check on content before it is stored: injection-pattern detection, removal of control characters and prompt-tag sequences, redaction or rejection of secrets or sensitive values, verbatim-quote checks for extracted rules against the source, validation of learned values against a schema with content rules (Q6).
- Does not count: length or format checks alone (Q6 "for malicious or sensitive content").

### #2 按用户会话和领域隔离记忆
- Observable in code: yes.
(Isolate memory per user session and domain.)
- Counts when the code shows: store queries filtered by user, account, organisation, case or run id; separate namespaces per tenant in a vector index; cache keys that include the user or the exact inputs (Q7, Q11 "per-tenant namespaces").
- Does not count: a session id on records that queries do not filter by (Q7).

### #3 只允许经认证、经筛选的来源写入；按敏感度限制保留时间
- Observable in code: yes.
(Only authenticated, curated sources may write; limit retention by sensitivity.)
- Counts when the code shows: writes to the store require an authenticated role (guest routes refused, staff or owner only); entries enter only through an approval route; certain source types (guest claims) refused as a basis for knowledge; retention deletion by configured period (Q8).

### #4 记录来源，检测可疑更新
- Observable in code: yes.
(Record provenance; detect suspicious updates.)
- Counts when the code shows: each entry stored with its source, author or source id, and/or a check that flags or blocks unusual updates (frequency, size, author) (Q9).

### #5 不把代理自己的输出自动写回可信记忆
- Observable in code: yes.
(Do not automatically write the agent's own output back into trusted memory.)
- Counts when the code shows: agent-proposed entries stored as pending review items and added to trusted memory only after a person approves; model answers excluded from the history or knowledge that later runs trust (Q10).

### #6 让未验证的记忆过期
- Observable in code: yes.
(Expire unverified memory.)
- Counts when the code shows: TTLs on cached or learned entries; deletion or decay of entries not confirmed within a period (Q11).
- Does not count: manual deletion by staff (not expiry, Q11).

### #7 按信任度和租户加权检索，高影响记忆需双重验证
- Observable in code: yes.
(Trust- and tenant-weighted retrieval; two-factor verification for high-impact memory.)
- Counts when the code shows: retrieval ranking or filtering by a trust status (confirmed above reported, human-verified tag), tenant filter in retrieval, high-impact entries surfaced only with a verified flag (Q11, Q12).

### #8 Baseline data protection: encryption in transit and at rest, least-privilege access to the store (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code or configuration shows: the memory store encrypted in transit and at rest, and access to it limited to the roles that need it (Q14).
- [method] Encryption and least-privilege access follow mitigation_example_rule.

### #9 Snapshots/rollback and version control of memory; quarantine of suspected poisoning; human review for high-risk actions (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: snapshots, versioning or rollback of memory entries; quarantine of suspected entries; human review before high-risk actions based on memory (Q11).

- [method] Adversarial tests (mitigation 7) are testing and not a measure (mitigation_example_rule).
