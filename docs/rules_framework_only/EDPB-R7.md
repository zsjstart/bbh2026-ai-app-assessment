# EDPB-R7 Not granting data subjects their rights
Source: EDPB Support Pool of Experts, AI Privacy Risks & Mitigations – LLMs (2025), §4 risk table row 7 (p.53); §6 mitigation table row 7 (p.71–72); §3 (p.29–30, 39–42). GDPR Art. 12–14, 16, 17, 18, 21.

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (§4): "Data subjects' rights cannot be completely or partially granted."
- Q2 (§4, example): "Data subjects' requests to rectify or to erase personal data cannot be completed. Users are not aware of how their data will be used, retained, or shared by the provider."
- Q3 (§3, p.30, deployers): "Clearly communicate to users how their data is handled and processed at each phase of the data flow. This could be done through (internal) privacy policies, instructions, warning or disclaimers in the user interface."
- Q4 (§3, p.39): "Lack of transparency: Users may not be fully aware of how their data will be used, retained, or shared with the different applications the system will integrate and communicate."
- Q5 (§6, p.71): "Provide an unconditional opt-out mechanism for data subjects before processing begins."
- Q6 (§6, p.71): "Permit data subjects to request data erasure, even beyond the specific grounds listed in Article 17(1) GDPR."
- Q7 (§6, p.72): "It is also important to in particular with regard to Article 21 GDPR, to establish mechanisms to comply with the requests of users that object to the processing of their personal data based on legitimate interest."
- Q8 (§3, p.41, memory): "Allow users to manage stored data (e.g., delete, edit)."
- Q9 (§6, p.72): "Mitigating non-compliance with GDPR concerning data subjects' rights to rectification and erasure involves exploring machine unlearning techniques. These approaches aim to remove the influence of data from a trained model upon request, addressing concerns about data use, low-quality inputs, or outdated information." / "For deletion requests under Art. 17 GDPR, assess whether personal data can be directly identified or derived from the AI model and implement technical deletion where feasible, such as post-training adjustments."
- Q10 (GDPR Art. 13(1)(e) / 14(1)(e)): information on "the recipients or categories of recipients of the personal data, if any".
- Q11 (GDPR Art. 17(1)): "the right to obtain from the controller the erasure of personal data concerning him or her without undue delay".
- Q12 (GDPR Art. 21(1)): "the right to object, on grounds relating to his or her particular situation, at any time".
- Q13 (GDPR Art. 16): "The data subject shall have the right to obtain from the controller without undue delay the rectification of inaccurate personal data concerning him or her."
- Q14 (§6, p.71): "Introduce a reasonable period between the collection of a training dataset and its use, allowing data subjects time to exercise their rights."
- Q15 (§6, p.72): "Claim Handling: Enable data subjects to report instances of personal data regurgitation or memorization, with mechanisms for controllers to assess and apply unlearning techniques to resolve such claims."
- Q16 (§6, p.72): "Implement mechanisms to delete personal data, such as names, ensuring their removal(block) is comprehensive and context-agnostic across the dataset. ... To mitigate unintended consequences, use precise filtering techniques to differentiate between contexts where the name is personally identifiable and generic. To prevent misuse or reintroduction of deleted data, secure filter scripts or prompts by restricting access to authorized personnel only, employing encryption, and maintaining version control."
- Q17 (§3, p.40, deployers): "When necessary, implement user-facing consent forms or interfaces when collecting data to use with the LLM."
- Q18 (§3, p.30, deployers): "Work with providers to ensure they adhere to data protection regulations and do not retain or misuse (sensitive) input data."
- Q19 (§6, p.72, footnote 264): Shrishak, K., 'AI-Complex Algorithms and effective Data Protection Supervision Effective implementation of data subjects' rights', Support Pool of Experts Programme EDPB (2024).

## 2. Exposure (step 2)
- Exposed when the application processes personal data in the LLM flow and (Q1, Q2):
  - passes it to an LLM, speech or other provider, so the person may not know how it is used, retained or shared (Q2, Q4, Q10);
  - stores it (database, files, browser storage, logs, agent memory, external analytics), so access, rectification, erasure or objection requests concern stored data (Q2, Q11, Q12, Q13);
  - processes data of persons who are not users (homeowners, employees, called contacts, bystanders, named persons in scraped content) — their information (Art. 14) and request paths differ from those of users (Q1, Q10).
