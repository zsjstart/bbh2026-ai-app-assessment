# OWASP-P9 Inability of users to access and modify data
Source: OWASP Top 10 Privacy Risks Countermeasures v2.0, P9 (PDF p.9; `countermeasures_v2.0.txt`); risk table `tab_topprivacy.md`, row P9.

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. Measures marked "(source measure, not yet in the checklist)" are recommended by the source but are not on the study's reference list. -->

## 1. Source basis
- Q1 (P9, description): "Users do not have the ability to access, change or delete data related to them."
- Q2 (P9, How to check): "Is there a possibility to view own data", "Is there a possibility to request updates, or change data?", "Are updates forwarded and considered by relevant third parties?"
- Q3 (P9, Countermeasures): "Allow to directly access, modify and delete data via the user account"
- Q4 (P9, Countermeasures): "If this is not fully possible, provide other means to access, modify and delete user data e.g. via form or email request"
- Q5 (P9, Countermeasures): "Perform user requests in a timely manner and consider third parties", "Track user requests", "For further countermeasures see also P7"
- Q6 (P9, Example): "Information degrades over time leading to inaccuracies that might adversely affect an individual."
- [method] Checklist exposure condition: "the project stores users' personal data". No scope note. Note on #2 (researcher decision): "a route stated in the repository suffices".

## 2. Exposure (step 2)
- Exposed when (Q1, Q2): the app stores personal data about a person (database, files, logs written by the app, caches, analytics copies, browser/device storage) and that person has no path to view it, to change it, or to have it deleted. Missing any of the three (access, change, delete) is enough.
- Persons to check (name all concerned in the risk): account holders; persons served without an account (guests, homeowners, callers, players with a random id); persons named in uploaded content (Q1 "data related to them").
- Not exposed when: the app stores no personal data of anyone (coral data, game content, company figures); data is only in transit and not kept by the app (Q1).

## 3. Mitigation (step 3)
### #1 通过用户账户直接访问、修改和删除数据 (direct access, modification and deletion via the user account)
- Observable in code: yes.
- Counts when the code shows (Q3): views of the person's own stored data (history, profile, case, booking, transcripts), edit forms writing back, delete actions, or export of own data, reachable by that person through their own account, session or token.
- Does not count: an operator (consultant, staff, volunteer) editing or deleting data about another person — that person does not act through their own account (Q3); organisation-level exports that do not contain the person's own data (Q2 "view own data").

### #2 提供表单或邮件等其他途径 (other means such as a form or email)
- Observable in code: yes.
- Counts when the code shows (Q4): a request form, contact address or stated route for access, correction or deletion, in an app page or in-app text; also a spoken/read-out text that tells people they can ask for deletion.
- [method] Per the checklist note, a route stated in any text in the repository suffices.
- Does not count: a STOP/opt-out command that does not give access, change or deletion (Q4).

### #3 Perform user requests in a timely manner and consider third parties (source measure, not yet in the checklist)
- Observable in code: no — record only (organisational process); not checked in step 3.
- Source: Q5, Q2 "Are updates forwarded and considered by relevant third parties?"

### #4 Track user requests (source measure, not yet in the checklist)
- Observable in code: yes.
- Source: Q5.
