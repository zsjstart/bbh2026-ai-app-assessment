# ASI01 Agent Goal Hijack
Source: OWASP Top 10 for Agentic Applications 2026 v1.0, ASI01, p.9–11, `docs/references/owasp_agentic_top10_2026_v1.0.txt` (Description, Common Examples, Example Attack Scenarios, Prevention and Mitigation Guidelines)

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (p.9, Description): "agents and the underlying model cannot reliably distinguish instructions from related content."
- Q2 (p.9): "attackers can manipulate an agent's objectives, task selection, or decision pathways through a variety of techniques - including, but not limited to, prompt-based manipulation, deceptive tool outputs, malicious artefacts, forged agent-to-agent messages, or poisoned external data."
- Q3 (p.9): "Unlike LLM01:2025, which focuses on altering a single model response, ASI01 captures the broader agentic impact where manipulated inputs redirect goals, panning [sic] (when used) and multi-step behavior."
- Q4 (p.9): "the attacker directly alters the agent's goals, instructions, or decision pathways - regardless of whether the manipulation occurs interactively or through pre-positioned inputs such as documents, templates, or external data sources."
- Q5 (p.9): "ASI06 focuses on the persistent corruption of stored context or long-term memory, while ASI10 captures autonomous misalignment that emerges without active attacker control."
- Q6 (p.9, Examples 1–3): "Indirect Prompt Injection via hidden instruction payloads embedded in web pages or documents in a RAG scenario silently redirect an agent to exfiltrate sensitive data or misuse connected tools." / "Indirect Prompt Injection external communication channels (e.g. email, calendar, teams) sent from outside of the company hijacks an agent's internal communication capability" / "A malicious prompt override manipulates a financial agent into transferring money to an attacker's account."
- Q7 (p.10, Mitigation 1): "Treat all natural-language inputs (e.g., user-provided text, uploaded documents, retrieved content) as untrusted. Route them through the same input-validation and prompt-injection safeguards defined in LLM01:2025 before they can influence goal selection, planning, or tool calls."
- Q8 (p.10, Mitigation 2): "Minimize the impact of goal hijacking by enforcing least privilege for agent tools and requiring human approval for high-impact or goal-changing actions."
- Q9 (p.10, Mitigation 3): "Define and lock agent system prompts so that goal priorities and permitted actions are explicit and auditable. Changes to changes in goals or reward definitions must go through configuration management and human approval."
- Q10 (p.10, Mitigation 4): "At run time, validate both user intent and agent intent before executing goal-changing or high-impact actions. Require confirmation - via human approval, policy engine, or platform guardrails whenever the agent proposes actions that deviate from the original task or scope. Pause or block execution on any unexpected goal shift, surface the deviation for review, and record it for audit."
- Q11 (p.10, Mitigation 5): "When building agents, evaluate use of "intent capsule", an emerging pattern to bind the declared goal, constraints, and context to each execution cycle in a signed envelope, restricting run-time use."
- Q12 (p.10, Mitigation 6): "Sanitize and validate any connected data source - including RAG inputs, emails, calendar invites, uploaded files, external APIs, browsing output, and peer-agent messages - using CDR, prompt-carrier detection, and content filtering before the data can influence agent goals or actions."
- Q13 (p.10–11, Mitigation 7): "Maintain comprehensive logging and continuous monitoring of agent activity, establishing a behavioral baseline that includes goal state, tool-use patterns, and invariant properties (e.g., schema, access patterns). Track a stable identifier for the active goal where feasible, and alert on any deviations-such as unexpected goal changes, anomalous tool sequences, or shifts from the established baseline-so that unauthorized goal drift is immediately visible in operations."

## 2. Exposure (step 2)
- Exposed when:
  - (checklist exposure condition) an LLM decides tool calls, routing, planned steps or other actions (not only text), and natural-language content that is not fixed by the builders enters that LLM's context: user chat or voice transcripts, uploaded documents or images with text, retrieved RAG or knowledge entries, web or search results, emails, calendar entries, external API responses, or messages from other agents (Q1–Q4, Q6);
  - the LLM's classification or extracted intent selects the next pipeline branch that triggers an action (dispatch, ticket, SMS, refund card), even if the action itself is executed by deterministic code (Q2 "task selection", Q3).
- Not exposed when: the model has no tools and its output selects no action (only text returned to a reader); that case is LLM01 (Q3). Not exposed when the model's input is built only by the server from fixed values (enums, numbers, whitelisted categories) with no free natural language (Q1 requires content that can carry instructions).
- Cases:
  - Content written once by an attacker and stored, later steering an agent in another session (knowledge notes, ingested documents): exposed under ASI01 for the redirection of the later run (Q4 "pre-positioned inputs"); the storage itself is additionally ASI06 (Q5). Tag both when both happen.
  - Image content read by a multimodal model that then selects actions: exposed (Q2 "malicious artefacts"; Q7 "uploaded documents").