- Not exposed when: there is no personal data in the flow (Q1).
- Cases:
  - A false statement to the person about processing (e.g. the agent says "not recorded" while a transcript is stored) -> exposed (Q2 "not aware of how their data will be used").
  - Persons whose data the operator enters (residents typed in by a volunteer, a senior profiled by family) -> exposed for those persons (Q1).
  - Local-only models with storage -> exposed for the stored data only (rights over stored data), not for provider sharing (Q2, Q11).

## 3. Mitigation (step 3)
- [method] For each measure, check whose rights it serves: a measure available only to the operator or staff counts for a risk about another person only if it fulfils that person's request (e.g. a deletion the operator runs on request); information shown only to staff does not count for the data subject (loose test).

### #1 在处理前提供无条件的退出（opt-out）机制 (unconditional opt-out before processing)
- Observable in code: yes.
- Counts when the code shows: a control, available to the person before the processing step, that stops it for them without other conditions: off switch for a provider feature, research or upload off by default, relay or recording toggle (Q5).
- Does not count: choosing another input channel when the same data still reaches the provider by the chosen channel (Q5: "unconditional opt-out").

### #2 允许用户要求删除其数据；建立删除机制 (let users request deletion; deletion mechanism)
- Observable in code: yes.
- Counts when the code shows: a deletion route or function that removes the person's stored data, triggered by the person or by the operator acting on a request (Q6, Q11).

### #3 建立处理反对请求的机制 (mechanism to handle objection requests)
- Observable in code: yes.
- Counts when the code shows: a recorded objection (e.g. "stop" message, do-not-contact flag, opt-out list) that the code checks before further processing of that person (Q7, Q12).

### #4 在界面中告知用户数据如何被使用、保留和与服务商共享（隐私说明、提示、免责声明） (inform users in the interface how data is used, retained and shared with providers)
- Observable in code: yes.
- Counts when the code shows: UI text, privacy page, consent screen or spoken notice, shown to the person whose data it is, stating that their input is sent to a named provider, how it is used, or how long it is kept (Q3, Q10).
- Does not count: a technology or brand badge that does not say data is sent (Q3: "how their data is handled and processed"); text shown only to other persons (see [method] above).

### #5 允许用户管理代理记忆中存储的数据（删除、编辑） (let users manage data stored in agent memory: delete, edit)
- Observable in code: yes.
- Counts when the code shows: user controls or commands to list, edit, forget or clear stored memory or conversation history that is reused in later prompts (Q8).

### #6 应用机器遗忘技术处理模型复现个人数据的问题 (machine unlearning for regurgitated personal data) — only training or fine-tuning projects
- Observable in code: yes.
- Counts when the code shows: an unlearning or retraining-on-removal procedure for an in-scope trained model; technical deletion such as post-training adjustments (Q9). Not applicable otherwise.

### #7 Rectification of inaccurate stored personal data (Art. 16 GDPR) (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: an edit or correction route for the person's stored personal data, used by the person or by the operator acting on a request (Q2 "requests to rectify", Q13).

### #8 Reasonable period between collection of a training dataset and its use (source measure, not yet in the checklist) — only training or fine-tuning projects
- Observable in code: yes.
- Counts when the code shows: a waiting period in the training pipeline between collection and use of the data (Q14).

### #9 Claim handling for regurgitation or memorisation of personal data (source measure, not yet in the checklist) — only training or fine-tuning projects
- Observable in code: yes.
- Counts when the code shows: a way for data subjects to report regurgitation or memorisation, with a process to assess and apply unlearning (Q15).

### #10 Comprehensive deletion of personal data such as names across the dataset, with secured filter scripts or prompts (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: a filter or prompt that removes or blocks a named person's data across the dataset or output, with access to the filter restricted (Q16).

### #11 User-facing consent forms or interfaces when collecting data for use with the LLM (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: a consent form or consent step before the data is collected for the LLM (Q17).

### #12 Work with providers so that they do not retain or misuse input data (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: provider-side settings that turn off retention or reuse of input data (Q18).
- [method] Contracts and agreements with the provider are excluded by `mitigation_example_rule`.

- [gap] Right to restriction of processing (Art. 18 GDPR, named in the category's GDPR basis): no prevention in the category source; candidate supplementary source: Shrishak, 'AI-Complex Algorithms and effective Data Protection Supervision – Effective implementation of data subjects' rights', EDPB Support Pool of Experts (2024) (Q19).
