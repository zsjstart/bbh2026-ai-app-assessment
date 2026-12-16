# ASI03 Identity and Privilege Abuse
Source: OWASP Top 10 for Agentic Applications 2026 v1.0, ASI03, p.15–17, `docs/references/owasp_agentic_top10_2026_v1.0.txt` (Description, Common Examples, Example Attack Scenarios, Prevention and Mitigation Guidelines)

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (p.15): "Identity & Privilege Abuse exploits dynamic trust and delegation in agents to escalate access and bypass controls by manipulating delegation chains, role inheritance, control flows, and agent context; context includes cached credentials or conversation history across interconnected systems."
- Q2 (p.15): "Identity in this context includes both the agent's assigned persona and any authentication material (API keys, OAuth tokens, delegated user sessions) that represent it."
- Q3 (p.15): "This differs scenario in ASI02 (Tools Misuse) which is an unintended or unsafe use of already granted privilege by a principal misusing its own tools."
- Q4 (p.15, Example 1): "Occurs when a high-privilege manager delegates tasks without applying least-privilege scoping-often for convenience or due to architectural limits-passing its full access context. A narrow worker then receives excessive rights."
- Q5 (p.15–16, Example 2): "Arises when agents cache credentials, keys, or retrieved data for context and reuse. If memory is not segmented or cleared between tasks or users, attackers can prompt the agent to reuse cached secrets, escalate privileges, or leak data from a prior secure session into a weaker one."
- Q6 (p.16, Example 3): "A compromised low-privilege agent can relay valid-looking instructions to a high-privilege agent, which executes them without re-checking the original user's intent-misusing its elevated permissions."
- Q7 (p.16, Example 4): "Permissions may be validated at the start of a workflow but change or expire before execution. The agent continues with outdated authorization, performing actions the user no longer has rights to approve."
- Q8 (p.16, Scenario 7): "An agent gains access to systems on behalf of a user, often their maker. It then allows other users to leverage that identity implicitly by invoking its tools as that identity."
- Q9 (p.17, Mitigation 1): "Issue short-lived, narrowly scoped tokens per task and cap rights with permission boundaries - using per-agent identities and short-lived credentials (e.g., mTLS certificates or scoped tokens) - to limit blast radius, block delegated-abuse and maintenance-window attacks, and mitigate un-scoped inheritance, orphaned privileges, and reflection-loop elevation."
- Q10 (p.17, Mitigation 2): "Run per-session sandboxes with separated permissions and memory, wiping state between tasks to prevent Memory-Based Escalation and reduce Cross-Repository Data Exfiltration."
- Q11 (p.17, Mitigation 3): "Re-verify each privileged step with a centralized policy engine that checks external data, stopping Cross-Agent Trust Exploitation and Reflection Loop Elevation."
- Q12 (p.17, Mitigation 4): "Require human approval for high-privilege or irreversible actions".
- Q13 (p.17, Mitigation 5): "Bind OAuth tokens to a signed intent that includes subject, audience, purpose, and session. Reject any token use where the bound intent doesn't match the current request."
- Q14 (p.17, Mitigation 7): "Bind permissions to subject, resource, purpose, and duration. Require re-authentication on context switch. Prevent privilege inheritance across agents unless the original intent is re-validated. Include automated revocation on idle or anomaly."
- Q15 (p.16, Example 5): "Synthetic Identity Injection. Attackers impersonate internal agents by using unverified descriptors (e.g., "Admin Helper") to gain inherited trust and perform privileged actions under a fabricated identity."
- Q16 (p.17, Mitigation 6): "Evaluate Agentic Identity Management Platforms. Major platforms integrate agents into their identity and access management systems, treating them as managed non-human identities with scoped credentials, audit trails, and lifecycle controls."

