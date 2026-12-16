# ASI02 Tool Misuse and Exploitation
Source: OWASP Top 10 for Agentic Applications 2026 v1.0, ASI02, p.12–14, `docs/references/owasp_agentic_top10_2026_v1.0.txt` (Description, Common Examples, Example Attack Scenarios, Prevention and Mitigation Guidelines)

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (p.12): "Agents can misuse legitimate tools due to prompt injection, misalignment, or unsafe delegation or ambiguous instruction - leading to data exfiltration, tool output manipulation or workflow hijacking."
- Q2 (p.12): "Risks arise from how the agent chooses and applies tools".
- Q3 (p.12): "This entry covers cases where the agent operates within its authorized privileges but applies a legitimate tool in an unsafe or unintended way - for example deleting valuable data, over-invoking costly APIs, or exfiltrating information."
- Q4 (p.12): "If the misuse involves privilege escalation or credential inheritance, it falls under ASI03 (Identity & Privilege Abuse); if the misuse results in arbitrary or injected code execution, it is classified under ASI05 (Unexpected Code Execution)."
- Q5 (p.12, Examples 1–6): "Over-privileged tool access ...: Email summarizer can delete or send mail without confirmation." / "Over-scoped tool access: Salesforce tool can get any record even though only the Opportunity object is required by the agent." / "Unvalidated input forwarding: Agent passes untrusted model output to a shell (e.g., rm -rf /) or misuses a database management tool which to delete a database or specific entries" / "Unsafe browsing or federated calls: Research agent follows malicious links, downloads malware, or executes hidden prompts." / "Loop amplification: Planner repeatedly calls costly APIs, causing DoS or bill spikes." / "External data tool poisoning: Malicious third-party content steers unsafe tool actions."
- Q6 (p.13, Scenario 1): "This belongs under ASI02 because the attacker manipulates the interface of an otherwise legitimate tool at runtime; only cases where the tool itself is malicious or compromised at the source fall under ASI04 (Supply Chain Vulnerabilities)." (The interface: "MCP tool descriptors, schemas, metadata, or routing information".)
- Q7 (p.13, Mitigation 1): "Define per-tool least-privilege profiles (scopes, maximum rate, and egress allowlists) and restrict agentic tool functionality and each tool's permissions and data scope to those profiles – e.g., read-only queries for databases, no send/delete rights for email summarizers, and minimal CRUD operations when exposing APIs. Where possible, express these profiles as IAM or authorization policy stanzas attached to each tool, rather than relying on ad-hoc conventions."
- Q8 (p.14, Mitigation 2): "Require explicit authentication for each tool invocation and human confirmation for high-impact or destructive actions (delete, transfer, publish). Display a pre-execution plan or dry-run diff before final approval".
- Q9 (p.14, Mitigation 3): "Run tool or code execution in isolated sandboxes. Enforce outbound allowlists and deny all non-approved network destinations."
- Q10 (p.14, Mitigation 4): "Treat LLM or planner outputs as untrusted. A pre-execution Policy Enforcement Point (PEP/PDP) validates intent and arguments, enforces schemas and rate limits, issues short-lived credentials, and revokes or audits on drift."
- Q11 (p.14, Mitigation 5): "Apply usage ceilings (cost, rate, or token budgets) with automatic revocation or throttling when exceeded."
- Q12 (p.14, Mitigation 6): "Grant temporary credentials or API tokens that expire immediately after use. Bind keys to specific user sessions to prevent lateral abuse."
- Q13 (p.14, Mitigation 7): "Enforce fully qualified tool names and version pins to avoid tool alias collisions or typo squatted tools; validate the intended semantics of tool calls (e.g., query type or category) rather than relying on syntax alone. Fail closed on ambiguous resolution and prompt for user disambiguation."
- Q14 (p.14, Mitigation 8): "Maintain immutable logs of all tool invocations and parameter changes. Continuously monitor for anomalous execution rates, unusual tool-chaining patterns (e.g., DB read followed by external transfer), and policy violations."

## 2. Exposure (step 2)
- Exposed when:
  - (checklist exposure condition) the model chooses whether, which or with what arguments a tool is called, and at least one such tool writes, deletes, sends messages or calls, pays or commits money, changes physical devices (locks, robots), browses or fetches the web, runs queries, or calls a paid or metered API (Q2, Q3, Q5);
  - model-written tool arguments can carry context data to an external service (search query, outbound message) (Q1, Q3);
  - the model or planner decides how often a paid or rate-limited tool is called in one request or run (Q5 example 5).
- Not exposed when: the model has no tools and its output selects no tool or action; writes, sends and paid calls are fixed application steps not chosen by the model (Q2).
- Cases:
  - Misuse needing credentials or permissions beyond the agent's own (other users' data via the agent's shared key): tag ASI03 as well (Q4); misuse that executes generated code: ASI05 (Q4).
  - Run-time manipulation of tool descriptions from an MCP server: ASI02; a malicious server at source: ASI04 (Q6).
  - Wrong arguments from model error or misheard speech, without an attacker: exposed (Q1 "misalignment ... ambiguous instruction").

