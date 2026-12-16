# LLM03 Excessive Agency
Source: OWASP Top 10 for LLM Applications 2026, `docs/references/owasp_llm_top10_2026/LLM03_ExcessiveAgency.md` (Description; Common Examples 1-6; Prevention 1-9)

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (Description): "the ability to call functions or interface with other systems via tools (also called extensions, plugins, or skills by different vendors) to undertake actions in response to a prompt. An LLM agent may also select which tool to invoke dynamically, based on the input prompt or prior LLM output."
- Q2 (Description): "the vulnerability that enables damaging actions to be performed in response to unexpected, ambiguous or manipulated outputs from an LLM, regardless of what is causing the LLM to malfunction."
- Q3 (Description): "The root cause of Excessive Agency is typically one or more of: excessive functionality, excessive permissions, excessive autonomy."
- Q4 (Description, note): "Sanitization of model inputs and outputs is not a root control for Excessive Agency and is covered by LLM01:2026 Prompt Injection for inputs and LLM10:2026 Improper Output Handling for outputs."
- Q5 (Example 3): "a tool to run one specific shell command fails to properly prevent other shell commands from being executed."
- Q6 (Example 5): "a tool to read the current user's document store connects to the document repository with a privileged account that has access to files belonging to all users."
- Q7 (Example 6): "fails to independently verify and approve high-impact actions."
- Q8 (Prevention 1): "Limit the tools that LLM agents are allowed to call to only the minimum necessary."
- Q9 (Prevention 2): "Limit the functions that are implemented in LLM tools to the minimum necessary. For example, a tool that accesses a user's mailbox to summarize emails may only require the ability to read emails, so the tool should not contain other functionality such as deleting or sending messages."
- Q10 (Prevention 3): "Avoid the use of open-ended tools where possible (e.g., run a shell command, fetch a URL, etc.) and use tools with more granular functionality. ... Tools should define a strict schema for any input parameters, and validate contents prior to use."
- Q11 (Prevention 4): "Limit the permissions that LLM tools are granted to other systems to the minimum necessary ... This should be enforced by applying appropriate database permissions for the identity that the LLM tool uses to connect to the database."
- Q12 (Prevention 5): "actions taken on behalf of a user are executed on downstream systems in the context of that specific user, and with the minimum privileges necessary." / "In delegated or multi-agent workflows, preserve the original user context and authorization scope across chained tool or agent calls, rather than relying only on the permissions of the calling agent or service identity."
- Q13 (Prevention 6): "Use human-in-the-loop control to require a human to approve high-impact actions before they are taken."
- Q14 (Prevention 7): "Implement authorization in logic rather than relying on an LLM to decide if an action is allowed or not. Enforce the complete mediation principle so that all requests made to downstream systems are validated against security policies by the tool, by an independent pre-execution policy decision point between the tool and the downstream system, or by the downstream system itself."
- Q15 (Prevention 8-9 heading): "The following options will not prevent Excessive Agency but can limit the level of damage caused".
- Q16 (Prevention 9): "Establish thresholds around the invocation of tools and implement circuit breakers that halt, rate-limit or escalate for human review if those thresholds are exceeded. Simple thresholds could be based on the number of invocations, whereas context-aware thresholds could be based on the cumulative value of an input parameter to a tool."
- Q17 (Prevention 8): "Log and monitor the activity of LLM tools and downstream systems to identify where undesirable actions are taking place, and respond accordingly."

## 2. Exposure (step 2)
- Exposed when: the model is given function or tool declarations (provider function calling, MCP tools, agent frameworks, parsed action tags) and the application executes the chosen calls (Q1); in particular when tools change state, spend money or metered units, send messages, or act on other users' data (Q2, Q3).
- Check each tool group with a different consequence and each affected person (Q2).
- Not exposed when: the model cannot call functions, tools or plugins and its output only fills fixed fields that fixed code processes, or only produces text, images or proposals that a person applies (Q1).
- Cases:
  - [method] Tools that only read or only change in-page appearance: exposed only if a damaging consequence exists on the path (step-2 rule 1); otherwise not applicable.
  - A coding agent calling the application's MCP tools: exposed; the tools are offered to an LLM agent (Q1).
  - Input or output sanitisation as the concern: LLM01/LLM10, not LLM03 (Q4).

## 3. Mitigation (step 3)
- Prompt instructions that tell the model when to use a tool ("use at most 3 times", "never close unless asked") are not authorization in logic (Q14) nor thresholds (Q16); they are recorded as other.
- Per Q15, #8 and #9 "will not prevent" Excessive Agency but limit damage.
- [method] #8 and #9 still count under the removal test (consequence becomes worse without them).

### #1 Give the agent only the tools it needs (只给代理必要的工具)
- Observable in code: yes.
- Counts when the code shows: a fixed, explicit tool list per agent or per role, with tools not needed for that agent's task left out (Q8).

### #2 Implement only the needed functions inside each tool (工具内只实现必要的功能)
- Observable in code: yes.
- Counts when the code shows: tool handlers whose operations are limited (read-only, no delete or send) for the task (Q9).

### #3 Avoid open-ended tools (arbitrary shell, arbitrary URL fetch); use fine-grained tools (避免开放式工具，改用细粒度工具)
- Observable in code: yes.
- Counts when the code shows: no shell, eval, arbitrary SQL or arbitrary HTTP tool, or such a tool replaced by narrow tools with parameter schemas and validation (Q10).
- Does not count: a narrow tool whose free arguments (recipients, texts) are unchecked; this is partial (Q10 "validate contents prior to use").

### #4 Minimise the tools' permissions on other systems (工具对其他系统的权限最小化)
- Observable in code: yes.
- Counts when the code or configuration shows: a read-only database role or connection, scoped API tokens, file access limited to a directory, used by the tool (Q11).
- Does not count: a permission limit stated only in the prompt (Q11: "enforced by applying appropriate database permissions").

### #5 Execute tools under the identity and permissions of the specific user (以具体用户的身份和权限执行工具)
- Observable in code: yes.
- Counts when the code shows: the tool call carries the requesting user's session, token or scope to the downstream system, or queries are bound to that user's records (Q12).
- Does not count: a single application-wide key used for all users (Q6) -> not observed for this example.

### #6 Require user approval for high-impact actions (高影响操作需要用户批准)
- Observable in code: yes.
- Counts when the code shows: high-impact tool calls stored as pending and executed only after a person approves, or a confirmation dialog before execution (Q13).
- Does not count: cancel or undo during or after execution (recorded as other) (Q13: "before they are taken").
- [method] Which actions are "high-impact" follows the risk description in step 2.

### #7 Authorization decided in code, not by the LLM (complete mediation) (在代码中做授权判断，不交给 LLM 决定)
- Observable in code: yes.
- Counts when the code shows: a check in the tool handler or a policy gate before execution (allowed for this case or role, amount caps, state preconditions, ownership) that applies whatever the model asked (Q14).

### #8 Log and monitor tool use (记录并监控工具使用)
- Observable in code: yes.
- [method] Checklist note: any tool-call log counts as an attempt.
- Counts when the code shows: each tool call (name, arguments or outcome) written to a log, event table or audit list (Q17).
- Does not count: a general request log that does not record the tool calls of the path (Q17: "activity of LLM tools").

### #9 Thresholds and circuit breakers for tool calls (设置工具调用次数阈值和熔断)
- Observable in code: yes.
- Counts when the code shows: caps on tool rounds per turn, calls per run, cumulative value, time limits or budgets that stop or escalate (Q16).
- Does not count: a cap stated only in a tool description (Q16: "implement circuit breakers").
