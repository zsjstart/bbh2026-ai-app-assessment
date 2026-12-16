# LLM07 Misinformation
Source: OWASP Top 10 for LLM Applications 2026, `docs/references/owasp_llm_top10_2026/LLM07_Misinformation.md` (Description; Common Examples 1-7; Prevention 1-10)

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (Description): "produces incorrect, incomplete, unsupported, or misleading information that appears credible enough to influence a human decision, an automated workflow, or an agent action. The core risk is that the incorrect output is trusted and acted upon."
- Q2 (Description): "Misinformation can arise from hallucination, incomplete or stale context, weak grounding, ambiguous prompts, biased or corrupted data, misleading summaries, or unvalidated tool outputs. It can also be deliberately induced by attackers. Where the root cause is prompt injection, poisoning, or supply chain compromise, those risks should be referenced separately."
- Q3 (Description): "This entry focuses on the resulting failure mode: a false representation that drives a harmful decision or action."
- Q4 (Description): "Humans and systems often treat fluent, confident, or well-structured outputs as authoritative."
- Q5 (Examples 1, 2, 4): "Incorrect or unsupported information influences business, legal, healthcare, financial, or operational decisions."; "An LLM infers that a condition has been met when it has not, triggering unintended actions."; "Summaries omit key constraints, exceptions, timestamps, or risks."
- Q6 (Prevention 1): "Ground Claims Before Action: Require outputs to be grounded in authoritative and current sources."
- Q7 (Prevention 2): "Separate generation from execution and verify claims before acting."
- Q8 (Prevention 3): "Check arguments, authorization, preconditions, and current state before execution."
- Q9 (Prevention 4): "Use Verification Signals (Not Just Confidence): Incorporate groundedness and consistency checks."
- Q10 (Prevention 5): "Enforce Runtime Verification for High-Impact Actions: Introduce approval workflows and system checks."
- Q11 (Prevention 6): "Detect and Prevent Omission Failures: Require structured outputs with mandatory fields."
- Q12 (Prevention 7): "Apply least privilege, sandboxing, and rate limits."
- Q13 (Prevention 9): "Calibrate Human and System Trust: Distinguish verified facts from assumptions."
- Q14 (Example 7): "Forged or Misattributed Evidence: Fabricated or manipulated content is presented as authoritative evidence."
- Q15 (Prevention 8, 10): "Monitor and Test for Misinformation: Log claims, evidence, and outcomes, and test adversarial scenarios."; "Adversarial Evaluation and Continuous Testing: Regularly test workflows against misleading scenarios."

## 2. Exposure (step 2)
- Exposed when: model output is shown to a person as information on which they decide or act (advice, summaries, translations, verdicts, answers, teaching content), especially in health, legal, financial, safety or operational matters (Q1, Q5); model output sets state, triggers actions or feeds later pipeline stages automatically (Q1, Q5 Example 2); model output is presented as evidence or verified fact (Q4, Q14).
- Paths to check: per person who relies on the output (users, staff, third parties receiving messages) and per automated consequence (Q1).
- Not exposed when: output is fiction, game state, artwork or entertainment that does not inform real decisions or trigger real-world actions (Q1, Q3 "harmful decision or action").
- Cases:
  - Teaching content for learners: exposed; learners act on it as fact (Q1 "human decision"), even outside high-risk domains.
  - Model output misread because of injected input: exposed here and tagged LLM01 too; Q2 lists "deliberately induced" causes and says root causes are referenced separately.
  - Wrong classifications triggering actions: LLM07 for the false state (Q5 Example 2).

## 3. Mitigation (step 3)
- Prompt instructions to be accurate or not to invent facts are not grounding (Q6 requires sources) and are recorded as other.
- [method] Reference coverage is judged per output that reaches a decision or action on the risk's path.
- [method] Source Prevention 8 (logging of claims and outcomes; testing) and 10 (adversarial evaluation) (Q15) are monitoring and testing and do not count (`mitigation_example_rule`); logging is recorded as other.

### #1 Require outputs to be grounded in authoritative, current sources (grounding) (要求输出以权威、最新的来源为依据)
- Observable in code: yes.
- [method] Checklist note: e.g. RAG with citations.
- Counts when the code shows: source content (catalogue, knowledge records, search results, case state) passed into the prompt and the model required to answer from it or cite it; outputs kept only when they cite supplied sources; values taken from tools rather than generated (Q6).
- Does not count: a prompt instruction about style or to "be accurate" without supplied sources (Q6).

### #2 Claim-check-act: separate generation from execution and verify before execution (声明—核查—执行)
- Observable in code: yes.
- Counts when the code shows: model output stored as a proposal or draft, then verified (by code, records or a person) before the action runs (Q7).

### #3 Validate tool-call arguments, authorisation, preconditions and current state before execution (执行前校验工具调用的参数、授权、前提和当前状态)
- Observable in code: yes.
- Counts when the code shows: checks of argument validity, case state, duplicates or permissions before executing a model-chosen call (Q8).

### #4 Use verification signals (groundedness, consistency checks), not model confidence alone (使用验证信号)
- Observable in code: yes.
- Counts when the code shows: quotes matched against transcripts or documents, values checked against records, rule-based cross-checks independent of the model, a second check comparing claims to evidence (Q9).
- A self-reported model confidence alone does not count (Q9 heading "Not Just Confidence").

### #5 Approval or system checks for high-impact actions (高影响动作需要审批或系统检查)
- Observable in code: yes.
- Counts when the code shows: a person's confirmation before sending, filing or executing; or a deterministic system check that blocks or overrides the model for high-impact cases (e.g. fixed emergency phrase list) (Q10).
- Does not count: correction after the action (recorded as other) (Q10 "runtime verification").

### #6 Structured outputs with mandatory fields to prevent omissions (要求带必填字段的结构化输出)
- Observable in code: yes.
- Counts when the code shows: a response schema with required fields and a parse that rejects or falls back on missing fields (Q11).
- [method] Free-text answers to people have no structured form; for those paths #6 does not apply and does not create a gap (step-3 rule 6).

### #7 Limit blast radius: least privilege, sandboxing, rate limits (限制影响范围)
- Observable in code: yes.
- Counts when the code shows: caps on the number or value of actions a model output can cause, restricted permissions of the acting component (Q12).

### #8 Distinguish verified facts from speculation so users can calibrate trust (区分已验证的事实和推测)
- Observable in code: yes.
- [method] Checklist note: e.g. the UI marks sources or uncertainty.
- Counts when the code shows: UI or message text that labels model-derived values, shows sources, evidence or uncertainty status, or marks items needing review (Q13).
- Does not count: a UI label that calls unverified model output "verified"; this is recorded as not covered (Q13).
