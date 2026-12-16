# OWASP-P5 Non-transparent Policies, Terms and Conditions
Source: OWASP Top 10 Privacy Risks Countermeasures v2.0, P5 (PDF p.5; `countermeasures_v2.0.txt`); risk table `tab_topprivacy.md`, row P5.

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. Measures marked "(source measure, not yet in the checklist)" are recommended by the source but are not on the study's reference list. -->

## 1. Source basis
- Q1 (P5, description): "Not providing sufficient information to describe how data is processed, such as its collection, storage, processing and deletion. Failure to make this information easily-accessible and understandable for non-lawyers."
- Q2 (P5, How to check): "Fully describe data processing: Who are you / who is processing the data, Including data transfers, Analysis performed, Retention time, Metadata used, What are the rights"
- Q3 (P5, How to check): "Are privacy rules actively communicated or does the user have to take action"
- Q4 (P5, Countermeasures): "Terms & Conditions (T&Cs) should be specifically for the use and data processing of the website."
- Q5 (P5, Countermeasures): "Keep track of which users consented to which version and any other time at which they may opt in to newer versions."
- Q6 (P5, Countermeasures): "Deploy Do Not Track on the server side."
- Q7 (P5, Countermeasures): "When collecting information it should be clear why it is needed. You should also try to predict whether you will be likely to do other things with it in the future and tell the users if you have such plans."
- Q8 (P5, Countermeasures): "Provide a list of cookies, widgets etc. used with an explanation of the use e.g. sharing data or advertising."
- Q9 (P5, Countermeasures): "Provide an opt-out-button for the users."
- Q10 (P5, How to check): "Include a process for obtaining user consent if the terms, policies or conditions change."
- Q11 (P5, Countermeasures): "They should be easy to understand for non-lawyers and not too long." / "Provide an easily readable summary of the terms and conditions as well as a long version." / "Pictograms can be used for visual aid."
- Q12 (P5, Countermeasures): "Use separate T&Cs for use and data processing."
- Q13 (P5, Countermeasures): "Use release notes to identify change history of T&Cs and policies/notices over time."
- [method] Checklist exposure condition: "the project collects or processes users' personal data". No scope note. Note on #1 (researcher decision): "a privacy policy page or text in the repository suffices".

## 2. Exposure (step 2)
- Exposed when (Q1, Q2): the app collects personal data and a part of its processing (collection, storage, transfer to a provider, analysis, retention, deletion) has no description reachable by the person concerned. Typical paths: voice, photos or text sent to an LLM/speech/SMS provider; storage in databases, caches or analytics copies; browser speech recognition that sends audio to the browser vendor; third-party resources loaded by the page (Q8 "widgets").
- Also exposed when the app gives information that contradicts the processing (e.g. a prompt or UI states "offline" or "not recorded" while data is sent or stored) (Q1 "sufficient information").
- Persons to check (name all concerned in the risk): app users, and persons whose data the app collects without their using it (homeowners recorded on site, callers, contacts, people named in uploads) (Q1, Q3).
- Not exposed when: the app collects no personal data (fictional game content) (Q1).
- Cases:
  - Persons who never see the app (bystanders, recorded third persons): exposed; Q3 asks whether rules are "actively communicated". Information shown only to the app user does not cover them (see section 3).

## 3. Mitigation (step 3)
### #1 提供针对该应用数据处理的隐私政策或条款 (privacy policy or terms specific to the app's data processing)
- Observable in code: yes.
- Counts when the code shows (Q4, Q2): a privacy page, route, component, in-app notice or consent text that describes the app's own data processing.
- [method] Per the checklist note, a privacy policy text in the repository suffices. README sections addressed to developers remain documentation (step-3 rule 4) and are recorded under `explicit_consideration`.
- Does not count: a generic or template policy that names none of the app's processing; text about another product (Q4 "specifically for the use and data processing of the website").

### #2 记录用户同意了哪个版本的条款 (record which version of the terms a user accepted)
- Observable in code: yes.
- Counts when the code shows (Q5, Q10): the accepted terms/policy version or text hash stored with the consent, and a changed version leads to a new acceptance.
- Does not count: version recording when the risk is that the processing is not described at all (it does not change what is told; `counts: false`) (Q1).

### #3 服务器端支持 Do Not Track (server-side Do Not Track support)
- Observable in code: yes.
- Counts when the code shows (Q6): the server or client reads the `DNT` request header and then skips tracking or analytics for that request.
- Does not count: a privacy statement claiming DNT support without code (Q6 "Deploy").

### #4 收集信息时说明为什么需要 (state why data is needed when it is collected)
- Observable in code: yes.
- Counts when the code shows (Q7): text at the point of collection (input label, button tooltip, permission purpose string, spoken greeting, consent sheet) stating why the data is collected.
- Does not count: a label naming only the AI role; status indicators ("listening") (Q7 "why it is needed"); a purpose shown only to the app user when the risk concerns another person (Q3).

### #5 列出所用的 Cookie、小组件并说明用途 (list cookies and widgets used, with their purpose)
- Observable in code: yes.
- Counts when the code shows (Q8): a page or banner listing cookies, local storage keys, embedded widgets or third-party resources with their use.
- Does not count: a cookie banner without the list (Q8).

### #6 提供退出（opt-out）按钮 (provide an opt-out button)
- Observable in code: yes.
- Counts when the code shows (Q9): a user-facing control (toggle, decline/withdraw button, mute, settings switch) that stops the processing path of the risk (e.g. sending audio to the provider, tracking).
- Does not count: operator configuration (environment variables, API key unset) — not a control "for the users" (Q9); a control that ends a conversation but leaves the risk's data flow unchanged (Q9).

### #7 Short text understandable for non-lawyers; readable summary plus long version; pictograms (source measure, not yet in the checklist)
- Observable in code: yes.
- Source: Q11, Q1 "understandable for non-lawyers".

### #8 Separate T&Cs for use and for data processing (source measure, not yet in the checklist)
- Observable in code: yes.
- Source: Q12.

### #9 Release notes of the change history of T&Cs and policies/notices (source measure, not yet in the checklist)
- Observable in code: no — record only (documentation); not checked in step 3.
- Source: Q13.
