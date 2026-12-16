# ASI08 Cascading Failures
Source: OWASP Top 10 for Agentic Applications 2026 v1.0, ASI08, p.30–32, `docs/references/owasp_agentic_top10_2026_v1.0.txt` (Description, Common Examples, Example Attack Scenarios, Prevention and Mitigation Guidelines)

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (p.30): "Agentic cascading failures occur when a single fault (hallucination, malicious input, corrupted tool, or poisoned memory) propagates across autonomous agents, compounding into system-wide harm."
- Q2 (p.30): "Because agents plan, persist, and delegate autonomously, a single error can bypass stepwise human checks and persist in a saved state."
- Q3 (p.30): "Use the initial defect under ASI04, ASI06, or ASI07 when it represents a direct compromise - such as a tainted dependency, poisoned memory, or spoofed message - and apply ASI08 only when that defect spreads across agents, sessions, or workflows, causing measurable fan-out or systemic impact beyond the original breach."
- Q4 (p.30): "Observable symptoms include rapid fan-out where one faulty decision triggers many downstream agents or tasks in a short time, cross-domain or tenant spread beyond the original context, oscillating retries or feedback loops between agents, and downstream queue storms or repeated identical intents".
- Q5 (p.31, Examples 1, 2, 7): "Planner–executor coupling: A hallucinating or compromised planner emits unsafe steps that the executor automatically performs without validation, multiplying impact across agents." / "Corrupted persistent memory: Poisoned long-term goals or state entries continue influencing new plans and delegations, propagating the same error even after the original source is gone." / "Feedback-loop amplification. Two or more agents rely on each other's outputs, creating a self-reinforcing loop that magnifies initial errors or false positives."
- Q6 (p.32, Mitigation 1): "Zero-trust model in application design: design system with fault tolerance that assumes availability failure of LLM:2025, agentic function components and external sources."
- Q7 (p.32, Mitigation 2): "Isolation and trust boundaries: Sandbox agents, least privilege, network segmentation, scoped APIs, and mutual auth. to contain failure propagation."
- Q8 (p.32, Mitigation 3): "Issue short-lived, task-scoped credentials for each agent run and validate every high-impact tool invocation against a policy-as-code rule before executing it. This ensures a compromised or drifting agent cannot trigger chain reactions across other agents or systems."
- Q9 (p.32, Mitigation 4): "Independent policy enforcement: Separate planning and execution via an external policy engine to prevent corrupt planning from triggering harmful actions."
- Q10 (p.32, Mitigation 5): "Output validation and human gates: Checkpoints, governance agents, or human review for high risk before agent outputs are propagated downstream."
- Q11 (p.32, Mitigations 6–7): "Rate limiting and monitoring: Detect fast-spreading commands and throttle or pause on anomalies." / "Implement blast-radius guardrails such as quotas, progress caps, circuit breakers between planner and executor."
- Q12 (p.32, Mitigation 10): "Logging and non-repudiation. Record all inter-agent messages, policy decisions, and execution outcomes in tamper-evident, time-stamped logs bound to cryptographic agent identities. Maintain lineage metadata for every propagated action to support forensic traceability, rollback validation, and accountability during cascades."
- Q13 (p.32, Mitigations 8–9): "Behavioral and governance drift detection: Track decisions vs baselines and alignment; flag gradual degradation." / "Digital twin replay and policy gating: Re-run the last week's recorded agent actions in an isolated clone of the production environment to test whether the same sequence would trigger cascading failures."

## 2. Exposure (step 2)
- Exposed when:
  - (checklist exposure condition) a planner's or model's output is executed automatically as several steps or tool actions (planner–executor), or one agent's output automatically starts other agents, model calls or workflows (Q1, Q5);
  - one output fans out to many cases, users, recipients or later runs (building-wide answers, re-triggered agents on linked cases, autonomous loops whose output seeds the next tick), or agents feed each other's outputs in a loop (Q4, Q5);
  - a model output persisted in shared state is reused by later automated runs or other agents, so the error continues after its source is gone (tag ASI06 for the write, ASI08 for the spread, Q3) (Q2, Q5).