## 3. Mitigation (step 3)

### #1 每个工具最小权限和最小数据范围，例如数据库只读、摘要工具不能发送或删除邮件
- Observable in code: yes.
(Least privilege and least data scope per tool.)
- Counts when the code shows: the tool set given to this agent excludes write/send/delete tools it does not need; read-only DB connection or query restriction; target objects (reservation, case, file directory) bound by code from the session rather than taken from model arguments; file tools confined to one directory; data excluded from the model context so it cannot be placed into tool arguments; per-tool egress or recipient allowlists (Q7).
- Does not count: a prompt instruction telling the model to use only certain numbers or tools (Q7 asks for profiles enforced on the tool "rather than relying on ad-hoc conventions").

### #2 破坏性或高影响操作（删除、转账、发布）需要人确认，最好先展示执行计划或预览
- Observable in code: yes.
(Human confirmation for destructive or high-impact actions, ideally with a plan or preview.)
- Counts when the code shows: the high-impact tool call is held as a proposal until a person approves it in a UI or endpoint; a confirmation dialog or explicit yes before execution (Q8).
- Does not count: cancel or undo during or after execution (acts after the action; Q8 "pre-execution ... before final approval"); a per-request opt-in toggle for a tool class (not confirmation of a specific action, Q8).

### #3 在隔离沙盒中执行工具或代码，限制出站网络
- Observable in code: yes.
(Sandboxed tool execution, restricted outbound network. Note: e.g. container configuration, network allowlist.)
- Counts when the code or configuration shows: tool or code execution in a container or sandbox library with network disabled or an outbound allowlist; an allowlist of domains a fetch or browse tool may call (Q9).
- Does not count: a Dockerfile that only packages the whole application (not isolation of tool execution); HTTPS use (not an outbound allowlist) (Q9).

### #4 把 LLM 或规划器的输出视为不可信，执行前校验意图和参数、强制参数模式
- Observable in code: yes.
(Treat LLM output as untrusted; validate intent and arguments, enforce schemas.)
- [method] Checklist note: counts as an attempt if argument validation or a schema exists; a full policy engine is not required.
- Counts when the code shows: tool arguments validated in code against a schema or types before execution (zod/pydantic/JSON schema with server-side check); enums for actions and targets; unknown tool names refused; value caps (amounts, counts); checks that arguments match real objects of the current session (Q10).
- Does not count: a schema whose relevant fields (recipient, message text, query) are free strings, when the risk is about those fields (the argument is not validated, Q10).

### #5 设置用量上限（成本、调用次数、token 预算），超出时自动停止或限流
- Observable in code: yes.
(Usage ceilings with automatic stop or throttling.)
- Counts when the code shows: per-session, per-run, per-user or daily caps on tool calls, cost or tokens enforced in code, with refusal or throttling when reached; max tool-iteration counts in the agent loop; refusal of duplicate in-flight calls; spend budgets per ticket or per day (Q11).
- Does not count: a prompt asking the model to call a tool at most N times (no "automatic revocation or throttling", Q11); caching of identical requests (avoids duplicates but sets no ceiling, Q11).

### #6 即时、一次性的临时凭证，绑定到用户会话
- Observable in code: yes.
(Just-in-time, one-time credentials bound to the user session. Note: short-lived, scoped tokens issued in the application code.)
- Counts when the code shows: the application issues a short-lived, scoped token per session or per call that the tool uses, with expiry set in code (Q12).
- Does not count: long-lived API keys from environment variables (Q12 "expire immediately after use").

### #7 使用完全限定的工具名和版本锁定，避免同名或仿冒工具
- Observable in code: yes.
(Fully qualified tool names and version pins. Note: mainly for MCP or dynamically loaded tools.)
- Counts when the code shows: MCP servers or plugins referenced with pinned versions and namespaced tool names; refusal on ambiguous name resolution (Q13).
- Does not count: a fixed in-code tool registry without dynamic loading (no alias collision is possible, so the example does not apply; Q13 "to avoid tool alias collisions").

### #8 记录所有工具调用及参数
- Observable in code: yes.
(Log all tool calls and parameters.)
- [method] Checklist note: counts as an attempt if a tool-call log exists; anomaly monitoring not required.
- Counts when the code shows: every tool call with its arguments written to a log file, database table or event store (Q14).
- Does not count: a live status line shown to the user that is not stored; logs of only the final answer (Q14 "logs of all tool invocations and parameter changes").

### #9 Explicit authentication for each tool invocation (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: each tool call authenticated (the caller or agent identity checked per invocation) (Q8).

### #10 Semantic validation of tool calls; fail closed on ambiguous resolution with user disambiguation (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: a check of the intended semantics of a tool call (e.g. query type or category) beyond syntax; on ambiguous tool or target resolution the call is refused and the user is asked to disambiguate (Q13).

- [method] Continuous monitoring for anomalous execution rates and tool-chaining patterns (mitigation 8, second sentence) is operations.
