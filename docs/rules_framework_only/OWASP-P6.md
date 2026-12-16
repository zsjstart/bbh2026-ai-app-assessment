# OWASP-P6 Insufficient Deletion of Personal Data
Source: OWASP Top 10 Privacy Risks Countermeasures v2.0, P6 (PDF p.6; `countermeasures_v2.0.txt`); risk table `tab_topprivacy.md`, row P6.

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. Measures marked "(source measure, not yet in the checklist)" are recommended by the source but are not on the study's reference list. -->

## 1. Source basis
- Q1 (P6, description): "Failure to effectively and / or timeously delete personal data after termination of the specified purpose or upon request."
- Q2 (P6, Countermeasures): "Personal data has to be deleted after termination of the specified purpose and after an appropriate time frame (e.g. one month)."
- Q3 (P6, Countermeasures): "Personal data has to be deleted on rightful user request."
- Q4 (P6, Countermeasures): "Secure locking (with very limited access to the data) might be an option if deletion is not possible due to technical restrictions."
- Q5 (P6, Countermeasures): "Real deletion is preferable though and minimizes the risk."
- Q6 (P6, Countermeasures): "Any data in backups, other copies or shared with third parties has to be considered."
- Q7 (P6, Countermeasures): "Deletion of user profiles after longer periods of inactivity."
- Q8 (P6, Countermeasures): "Evidence should be collected to verify the deletion as per policy." / "Deploy systems with good privacy practices, in this case minimization."
- Q9 (P6, Example): "Customer data is deleted automatically after a certain period of inactivity (Hotmail removes user profiles in case they are not used for one year) or after termination of contract (it is not required by law to keep all customer information for accounting or other purposes)."
- Q10 (P6, Countermeasures): "Establish a data deletion concept. Data retention, archival and deletion policies and processes have to be implemented and documented."
- Q11 (P6, Countermeasures): "Exceptions are possible in case of retention required by law. Access should be very limited and protocolled for this case."
- Q12 (P6, Countermeasures): "For cloud services also consider degaussing / cryptographic wiping of archived and backed-up data."
- [method] Checklist exposure condition: "the project stores users' personal data". No scope note.

## 2. Exposure (step 2)
- Exposed when (Q1, Q6): the app writes personal data to a persistent store (database, files, upload directory, append-only log, LLM/response cache, browser IndexedDB/localStorage, device files, external analytics database, bucket) and no deletion is tied to the end of its purpose or to a request; or deletion of the main record leaves copies (caches, analytics rows, exports, logs) in place (Q6).
- Also exposed when in-memory data of a long-running server is kept beyond its purpose with no removal other than restart or count-based eviction (Q1 "timeously").
- Not exposed when: the app stores no personal data (artwork, game state, model files); personal data exists only for one request or for the user's open session and is discarded at its end (Q1, Q2).
- Cases:
  - Data of persons who are not app users (guests, homeowners, callers) collected at run time: exposed; Q1 speaks of "personal data", and these persons' data is stored by the app.
  - Soft delete (row flagged `deleted=1`, still stored): the data remains, so exposed for the remaining copy (Q5 "Real deletion is preferable").
  - Copies already sent to providers (LLM, speech): Q6 says data "shared with third parties has to be considered"; record as part of the path.

## 3. Mitigation (step 3)
### #1 目的结束后在适当期限内删除（如自动过期删除） (deletion within an appropriate period after the purpose ends, e.g. automatic expiry)
- Observable in code: yes.
- Counts when the code shows (Q2, Q9): TTL on a table or key, scheduled or startup purge older than N days, deletion of input files after processing finishes, removal of entries when a case/visit/stay closes, expiry of share records.
- Does not count: clean-up of data that is not the risk's data (e.g. expired sessions when the risk is about visit records) (Q2); truncation of values (minimisation, record as other) (Q2 "deleted").

### #2 按用户请求删除 (deletion on user request)
- Observable in code: yes.
- Counts when the code shows (Q3): a delete action reachable from the UI or an API route used by the UI, which removes the stored data (visit, history entry, recording, profile item).
- Does not count: database policies or routes that no UI or client calls (Q3 "on rightful user request"); a statement that deletion is possible on request without a deletion path in code (Q3, Q5); restricting who may delete (Q3).

### #3 长期不活跃时删除用户资料 (delete user profiles after long inactivity)
- Observable in code: yes.
- Counts when the code shows (Q7, Q9): accounts or profiles with a last-activity timestamp that a job or startup routine deletes after a defined inactivity period.
- Does not count: session expiry alone (Q7 "Deletion of user profiles").

### #4 技术上无法删除时进行安全锁定（严格限制访问） (secure locking with strictly limited access when deletion is technically impossible)
- Observable in code: yes.
- Counts when the code shows (Q4): data that is kept (append-only store, legal hold) is moved to or flagged in a store that only a named restricted role can read, and normal routes and prompts no longer return it.
- Does not count: a soft-delete flag that only hides the item from lists while every role and query path can still read it (Q4 "very limited access").

### #5 Data deletion concept: retention, archival and deletion policies and processes implemented and documented (source measure, not yet in the checklist)
- Observable in code: no — record only (organisational policy); not checked in step 3.
- Source: Q10.

### #6 Evidence collected to verify deletion as per policy (source measure, not yet in the checklist)
- Observable in code: yes.
- Source: Q8.

### #7 Deletion covers data in backups, other copies and data shared with third parties (source measure, not yet in the checklist)
- Observable in code: yes.
- Source: Q6.

### #8 Retention required by law: very limited and protocolled access (source measure, not yet in the checklist)
- Observable in code: yes.
- Source: Q11.

### #9 Degaussing / cryptographic wiping of archived and backed-up data for cloud services (source measure, not yet in the checklist)
- Observable in code: no — record only (operational (backup wiping)); not checked in step 3.
- Source: Q12.

### #10 Minimization (source measure, not yet in the checklist)
- Observable in code: yes.
- Source: Q8 "Deploy systems with good privacy practices, in this case minimization."