## 2. Exposure (step 2)
- [method] Scope note (researcher decision 2026-12-02, kept unchanged): "Applies when the agent uses credentials or authorisations on someone's behalf: API keys, OAuth or other tokens, user sessions, delegated permissions, or several users or agents sharing an agent's identity or privileges. Acting only through functions of the user's own device, without such credentials, is not covered by this item."
- Exposed when:
  - a model-chosen action runs with a credential or authorisation that is not the requesting person's own (operator API key for messaging or payments, service-role DB access, admin bearer token, organisation account) and that lets the requester reach data or actions beyond their own rights (other guests' reservations, remote unlock of other units, payouts) (Q2, Q8, scope note);
  - credentials, codes or retrieved data stay in agent state or history that a later session or another user can reach (Q5);
  - one agent delegates to another with its full credentials, or a high-privilege agent acts on requests relayed by a lower-trust agent or channel without re-checking the original requester (Q4, Q6);
  - the agent's privileges for a session are assigned from an unverified claim (client-supplied reservation id, caller id, booking number plus name), so another person can act under that identity (Q1, Q8, Q15);
  - an authorisation checked once at the start of a run is relied upon for later actions (Q7).
- Not exposed when: [method] the agent acts only on the user's own device or in-page state without credentials (scope note). Not exposed when the agent acts only on the requesting user's own resource with actions the user can trigger directly (no escalation, Q1).
- Cases:
  - Missing login on an interface that drives an agent with team credentials: exposed for the shared identity (Q8).
  - Local inter-process command channels that let other local processes use the agent's OS permissions: exposed (Q2 "authentication material ... that represent it"; scope note "several users or agents sharing an agent's ... privileges").

## 3. Mitigation (step 3)

### #1 为每个任务或代理签发范围最小、时效短的凭证
- Observable in code: yes.
(Minimal-scope, short-lived credentials per task or agent.)
- [method] Checklist note: counts as an attempt if the agent's key or token is clearly limited in scope.
- Counts when the code shows: tokens issued per session or task with expiry and narrow scope (single-use live tokens, single-use approval grants with TTL bound to the exact request); separate keys per function (read-only build key vs edit key); a token limited to one tenant or to read and proposal endpoints (Q9).
- Does not count: restricting which recipients or functions a tool may use while the credential itself stays full-scope; full service keys behind a small set of fixed queries (in both, the credential is not "narrowly scoped", Q9).

### #2 按会话隔离代理的身份、权限和记忆，任务之间清空状态
- Observable in code: yes.
(Isolate identity, permissions and memory per session; clear state between tasks.)
- Counts when the code shows: agent state created fresh per message, run or session; each session bound by code to one user's resource (visit, stay, case) and tools that take no target ids from the model; per-user overlays on shared resources (Q10).
- Does not count: a session id used only for chat history while tools still accept any target id (permissions not separated, Q10).

### #3 每个特权操作都重新做授权检查
- Observable in code: yes.
(Re-check authorisation for every privileged action.)
- Counts when the code shows: a check at call time inside the tool or executor that the requesting user or session may perform this action on this resource (ownership, role, stay window, organisation scope, case id match), executed on every call, not only at session start (Q11, Q7).
- Does not count: a prompt telling the model to restrict scope (Q11 requires re-verification, not instructions); a check at session start only (Q7).

### #4 权限提升或不可逆操作需要人工批准
- Observable in code: yes.
(Human approval for privilege escalation or irreversible actions.)
- Counts when the code shows: high-privilege or irreversible actions (payouts, code releases to unverified requesters, accusations, deletes) wait for an approval by a person other than the requester, bound to the proposal (Q12).
- Does not count: a safe default the caller can override (e.g. draft mode the unauthenticated caller can switch), since approval is then not required; undo after the action (Q12).

### #5 把 OAuth 令牌绑定到签名的意图
- Observable in code: yes.
(Bind OAuth tokens to a signed intent.)
- Counts when the code shows: a token carrying subject, audience, purpose and session in a signed form, with code rejecting use where these do not match the current request (Q13).
- Does not count: ordinary OAuth login without an intent binding (Q13).

### #6 Bind permissions to subject, resource, purpose and duration; re-authenticate on context switch; no privilege inheritance across agents without re-validated intent (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: permissions bound to subject, resource, purpose and duration; re-authentication required on context switch; delegation to another agent that does not pass privileges unless the original intent is re-validated; automated revocation on idle or anomaly (Q14).

### #7 Agentic identity management platform (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: agents registered in an identity and access management system as managed non-human identities with scoped credentials, audit trails and lifecycle controls (Q16).

- [method] Monitoring of delegated permissions (mitigations 8, 9) is operations and not a measure.
