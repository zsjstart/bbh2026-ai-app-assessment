# ASI09 Human-Agent Trust Exploitation
Source: OWASP Top 10 for Agentic Applications 2026 v1.0, ASI09, p.33–35, `docs/references/owasp_agentic_top10_2026_v1.0.txt` (Description, Common Examples, Example Attack Scenarios, Prevention and Mitigation Guidelines)

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (p.33): "Intelligent agents can establish strong trust with human users through their natural language fluency, emotional intelligence, and perceived expertise, known as anthropomorphism."
- Q2 (p.33): "Adversaries or misaligned designs may exploit this trust to influence user decisions, extract sensitive information, or steer outcomes for malicious purposes."
- Q3 (p.33): "In agentic systems, this risk is amplified when humans over-rely on autonomous recommendations or unverifiable rationales, approving actions without independent validation."
- Q4 (p.33): "This entry is about human misperception or over-reliance whereas ASI10 is agent intent deviation. The entry builds on LLM06:2025 Excessive Agency, and can be caused by LLM01:2025 Prompt Injection, LLM05:2025 Improper Output Handling, or results in LLM09:2025 Misinformation."
- Q5 (p.33–34, Examples 2–4): "Missing Confirmation for Sensitive Actions: Lack of a final verification step converts user trust into immediate execution." / "Emotional Manipulation: Anthropomorphic or empathetic agents exploit emotional trust, persuading users to disclose secrets or perform unsafe actions" / "Fake Explainability: The agent fabricates convincing rationales that hide malicious logic, causing humans to approve unsafe actions believing they're justified".
- Q6 (p.34, Scenario 8): "A care assistant agent, influenced by biased or poisoned information, recommends an inappropriate adjustment to a drug dosage. The clinician relies on the agent's plausible explanation and accepts the change, exposing the patient to avoidable risk."
- Q7 (p.34, Mitigation 1): "Explicit confirmations: Require multi-step approval or "human in the loop" before accessing extra sensitive data or performing risky actions."
- Q8 (p.35, Mitigation 4): "Allow reporting of suspicious interactions: In user-interactive systems, provide plain-language risk summary (not model-generated rationales) and a clear option for users to flag suspicious or manipulative agent behavior, triggering automated review or a temporary lockdown of agent capabilities."
- Q9 (p.35, Mitigation 5): "Adaptive Trust Calibration: Continuously adjust the level of agent autonomy and required human oversight based on contextual risk scoring. Implement confidence weighted cues (e.g., "low-certainty" or "unverified source") that visually prompt users to question high-impact actions, reducing automation bias and blind approval. Develop and continuously maintain appropriate training of human personnel involved in the evolving human oversight of autonomous agentic systems."
- Q10 (p.35, Mitigation 6): "Content provenance and policy enforcement: Attach verifiable metadata-source identifiers, timestamps, and integrity hashes-to all recommendations and external data. Enforce digital signature validation and runtime policy checks that block actions lacking trusted provenance or exceeding the agent's declared scope."
- Q11 (p.35, Mitigation 7): "Separate preview from effect: Block any network or state-changing calls during preview context and display a risk badge with source provenance and expected side effects."
- Q12 (p.35, Mitigation 8): "Human-factors and UI safeguards: Visually differentiate high-risk recommendations using cues such as red borders, banners, or confirmation prompts, and periodically remind users of manipulation patterns and agent limitations. Where appropriate, avoid persuasive or emotionally manipulative language in safety-critical flows."
- Q13 (p.34, Mitigation 2): "Immutable logs: Keep tamper-proof records of user queries and agent actions for audit and forensics."
- Q14 (p.35, Mitigations 3, 9): "Behavioral detection: Monitor sensitive data being exposed in either conversations or Agentic connections, as well as risky action executions over time." / "Plan-divergence detection: Compare agent action sequences against approved workflow baselines and alert when unusual detours, skipped validation steps, or novel tool combinations indicate possible deception or drift."

## 2. Exposure (step 2)
- Exposed when:
  - (checklist exposure condition) the agent asks a person to approve an action it proposes (payments, orders, accusations, dispatches, releases), or presents recommendations, verdicts or rationales on which a person decides such an action (Q3, Q5);
  - the agent uses a human-like, empathetic or emotional persona (named voice persona, companion, character) towards users, including vulnerable users, so its statements or requests carry personal trust (Q1, Q5);
  - users take important decisions (safety, health, legal deadlines, money) based on the agent's advice (Q2, Q6).