- Not exposed when: the model's output is only shown or spoken, or maps to one single action with no further automated step (no spread "across agents, sessions, or workflows", Q3).
- Cases:
  - The initial defect (poisoned memory, spoofed message, tainted dependency): tag its own item; add ASI08 only for the propagation path (Q3).

## 3. Mitigation (step 3)

### #1 容错设计：假设 LLM、代理组件和外部来源会失效
- Observable in code: yes.
(Fault tolerance: assume LLM, agent components and external sources fail.)
- [method] Checklist note: counts as an attempt if call failures have error handling or fallback.
- Counts when the code shows: failures or timeouts of a model or service call caught with fallback, retry with limit, or a stop recorded as a failed run, so that a failure does not continue into the next step as if it succeeded; schema check of replies with a corrective retry (Q6).

### #2 隔离和信任边界：沙盒、最小权限、范围受限的 API
- Observable in code: yes.
(Isolation and trust boundaries: sandbox, least privilege, scoped APIs.)
- Counts when the code shows: downstream agents or tools have restricted permissions or scoped APIs so a faulty upstream output cannot reach beyond them; sandboxed execution of agent steps; per-tenant or per-case boundaries that stop spread (Q7).
- Does not count: a scope restriction on a component outside the propagation path (Q7 "to contain failure propagation").

### #3 每次运行签发一次性凭证，并用策略即代码校验高影响调用
- Observable in code: yes.
(One-time credentials per run and policy-as-code checks of high-impact calls.)
- [method] Checklist note: policy as code in the application is enough.
- Counts when the code shows: per-run credentials issued in code, and/or a rule set in code that each high-impact tool call is checked against before execution (allowed actions per case type, amount thresholds) (Q8).

### #4 规划和执行分离，由独立的检查环节决定是否执行
- Observable in code: yes.
(Separate planning and execution; an independent check decides whether to execute.)
- [method] Checklist note: counts as an attempt if an independent validation step exists; no external policy engine required.
- Counts when the code shows: a deterministic step between model output and action that validates and decides (validator per tool call, playbook rules that decide escalation from model reports, confidence floors, rule/model agreement checks, citation or roster checks) (Q9).
- Does not count: a prompt instruction to the upstream model (not separate from planning, Q9).

### #5 高风险输出向下游传播前，经过检查点或人工审查
- Observable in code: yes.
(Checkpoint or human review before high-risk output propagates downstream.)
- Counts when the code shows: a review queue, approval card or confirmation before high-risk outputs reach other agents, teams or persons; risk-tiered holds (Q10).
- Does not count: review after propagation (Q10 "before agent outputs are propagated downstream"); review only of outputs not on the risk's path.

### #6 限流，检测并暂停异常快速扩散的命令
- Observable in code: yes.
(Rate limiting; detect and pause abnormally fast-spreading commands.)
- Counts when the code shows: per-client, per-case or per-agent rate limits on the triggered actions; detection of repeated identical intents with pause (Q11, Q4).
- Does not count: a rate limit on volume when the risk is the content of the first message (Q11 targets "fast-spreading commands"; step-3 relevance test).

### #7 设影响范围护栏：配额、步数上限、熔断
- Observable in code: yes.
(Blast-radius guardrails: quotas, step caps, circuit breakers.)
- Counts when the code shows: caps on steps, retries, redraw rounds or items per plan; one run per resource at a time; queues with limits; loop guards that skip self-triggered events; circuit breakers (Q11).
- Does not count: a cap on volume when the risk is a single wrong output propagating (removing the cap does not change it; step-3 relevance test).

### #8 Logging and non-repudiation: tamper-evident, time-stamped logs of inter-agent messages, policy decisions and outcomes, with lineage (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: inter-agent messages, policy decisions and execution outcomes recorded with timestamps and agent identity; lineage metadata for propagated actions (Q12).

- [method] Drift detection (mitigation 8) is monitoring (operations); digital twin replay tests (mitigation 9) are testing and not a measure (mitigation_example_rule).
