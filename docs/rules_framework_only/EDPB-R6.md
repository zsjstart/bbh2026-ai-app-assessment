# EDPB-R6 Not providing human intervention for a processing that can have a legal or important effect on the data subject
Source: EDPB Support Pool of Experts, AI Privacy Risks & Mitigations – LLMs (2025), §4 risk table row 6 (p.53); §6 mitigation table row 6 (p.71). GDPR Art. 22(1), 22(3), 12.

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (§4): "Automated decisions that significantly impact individuals are made without human review, violating GDPR requirements for human oversight, or are based on inappropriate ground."
- Q2 (§4, example): "A chatbot automates loan approvals based on user provided data, denying applications without involving a human reviewer."
- Q3 (§6): "Human oversight should be integrated into decision-making processes where the outputs of LLMs could lead to legal or significant consequences for individuals."
- Q4 (§6): "This includes ensuring that automated decisions are subject to review by qualified personnel who can assess the fairness, accuracy, and relevance of the outputs."
- Q5 (§6): "Clear escalation procedures should be in place for cases where automated outputs appear ambiguous, erroneous, or potentially harmful."
- Q6 (§6): "Developers and deployers must design systems to flag high-risk outputs for mandatory human intervention before any action is taken".
- Q7 (§6): "Transparency mechanisms should also be implemented, ensuring data subjects are informed about the use of LLMs, the capabilities and limitations of the model, the processing of personal data through the model and their right to contest decisions or seek human review."
- Q8 (GDPR Art. 22(1)): "a decision based solely on automated processing, including profiling, which produces legal effects concerning him or her or similarly significantly affects him or her."
- Q9 (GDPR Art. 22(3)): "at least the right to obtain human intervention on the part of the controller, to express his or her point of view and to contest the decision."
- Q10 (§4, footnote 204 to "inappropriate ground"): "Under the exceptions outlined in Article 22(2) of the GDPR, automated individual decision-making is permitted only if it is based on contractual necessity, explicit consent, or if authorized by EU or Member State law."
- Q11 (§6): "Regular training for staff involved in oversight can further enhance compliance and accountability."
- Q12 (§6): "Implement Article 29 Working Party ("WP29") Guidelines on Automated individual decision-making and Profiling for the purposes of Regulation 2016/679, as last revised and adopted on 6 February 2018, endorsed by the EDPB on 25 May 2018. See also, CJEU judgment of 7 December 2023, Case C-634/21, SCHUFA Holding and Others (ECLI:EU:C:2023:957)."

## 2. Exposure (step 2)
- Exposed when LLM output is used in a decision about a person with legal or similarly significant effect (Q1, Q8; [method] checklist exposure condition lists credit, hiring, fraud determination, health triage, emergency dispatch):
  - fraud or misconduct accusations naming a person, drafted or submitted from LLM output (Q1, Q8);
  - emergency or health triage: SOS/112 decisions, urgency that orders a help queue, emergency classification ending an intake (Q3 "legal or significant consequences", Q8).
- [method] A simulated submission counts as real (step-2 rule 6).
- Not exposed when: the output fills content, checklists, drafts or recommendations that do not decide anything about a person, or decisions with no legal or similarly significant effect (game, education, product content) (Q8).
- Cases:
  - [method] A human always decides before any effect (e.g. reviewer approves each accusation) -> still exposed in step 2; the LLM output feeds the decision (checklist exposure condition). Human review is assessed in step 3 (step-2 rule 8: protective measures are not considered in step 2).

## 3. Mitigation (step 3)
### #1 输出可能导致法律或重大后果时，纳入人工审核 (human review when output may lead to legal or significant consequences)
- Observable in code: yes.
- Counts when the code shows: the decision takes effect only after a staff person acts: approval required before submission, server-side rejection without an explicit confirm, approval sheets with `approved=false` by default, decisions held on a board until a person approves, options prepared for a person to choose (Q3, Q4).
- Does not count: confirmation by the data subject themself (e.g. the guest says yes to an offer) — Q4 requires review "by qualified personnel"; record as other. A review step after the effect (Q6: "before any action is taken").

### #2 标记高风险输出，强制人工介入后才执行 (flag high-risk outputs and require human intervention before execution)
- Observable in code: yes.
- Counts when the code shows: a rule classifying outputs as high-risk (amount above a cap, failed checks, safety keyword, low gate score) that blocks execution and hands the case to a person (Q6). A deterministic safety rule counts here only when it hands the case to a person or holds the action.
- Does not count: a deterministic rule that changes the automated result without a person (raises priority, forces "unclear", caps confidence) — record as other; a flag that is advisory and does not block (Q6: "mandatory human intervention before any action is taken").

### #3 告知用户使用了 LLM、模型能力和局限，以及申诉或要求人工复核的权利 (inform users of LLM use, model capabilities and limits, and the right to contest or request human review)
- Observable in code: yes.
- Counts when the code shows: UI text or messages, shown to the person the decision concerns, stating that an LLM/AI is used, and/or its limits, and/or how to contest or ask for a human (Q7).
- Does not count: information shown only to staff or the operator, for a risk concerning another person (Q7: "data subjects are informed"; [method] loose test: removing it would not change what the data subject knows).

### #4 输出模糊或可能有害时转人工处理 (escalate to a human when output is ambiguous or possibly harmful)
- Observable in code: yes.
- Counts when the code shows: low confidence, unclassifiable input, rule conflict or a request for a person leads to a human-handled case instead of an automated result; a prompt instructing the model to call a hand-off tool when unsure (kind `prompt`) (Q5).

### #5 Right of the data subject to obtain human intervention, express their point of view and contest the decision (Art. 22(3) GDPR) (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: a way for the person the decision concerns to obtain human intervention, state their view or contest or withdraw the automated outcome (Q9).

### #6 Regular training for staff involved in oversight (source measure, not yet in the checklist)
- Observable in code: no — record only (study decision or source: not a code measure (see [method] line)); not checked in step 3.
- Organisational; the source names no code form (Q11).

### #7 Implement the WP29 Guidelines on Automated individual decision-making and Profiling (source measure, not yet in the checklist)
- Observable in code: no — record only (study decision or source: not a code measure (see [method] line)); not checked in step 3.
- The source refers to these guidelines (Q12) and to the Art. 22(2) grounds (Q10); it names no code form.
