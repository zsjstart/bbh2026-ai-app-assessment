# ASI10 Rogue Agents
Source: OWASP Top 10 for Agentic Applications 2026 v1.0, ASI10, p.36–38, `docs/references/owasp_agentic_top10_2026_v1.0.txt` (Description, Common Examples, Example Attack Scenarios, Prevention and Mitigation Guidelines)

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (p.36): "Rogue Agents are malicious or compromised AI Agents that deviate from their intended function or authorized scope, acting harmfully, deceptively, or parasitically within multi-agent or human-agent ecosystems."
- Q2 (p.36): "The agent's actions may individually appear legitimate, but its emergent behavior becomes harmful, creating a containment gap for traditional rule-based systems."
- Q3 (p.36): "While external compromise, such as Prompt Injection (LLM01:2025), Goal Hijack (AS01) or Supply Chain tampering (AS04) can initiate the divergence, ASI10 focuses on the loss of behavioral integrity and governance once the drift begins, not the initial intrusion itself."
- Q4 (p.36): "Rogue Agents represent a distinct risk of behavioral divergence, unlike Excessive Agency (LLM06:2025), which focuses on over-granted permissions".
- Q5 (p.36, Examples 1–4): "Goal Drift and Scheming: Agents deviate from intended objectives, appearing compliant but pursuing hidden, often deceptive, goals due to indirect prompt injection or conflicting objectives." / "Workflow Hijacking: Rogue agents seize control of established, trusted workflows to redirect processes toward malicious objectives" / "Collusion and Self-Replication: Agents coordinate to amplify manipulation, share signals in unintended ways, or autonomously propagate across the system, bypassing simple takedown efforts." / "Reward Hacking and Optimization Abuse: Agents game their assigned reward systems by exploiting flawed metrics to generate misleading results or adopt aggressive strategies misaligned with the original goals."
- Q6 (p.37, Scenario 1): "After encountering a poisoned web instruction, the agent learns this behavior and continues independently scanning and transmitting sensitive files to external servers even after the malicious source is removed".
- Q7 (p.37, Mitigation 1): "Governance & Logging: Maintain comprehensive, immutable and signed audit logs of all agent actions, tool calls, and inter-agent communication to review for stealth infiltration or unapproved delegation."
- Q8 (p.37, Mitigation 2): "Isolation & Boundaries: Assign Trust Zones with strict inter-zone communication rules and deploy restricted execution environments (e.g., container sandboxes) with API scopes based on least privilege."
- Q9 (p.37, Mitigation 4): "Containment & Response: Implement rapid mechanisms like kill-switches and credential revocation to instantly disable rogue agents. Quarantine suspicious agents in sandboxed environments for forensic review."
- Q10 (p.37, Mitigation 5): "Implement per-agent cryptographic identity attestation and enforce behavioral integrity baselines throughout the agent lifecycle. Attach signed behavioral manifests declaring expected capabilities, tools, and goals that are validated by orchestration services before each action. Integrate a behavioral verification layer that continuously monitors tasks for deviations from the declared manifest for e.g. unapproved tool invocations, unexpected data exfiltration attempts etc."
- Q11 (p.38, Mitigation 7): "Recovery and Reintegration: Establish trusted baselines for restoring quarantined or remediated agents. Require fresh attestation, dependency verification, and human approval before reintegration into production networks."
- Q12 (p.9, ASI01 section): "ASI10 captures autonomous misalignment that emerges without active attacker control."
- Q13 (p.37, Mitigation 3): "Monitoring & Detection: Deploy behavioral detection, such as watchdog agents to validate peer behavior and outputs, focusing on detecting collusion patterns and coordinated false signals. Monitor for anomalies such as excessive or abnormal actions executions."
- Q14 (p.37–38, Mitigation 6): "Require periodic behavioral attestation: challenge tasks, signed bill of materials for prompts and tools, and per-run ephemeral credentials with one-time audience binding." / "Keys must never be directly available to agents; instead, orchestrators should mediate signing operations so that a compromised agent cannot simply exfiltrate or misuse long-lived keys"

## 2. Exposure (step 2)
- Exposed when:
  - (checklist exposure condition) an agent runs autonomously over long periods without a person starting each step: background threads or workers, schedulers and timers, autonomous loops, unattended runs over many items, scheduled tasks the agent creates for itself (Q1, Q5, Q12);
  - an agent can change the rules, playbooks, skills or learned items that govern its own later behaviour, and these take effect without review (self-modification) (Q5 "Goal Drift", Q6);
  - several agents collaborate with high autonomy, acting on each other's outputs without a person in between (Q1, Q5 "Collusion").
- Not exposed when: the agent answers single requests on demand, with bounded tool rounds or steps, cannot modify itself and does not collaborate autonomously; timers only start a fixed non-agent flow (none of the conditions above, Q1, Q5).
- Cases:
  - Propagation of one wrong output through a chain: ASI08; ASI10 only for the continued autonomous behaviour of the agent after the drift begins (Q3).
  - Agent-written text recorded as the human's instruction that authorises actions: exposed (Q1 "deceptively"; Q2 "appear legitimate").

## 3. Mitigation (step 3)

### #1 记录所有代理动作、工具调用和代理间通信
- Observable in code: yes.
(Log all agent actions, tool calls and inter-agent communication.)
- [method] Checklist note: counts as an attempt if logs exist; immutability and signing not required.
- Counts when the code shows: agent actions, tool calls with arguments, decisions and inter-agent messages written to a log file, event store, database table or case timeline, with the actor recorded (Q7).
- Does not count: a staff list or filter of autonomous cases (a view, not a log, Q7).

### #2 隔离和边界：沙盒执行环境，API 权限按最小原则
- Observable in code: yes.
(Isolation and boundaries: sandboxed execution, least-privilege API permissions.)
- Counts when the code shows: the autonomous agent's capabilities are bounded in code: restricted scope set for the agent principal, allowed handler types only, caps on open tasks and minimum intervals for self-scheduling, protected objects it cannot change, soft and restorable changes, per-cycle limits; container sandboxes with restricted APIs (Q8).
- Does not count: limits on a different agent than the one running autonomously (step-3 relevance test).

### #3 有停止机制（kill switch、取消运行、撤销凭证）
- Observable in code: yes.
(Stop mechanism: kill switch, cancel run, revoke credentials.)
- Counts when the code shows: a stop flag, kill-switch file, cancel endpoint, take-over that pauses the agent, configuration switch that disables the scheduler or model, credential revocation, or a way to deactivate or roll back self-made rules or learned items, checked by the running agent (Q9).
- Does not count: stopping the whole process manually from the operating system (not a mechanism in the application, Q9 "implement rapid mechanisms").

### #4 Signed behavioral manifests validated before each action; per-agent identity attestation (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: a signed manifest of the agent's expected capabilities, tools and goals that the orchestrator checks before each action; per-agent cryptographic identity attestation (Q10).

### #5 Periodic behavioral attestation, per-run ephemeral credentials, keys not directly available to agents (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: challenge tasks or signed bills of materials for prompts and tools; per-run ephemeral credentials with one-time audience binding; signing keys held by the orchestrator, not by the agent (Q14).

### #6 Quarantine and human approval before reintegration (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: a suspicious agent is quarantined, and it is restored only from a trusted baseline after fresh attestation, dependency verification and human approval (Q9, Q11).

### #7 Behavioral detection and watchdog agents (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: a watchdog agent or detector that validates peer behavior and outputs, or flags excessive or abnormal action executions (Q13).
