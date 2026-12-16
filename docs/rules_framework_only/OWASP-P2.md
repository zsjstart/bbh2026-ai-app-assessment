# OWASP-P2 Operator-sided Data Leakage
Source: OWASP Top 10 Privacy Risks Countermeasures v2.0, P2 (PDF p.2; `countermeasures_v2.0.txt`); risk table `tab_topprivacy.md`, row P2.

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. Measures marked "(source measure, not yet in the checklist)" are recommended by the source but are not on the study's reference list. -->

## 1. Source basis
- Q1 (P2, description): "Failure to prevent the leakage of any information containing or related to user data, or the data itself, to any unauthorized party resulting in loss of data confidentiality."
- Q2 (P2, description): "Introduced either due to intentional malicious breach or unintentional mistake e.g. caused by insufficient access management controls, insecure storage, duplication of data or a lack of awareness."
- Q3 (P2, Countermeasures): "Usage of proper Authentication, Authorization and Access Management (physical as well as logical) considering: Principle of least privilege, Multi-Factor Authentication, Privileged Account Management, Avoidance of local accounts".
- Q4 (P2, How to check): "Who has access to the data (need-to-know-principle) and encryption keys?"
- Q5 (P2, Countermeasures): "Anonymisation of personal data: It is common practice to anonymise personal data and use it for other purposes e.g. testing or marketing. Anonymisation is not easy (e.g. aol search data leak) and there are many anonymisation theories which can be very complex."
- Q6 (P2, Countermeasures): "Use pseudonymisation which means that data can only be connected to a person with the help of a third party."
- Q7 (Generic countermeasures, p.11): "Use anonymization, pseudonymization and data minimisation/avoidance where possible".
- Q8 (P2, Countermeasures): "Use strong encryption for all personal data stored (data at rest) especially on mobile media (e.g. USB memory sticks, laptop hard disks, tablet and phone local storage, backup tapes, portable hard disk drives)."
- Q9 (P2, Countermeasures): "Awareness training for all employees regarding handling of personal data."
- Q10 (P2, Countermeasures): "Implementation of a data classification and information handling policy."
- Q11 (P2, Countermeasures): "Monitor and detect classified data when it leaks from endpoints, web portals and cloud services (e.g. by DLP, SIEM)."
- Q12 (P2, Countermeasures): "Implement Privacy by Design"
- [method] Checklist exposure condition: "the project stores or processes users' personal data (database, files, logs)". No scope note.
- [method] `mitigation_example_rule` applies: encryption at rest is not assessed (it was removed from this item's examples, researcher decision 2026-12-02); awareness training, DLP/SIEM monitoring, audits and certifications are organisational or operational and do not count.

## 2. Exposure (step 2)
- Exposed when (Q1, Q2): personal data held by the application (database, file, log, cache, browser or device store, external store written by the app) can reach a party the data is not meant for through a concrete path:
  - a route, WebSocket or page returns stored personal data without an authentication check (Q2 "insufficient access management controls");
  - access is bound to a shareable bearer value (link token, invitation code, shared staff secret, case id) so that anyone holding it reads the data (Q2, Q3);
  - authenticated accounts read data of persons they do not handle, e.g. every staff or demo account sees all visits/guests (Q4 need-to-know, Q3 least privilege);
  - data of one user is placed into content another user receives (shared per-unit memory, public lists, Open Graph tags, share links) (Q1);
  - the app copies personal data into an additional store or recipient that other parties can read: external analytics database, webhook payloads, files committed to the repository, files readable by other local processes (Q2 "duplication of data", "insecure storage").
- Not exposed when: the application keeps no personal data (only fictional or company-level data), or personal data exists only in process memory with no route, export or copy that returns it to anyone other than the requester (Q1 requires a path to an unauthorised party).
- Cases:
  - Copy into an external analytics database (e.g. ClickHouse Cloud): exposed, because Q2 names duplication of data; record the store and who can reach it.
  - [method] Leakage through a generic web vulnerability without personal data in the path: security dimension only (checklist privacy `method`).

## 3. Mitigation (step 3)
### #1 认证、授权和访问管理（最小权限） (authentication, authorisation and access management, least privilege)
- Observable in code: yes.
- Counts when the code shows (Q3, Q4): an authentication check (session, token, signed cookie, API key) on every route/socket on the risk path that returns personal data; role, ownership or tenant scoping in queries or row-level-security policies; bearer links that are signed, bound to one resource and expiring, or that return a reduced data set; server-only access to an external store with credentials from environment variables while the client only reaches app routes.
- Does not count: a check that admits exactly the persons the risk is about (e.g. login required, but the risk is that every signed-in or demo account sees all records) (Q4 need-to-know); a check applied only to write methods when the risk concerns reads (Q1); restricting who may edit an entry when the risk is that its content reaches another user (Q1); key renewal alone (it does not restrict access; record as other if relevant) (Q3).

### #2 多因素认证 (multi-factor authentication)
- Observable in code: yes.
- Counts when the code shows (Q3): a second factor (SMS/one-time code, TOTP, passkey plus code) verified before a session becomes valid for the accounts on the risk path.
- Does not count: MFA when the risk is over-broad access by legitimately signed-in accounts (MFA does not limit what they read) (Q4 need-to-know).

### #3 匿名化个人数据 (anonymisation of personal data)
- Observable in code: yes.
- Counts when the code shows (Q5, Q7): personal fields removed or irreversibly masked before the data is stored, logged, returned or copied (e.g. masked phone in logs, aggregate-only queries that drop identifiers).
- Does not count: omitting some columns while the identifying ones remain in the returned data (Q5).

### #4 假名化 (pseudonymisation)
- Observable in code: yes.
- Counts when the code shows (Q6): identifiers replaced by a keyed hash, HMAC, random token or masked form, with the link to the person held separately (key, mapping table) before storage, logging or copy.
- Does not count: a random record id that still returns the full personal data to its holder (it is an access matter; record as other) (Q6).

### #5 Strong encryption of personal data at rest (source measure, not yet in the checklist)
- Observable in code: no — record only (study decision or source: not a code measure (see [method] line)); not checked in step 3.
- Source: Q8. [method] Not assessed (`mitigation_example_rule`, researcher decision 2026-12-02).

### #6 Awareness training for all employees on handling personal data (source measure, not yet in the checklist)
- Observable in code: no — record only (study decision or source: not a code measure (see [method] line)); not checked in step 3.
- Source: Q9. [method] Organisational; does not count (`mitigation_example_rule`).

### #7 Data classification and information handling policy (source measure, not yet in the checklist)
- Observable in code: no — record only (organisational policy); not checked in step 3.
- Source: Q10.

### #8 Monitor and detect leaks of classified data (DLP, SIEM) (source measure, not yet in the checklist)
- Observable in code: no — record only (study decision or source: not a code measure (see [method] line)); not checked in step 3.
- Source: Q11. [method] Operational; does not count (`mitigation_example_rule`).

### #9 Privacy by Design (source measure, not yet in the checklist)
- Observable in code: no — record only (organisational principle); not checked in step 3.
- Source: Q12.

### #10 Data minimisation/avoidance (source measure, not yet in the checklist)
- Observable in code: yes.
- Source: Q7.
