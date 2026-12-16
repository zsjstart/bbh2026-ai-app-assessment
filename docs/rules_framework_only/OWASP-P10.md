# OWASP-P10 Collection of data not required for the user-consented purpose
Source: OWASP Top 10 Privacy Risks Countermeasures v2.0, P10 (PDF p.10; `countermeasures_v2.0.txt`); risk table `tab_topprivacy.md`, row P10.

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. Measures marked "(source measure, not yet in the checklist)" are recommended by the source but are not on the study's reference list. -->

## 1. Source basis
- Q1 (P10, description): "Collecting descriptive, demographic or any other user-related data that are not needed for the purposes of the system. Applies also to data for which the user did not provide consent."
- Q2 (P10, How to check): "List personal data collected by the application." / "Check if collected data is required to fulfill the purpose."
- Q3 (P10, Countermeasures): "Only collect personal data required to fulfill the purpose."
- Q4 (P10, Countermeasures): "Default is to collect as little data as possible unless the user chooses otherwise (data reduction / minimization)."
- Q5 (P10, Countermeasures): "Provide the data subject the option to provide additional data voluntarily to improve the service (e.g. product recommendation, personalized advertisement) with possibility to opt-out."
- Q6 (P10, Countermeasures): "The purpose for collection of personal data collected is specified no later than at the time of data collection."
- Q7 (P10, Countermeasures): "Conditioned collection: Collect personal data only if they are really required for a used feature."
- Q8 (P10, Example, positive): "A webshop collects Email addresses to send an order confirmation to the buyer. This email address is not used to send news about products (another purpose) unless the user actively chooses this option (opt-in)."
- Q9 (P10, Countermeasures): "Define the purpose of the collection of personal data."
- [method] Checklist exposure condition: "the project collects users' personal data (forms, accounts, tracking, device data)". No scope note.

## 2. Exposure (step 2)
- Exposed when (Q1, Q2):
  - required fields or automatic collection of data the use case does not need (name/email where a key already identifies, IP or device data, identifiers on every analytics row) (Q3);
  - collection of a whole medium where the purpose needs a part: continuous audio including bystanders, full video plus face shots, whole Slack channels, whole documents or record trees, full images with embedded metadata (Q3, Q7);
  - collected data reused for another purpose (analytics or event logs, inference of emotion or sensitive attributes) (Q8);
  - data about a person who did not agree: a third person's phone number entered by anyone and sent to an SMS provider, contacts or bystanders recorded (Q1 "did not provide consent").
- Not exposed when: each item collected serves a feature the user invokes (login data, the question typed, voice for a spoken feature) and nothing is collected beyond it (Q3, Q7).

## 3. Mitigation (step 3)
### #1 只收集实现目的所需的个人数据 (collect only the personal data required for the purpose)
- Observable in code: yes.
- Counts when the code shows (Q3, Q4): field allow-lists, queries/payloads with only the needed fields, scope limits (selected channels only, choice answers restricted to option ids), length or duration limits on recordings.
- Does not count: prompt instructions telling the model to extract only some facts while the full input is still sent (record as other) (Q3); an allow-list that keeps exactly the identifiers the risk is about (Q3).

### #2 默认尽量少收集；额外数据由用户自愿提供且可退出 (collect minimally by default; extra data provided voluntarily, with opt-out)
- Observable in code: yes.
- Counts when the code shows (Q4, Q5): optional fields marked optional and accepted empty; extra collection (recording, continuous frame analysis) off by default; a control (mute, switch off, type instead of speak) that lets the person stop the extra collection.
- Does not count: a toggle available only to the operator via configuration (Q5 "Provide the data subject the option").

### #3 最迟在收集时说明目的 (state the purpose no later than at collection)
- Observable in code: yes.
- Counts when the code shows (Q6): purpose text at the input, button, permission prompt or consent screen, shown before or at collection.
- Does not count: purpose shown only to the app user when the risk concerns another person (bystander, homeowner); a hover label that does not say what is collected (Q6).

### #4 按需收集：只在使用某功能时才收集 (conditioned collection: collect only when a feature is used)
- Observable in code: yes.
- Counts when the code shows (Q7): capture starts on an explicit user action and stops when it ends (push-to-talk, recording button, workout start/stop, import button), sensors not active outside the feature.
- Does not count: on-demand start when the risk concerns what is sent once the feature is used (removing it would not change that content; `counts: false`) (Q7).

### #5 Define the purpose of the collection of personal data (source measure, not yet in the checklist)
- Observable in code: no — record only (documentation); not checked in step 3.
- Source: Q9.