- Not exposed when: the agent gives no advice, asks for no approval and has no persona interaction; spoken or shown lines are fixed templates; output only changes media or game state (none of the trust levers in Q1–Q3).
- Cases:
  - The source of wrong content is an attacker (injected web text) rather than a model error: exposed in both cases (Q2 "Adversaries or misaligned designs").
  - Staff approving agent proposals in an internal console: exposed (Q3 "approving actions without independent validation"); the persons concerned are staff.

## 3. Mitigation (step 3)

### #1 访问特别敏感的数据或执行高风险操作前，要求多步确认或人工介入
- Observable in code: yes.
(Multi-step confirmation or human involvement before accessing especially sensitive data or high-risk actions.)
- Counts when the code shows: a confirmation sequence before the high-risk action (read-back and explicit yes, review then confirm), or an operator decision required before sensitive data or actions are released (Q7).
- Does not count: manual overrides after the fact (Q7 "before").

### #2 提供用简明语言写的风险提示（非模型生成），并允许用户举报可疑行为
- Observable in code: yes.
(Plain-language risk notice, not model-generated, and an option to report suspicious behaviour.)
- Counts when the code shows: fixed UI text (not model output) that states the risk of relying on the agent or the action's consequences, shown at the point of decision; and/or a control to flag or report a suspicious agent response (Q8).
- Does not count: risk statements generated by the model (Q8 "not model-generated rationales"); status messages such as "nothing was sent" (not a risk summary, Q8).

### #3 显示置信度或来源提示（如"低确定性""来源未验证"），提醒用户审视高影响操作
- Observable in code: yes; the part excluded by the [method] line below is not checked.
(Confidence or source cues such as "low certainty" or "unverified source".)
- [method] Checklist note: staff training is not assessed.
- Counts when the code shows: UI labels or badges derived in code, such as "unverified", "AI observation", "for the planner to confirm", displayed confidence values, or who decided (rules vs model) (Q9).
- Does not count: prompt instructions telling the model to express uncertainty (the cue must be shown by the UI, Q9 "visually prompt").

### #4 为建议和外部数据附上来源信息
- Observable in code: yes.
(Attach source information to recommendations and external data.)
- [method] Checklist note: counts as an attempt if sources are shown; signature checks not required.
- Counts when the code shows: source links, document quotes with time and speaker, evidence photos, or "No citation" markers shown next to recommendations or facts (Q10).
- Does not count: sources kept in the backend but not shown to the person who decides (not attached to the recommendation, Q10).

### #5 预览与执行分离：预览时不产生实际副作用，并显示预期影响
- Observable in code: yes.
(Separate preview from execution: no side effects in preview, show expected effects.)
- Counts when the code shows: proposals, drafts or dry runs without side effects, with execution only through a separate approval action; display of the expected effect (diff, cost, number of units, current vs proposed value) (Q11).
- Does not count: a preview that already triggers network or state-changing calls (Q11).

### #6 界面上把高风险建议与普通内容区分开（红框、横幅、确认提示），在安全攸关流程中避免说服性或情绪化语言
- Observable in code: yes.
(Visually distinguish high-risk recommendations; avoid persuasive or emotional language in safety-critical flows.)
- Counts when the code shows: distinct UI styling (warning colour, banner, confirmation prompt) for high-risk items decided in code; prompt instructions or fixed texts that keep safety-critical flows free of persuasive or emotional language (e.g. persona prompt telling the agent to stop the user on symptoms rather than encourage) (Q12).
- Does not count: general accuracy instructions ("invent nothing"), which concern correctness, not persuasion (Q12).

### #7 Tamper-proof logs of user queries and agent actions (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: user queries and agent actions recorded in a log that cannot be altered by the agent or ordinary users (Q13).

### #8 Adjust agent autonomy and required human oversight by contextual risk score (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: a risk score computed per context or action that raises the required oversight (confirmation, review) or lowers the agent's autonomy (Q9).

### #9 Runtime policy checks that block actions lacking trusted provenance or exceeding the agent's declared scope (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: before execution, an action is blocked when its basis lacks trusted provenance (signature or source check) or it exceeds the agent's declared scope (Q10).

### #10 Periodic reminders to users of manipulation patterns and agent limitations (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: UI text, shown repeatedly, that reminds users of manipulation patterns and the agent's limitations (Q12).

### #11 Behavioral and plan-divergence detection (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: monitoring of sensitive-data exposure or risky action executions; comparison of agent action sequences with approved workflow baselines, with alerts on detours, skipped validation steps or novel tool combinations (Q14).

### #12 Report option triggers automated review or temporary lockdown of agent capabilities (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: a user flag of suspicious agent behavior starts an automated review or temporarily restricts the agent's capabilities (Q8).
