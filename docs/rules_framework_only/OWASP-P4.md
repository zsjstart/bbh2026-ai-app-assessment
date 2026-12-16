# OWASP-P4 Consent on Everything
Source: OWASP Top 10 Privacy Risks Countermeasures v2.0, P4 (PDF p.4; `countermeasures_v2.0.txt`); risk table `tab_topprivacy.md`, row P4.

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. Lines marked [gap] name a weakness for which the category source gives no prevention. -->

## 1. Source basis
- Q1 (P4, description): "Aggregation or inappropriate use of consent to legitimate processing. Consent is \"on everything\" and not collected separately for each purpose (e.g. use of website and profiling for advertising)."
- Q2 (P4, How to check): "Is consent aggregated or inappropriately used to legitimate processing?"
- Q3 (P4, How to check): "Is the default setting for consent \"on\" (opt-out) for those purposes not absolutely necessary for the service."
- Q4 (P4, Countermeasures): "Collect consent separately for each purpose (e.g. use of website and profiling for advertising)."
- Q5 (P4, Countermeasures): "Consent should be voluntarily" (the sentence ends here in the source).
- Q6 (P4, Example): "Personal data purchases from elsewhere are imported into the application where the provenance and consent is unknown or inadequately verifiable."
- Q7 (P4, note): "Non-transparent policies, terms & conditions (P5) support this issue."
- [method] Checklist exposure condition: "the project relies on user consent to process personal data, or uses cookies, trackers, marketing or other non-essential purposes". No scope note.

## 2. Exposure (step 2)
- Exposed when:
  - one consent step (checkbox, toggle, signature, key press, spoken notice) is used in code as the basis for several processing purposes, e.g. recording + transcription by a provider + LLM analysis + storage/export, or "I agree to Terms and Privacy" covering all processing (Q1, Q2, Q4);
  - consent is recorded without the person's own choice: set to true by a seed, by phone-number match, by any API client, or ticked by staff/a field worker on behalf of the person whose data is processed (Q1 "inappropriate use", Q6 consent "unknown or inadequately verifiable");
  - a non-essential purpose (usage analytics, behavioural tracking, experiments, personalisation, marketing messages) runs with personal data or a user/session identifier by default, without an opt-in (Q3);
  - the app imports personal data whose consent is not known (Q6).
- Not exposed when: processing does not rely on consent and there are no non-essential purposes (Q1, Q3); cookies/storage hold only session tokens or functional preferences (Q3 "not absolutely necessary for the service").
- [method] Not exposed when analytics hold only aggregates without any user or session identifier (no personal data, checklist privacy `method`).
- Cases:
  - Operator-side telemetry tied to a session or user id: exposed, because it is a purpose "not absolutely necessary for the service" running by default (Q3).
  - Browser/OS microphone permission as the only consent-like step: exposed when the app treats that one permission as covering several purposes or other persons (Q1); not exposed when the permission gates only the feature the user invoked (Q4).
  - A single opt-in for exactly one purpose: not exposed (Q4 is met for that purpose).

## 3. Mitigation (step 3)
### #1 按目的分别收集同意 (collect consent separately for each purpose)
- Observable in code: yes.
- Counts when the code shows (Q4): separate consent controls or stored flags per purpose (e.g. `recording`, `ai_processing`, `marketing`), each checked in code before its own processing; the person can refuse one and still use the others (Q5).
- Does not count: several checkboxes that must all be ticked to proceed (no separate choice, Q5); a separate choice made by staff rather than by the person whose data is processed (Q1 "inappropriate use", Q6); a single flag that is the bundled consent described in the risk (Q1, Q4).

### #2 非服务必需的用途默认关闭（opt-in） (non-essential purposes off by default, opt-in)
- Observable in code: yes.
- Counts when the code shows (Q3): the control starts unticked/false, the processing (tracking, recording, messaging) does not run until it is set, and the server rejects data without the recorded choice.
- Does not count: a pre-ticked box (Q3); an opt-out offered after processing has started (record as other) (Q3).

[gap] Import of personal data whose provenance and consent are unknown or inadequately verifiable (Q6): no prevention in the category source; candidate supplementary source: the P4 references "Helen Nissenbaum on Post-Consent Privacy" and https://hbr.org/2018/09/stop-thinking-about-consent-it-isnt-possible-and-it-isnt-right.