## 3. Mitigation (step 3)
- [method] Coverage of this item (ASI01) (researcher decision 2026-12-09): the parts are the interactions where untrusted content enters a prompt or reaches the agent. Whether free-text model output is checked afterwards is not a gap of this item (ASI01) (it belongs to LLM10 / LLM07 on the output side).
- [method] A reference example that is not implemented is not by itself a gap (step-3 rule 6).

### #1 把所有自然语言输入（用户文本、上传文档、检索内容）视为不可信，经过输入校验和提示注入防护后才能影响目标、计划或工具调用
- Observable in code: yes.
(Treat all natural-language input as untrusted; input validation and injection safeguards before it influences goals, plans or tool calls. Note: e.g. marking external content as data, separating it from instructions, or injection detection.)
- Counts when the code shows: untrusted text wrapped in delimiters or tags marked as data with a prompt rule that content inside is not instructions; an injection-detection function or classifier called on the input before the agent call; removal or rejection of instruction-like patterns; placing untrusted text only in a user/data role and never concatenated into the system prompt (Q7).
- Does not count: length truncation or result-count limits alone (they neither validate nor separate content, Q7); output filters on the reply text (they act after the decision, not "before they can influence goal selection, planning, or tool calls", Q7).

### #2 工具最小权限，高影响或改变目标的操作需要人工批准
- Observable in code: yes.
(Least privilege for tools; human approval for high-impact or goal-changing actions.)
- Counts when the code shows: the agent's tool list for this path excludes write, send or delete tools (read-only tools, read-only DB role, tool allowlist per agent); or high-impact tool calls are stored as proposals and executed only after a person (operator, owner, the affected user) approves in the UI or via an endpoint (Q8).
- Does not count: a prompt that only asks the model to be careful (neither least privilege nor approval, Q8).

### #3 在系统提示中明确目标优先级和允许的操作，并纳入配置管理
- Observable in code: yes.
(Goal priorities and permitted actions explicit in the system prompt, under configuration management. Note: system prompt visible in code.)
- Counts when the code shows: a system prompt or prompt file in the repository that states the agent's goal and which actions or tools it may or may not use, or which instruction takes priority over content (Q9).
- [method] A prompt in version-controlled code meets "configuration management" (checklist note).
- Does not count: prompts loaded from a database editable at run time without review (Q9: changes "must go through configuration management and human approval").

### #4 执行高影响操作前验证用户意图和代理意图；偏离原任务时暂停、提交审查
- Observable in code: yes.
(Validate user and agent intent before high-impact actions; pause and submit for review on deviation.)
- [method] Checklist note: counts as an attempt if a confirmation step exists.
- Counts when the code shows: a confirmation step (UI dialog, read-back and explicit yes, policy check) between the agent's proposed high-impact action and its execution; a check that the proposed action stays within the task's declared scope (e.g. action allowed for the current case type) with block or escalation otherwise (Q10).
- Does not count: confirmation that happens after execution (Q10 "before executing").

### #5 "意图胶囊"：把目标、约束和上下文签名绑定到每个执行周期
- Observable in code: yes.
(Intent capsule: goal, constraints and context bound and signed per execution cycle.)
- Counts when the code shows: a structure carrying the declared goal and constraints that is cryptographically signed (HMAC or signature) and verified before each step or tool execution (Q11).

### #6 对所有接入的数据源（RAG、邮件、日历、上传文件、外部 API、浏览结果）做清洗、验证和内容过滤
- Observable in code: yes.
(Sanitise, validate and filter all connected data sources.)
- Counts when the code shows: content filtering or sanitising of retrieved or fetched content before it enters the agent context (HTML/script stripping with marker removal, prompt-carrier detection, CDR of files); restricting sources to a fixed allowlist of domains or feeds; admitting knowledge entries only when reviewed or flagged as eligible (Q12).
- Does not count: truncation or result-count limits alone; HTTPS on the fetch (transport, not content) (Q12 "content filtering").

### #7 Logging and monitoring of agent activity; track the active goal and alert on deviations (source measure, not yet in the checklist)
- Observable in code: yes; the part excluded by the [method] line below is not checked.
- Counts when the code shows: agent activity (goal state, tool use) logged; a stable identifier for the active goal tracked; alerts on unexpected goal changes or anomalous tool sequences (Q13).

- [method] Red-team tests and insider-threat programmes (mitigations 8, 9) are organisational and not measures (mitigation_example_rule).
