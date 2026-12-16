# EDPB-R9 Unlawful unlimited storage of personal data
Source: EDPB Support Pool of Experts, AI Privacy Risks & Mitigations – LLMs (2025), §4 risk table row 9 (p.54); §6 mitigation table row 9 (p.72–73); §3 (p.30, 41–42). GDPR Art. 5(1)(e), 25.

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (§4): "Input and/or output data is being stored longer than necessary."
- Q2 (§4, example): "The system could be unnecessarily storing input data that is not directly relevant to the LLM process. In some cases, the output could be stored by the deployer longer than necessary."
- Q3 (§4, example): "Providers can also log user inputs and outputs for debugging or model improvement."
- Q4 (§6): "If data are being stored on your premises, establish retention rules and /or a mechanism for the deletion of data."
- Q5 (§6): "As user, deployer and procurement entity make agreements with the third-party provider about how long the input data and output data should be stored. This can be part of the service contract, product documentation or data processing agreement."
- Q6 (§3, p.41, memory): "Long-term storage of user data increases the risk of unauthorized access or misuse." / "Retention of sensitive data across interactions may violate privacy regulations. CMPs maintain context across multiple interactions, which may result in long-lived sessions where sensitive data accumulates."
- Q7 (§3, p.41): "Limit retention periods and implement automated deletion policies for sensitive data."
- Q8 (§3, p.42, feedback): "Sensitive feedback information may unintentionally persist in logs or datasets." / "Limit log retention periods and ensure compliance with privacy regulations."
- Q9 (GDPR Art. 5(1)(e)): "kept in a form which permits identification of data subjects for no longer than is necessary for the purposes".
- Q10 (§3, p.31): "Minimize data logging, collect only necessary information, and ensure you have a proper legal basis for any processed data."
- Q11 (§3, p.32): "Clearly define retention policies, align them with legal requirements and where possible provide users with options to delete their data."

## 2. Exposure (step 2)
- Exposed when the application itself writes personal data from inputs, outputs, transcripts, conversation records, logs, feedback, caches or agent memory to a store that outlives the request or session (Q1, Q2, Q6, Q8):
  - databases, files, data directories, response caches, append-only event tables (Q1, Q2);
  - external stores written by the application's code (e.g. a cloud analytics or tracing database) — the application decides what is written there (Q2);
  - logs the application writes with personal data (files, stdout, telemetry) (Q3, Q8);
  - agent memory or chat history reused across sessions (Q6);
  - in-process caches that keep personal data across users or sessions for the process lifetime (Q6).
- Not exposed when: personal data is only relayed in memory for the request or session and discarded; stores hold only non-personal content (generated graphics, game state, keys); request logging is disabled and nothing is written (Q1: "stored", Q9: "permits identification").
- Cases:
  - [method] Storage at the LLM provider -> not R9 in this checklist: the source's measure is an agreement with the provider (Q5), a contract, excluded by `mitigation_example_rule`.

## 3. Mitigation (step 3)
### #1 对自己存储的数据制定保留规则或删除机制（如过期自动删除） (retention rule or deletion mechanism for data the project stores, e.g. automatic expiry)
- Observable in code: yes.
- Counts when the code shows any of (Q4 "retention rules and/or a mechanism for the deletion of data", Q7, Q11):
  - time-based expiry: TTL in the schema, startup or periodic sweep deleting records older than N days, expiry on load;
  - deletion when the purpose ends: uploads deleted after processing, data cleared at call or session end, local journal entries removed after server acknowledgement (Q9: "no longer than is necessary for the purposes");
  - a deletion route or function for stored records, used by the user or the operator.
- Does not count: a TTL on a table without personal data (Q9); limiting which rows are read while old rows stay (Q4: deletion of data).

### #2 限制日志保留期限 (limit log retention periods)
- Observable in code: yes.
- Counts when the code shows: log rotation with deletion of old files, ring buffers or in-memory logs of fixed length, logs deleted after a period (Q8).
- Does not count: choice of log level or log fields (Q8 concerns retention periods).

### #3 Agreements with the third-party provider on how long input and output data are stored (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: provider-side retention settings set in the request or client configuration (Q5).
- [method] Contracts and agreements with the provider are excluded by `mitigation_example_rule`.

### #4 Minimise data logging; collect only necessary information (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: logs that leave out or redact personal data from inputs and outputs (Q10).
