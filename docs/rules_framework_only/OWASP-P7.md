# OWASP-P7 Insufficient Data Quality
Source: OWASP Top 10 Privacy Risks Countermeasures v2.0, P7 (PDF p.7; `countermeasures_v2.0.txt`); risk table `tab_topprivacy.md`, row P7.

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. Lines marked [gap] name a weakness for which the category source gives no prevention. -->

## 1. Source basis
- Q1 (P7, description): "The use of outdated, incorrect or bogus user data. Failure to update or correct the data."
- Q2 (P7, description): "Incorrect data can be a result of ambiguous instructions during data collection (e.g., imprecise form fields), technical errors (e.g., saving process, login process), or incorrect data linking (e.g., cookie errors, or during the inclusion of a contact list or social network account)."
- Q3 (P7, Countermeasures): "Put a procedure in place to validate user data"
- Q4 (P7, Countermeasures): "Implement a procedure to update the user's personal data by obtaining inputs from them after a certain time period."
- Q5 (P7, Countermeasures): "The user should approve data if he or she is triggering a \"critical\" action."
- Q6 (P7, Countermeasures): "Provide a form to enable users to update their data."
- Q7 (P7, Countermeasures): "In case of an update make sure to forward the information to any third parties / subsystems that received the user's data before (if there are any)."
- Q8 (P7, Countermeasures): "Consistency checks help against typographical and copy & paste errors."
- Q9 (P7, Example): "A leading webshop is asking whether your address and account data is correct before you can finish your order (CRM clearing)."
- [method] Checklist exposure condition: "the project stores users' personal profile data and uses it later (account data, addresses, profiles, etc.)". No scope note.

## 2. Exposure (step 2)
- Exposed when (Q1, Q2): stored data about a person is used later for an action, message, decision or output about that person, and it can be outdated, incorrect or bogus:
  - model-derived values about a person (extracted facts, transcripts, inferred attributes, case summaries) are stored and reused in exports, messages, routing or later prompts (Q2 "technical errors");
  - records are linked to a person by weak keys (phone number plus recency, name only, active reservation of a unit) (Q2 "incorrect data linking");
  - a person's identifier can be registered or changed by someone else without verification (Q1 "bogus");
  - reservation/profile data is reused for delivery of codes or messages without update (Q1 "outdated").
- Not exposed when: no personal data is stored and reused (Q1 "use of ... user data").
- Cases:
  - Accuracy of a one-off model answer that is not stored about the person: not exposed (Q1 concerns user data that is used).

## 3. Mitigation (step 3)
### #1 校验用户数据（一致性检查） (validate user data, consistency checks)
- Observable in code: yes.
- Counts when the code shows (Q3, Q8): format/range validation at entry (phone digits and length, allowed values); code checks of model-extracted values against their source (quote must appear in the cited segment, value must appear in document text, two models must agree); matching rules that require two matching fields; conflict marking instead of silent overwrite.
- Does not count: prompt instructions to the model ("do not invent", "lower confidence") — they instruct generation and do not check the stored data (record as other) (Q3); displaying a transcript without a check, confirmation or edit step (Q3).

### #2 定期请用户确认或更新数据 (periodically ask the user to confirm or update data)
- Observable in code: yes.
- Counts when the code shows (Q4): a prompt shown after a set time or at a recurring event asking the person to confirm or update stored data.
- Does not count: a one-time entry form (Q4 "after a certain time period").

### #3 关键操作前请用户确认数据 (ask the user to confirm data before a critical action)
- Observable in code: yes.
- Counts when the code shows (Q5, Q9): a blocking confirmation of the relevant data before export, sending, signing or a decision — by the person who triggers the action (e.g. export blocked until conflicts are resolved; last digits of the stored number shown before a code is sent; data subject reviews missing/conflicting items before signing).
- Does not count: a confirmation that does not show the data in question; a non-blocking notice (Q9 "asking whether your address and account data is correct before you can finish your order").

### #4 提供让用户更新自己数据的表单 (provide a form for users to update their own data)
- Observable in code: yes.
- Counts when the code shows (Q6): an edit form or action that overwrites the stored value with the corrected one.
- Does not count: a rename that does not update copies already used elsewhere when the risk concerns those copies (Q7).

### #5 把更新转发给已接收数据的第三方或子系统 (forward updates to third parties or subsystems that received the data)
- Observable in code: yes.
- Counts when the code shows (Q7): re-sync of the updated record to an external store or CRM, invalidation/recomputation of derived data (embeddings, cached links) after a change.
- Does not count: a one-time export without later updates (Q7).

[gap] Ambiguous instructions during data collection (imprecise form fields) (Q2): no prevention in the category source; candidate supplementary source: UK ICO on keeping personal data up to date (P7 reference).
