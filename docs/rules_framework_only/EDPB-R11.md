# EDPB-R11 Breach of the data minimization principle
Source: EDPB Support Pool of Experts, AI Privacy Risks & Mitigations – LLMs (2025), §4 risk table row 11 (p.54); §6 mitigation table row 11 (p.73); §3 (p.29–30, 39–41). GDPR Art. 5(1)(c), 6, 25.

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (§4): "Extensive processing of personal data for training the model." / (example) "LLMs require substantial amounts of data for training. Similarly, deployers may use datasets to fine-tune the LLM based system for their specific use cases."
- Q2 (§3, p.30, deployers): "Limit the amount of sensitive data and guide users to avoid sharing unnecessary personal information through clear instructions, training and warning."
- Q3 (§3, p.39): "Limit data collection to only what is strictly necessary." / "Anonymize and preprocess input data to remove sensitive elements."
- Q4 (§3, p.40, deployers): "Implement preprocessing pipelines to remove sensitive information before inputs are sent to the provider's system."
- Q5 (§3, p.40): "Configure the integrations to only collect and store necessary input data. Avoid requesting or storing sensitive data unless explicitly required for the task."
- Q6 (§3, p.40): "Function calls may transmit excessive or unnecessary user data to external applications, especially if parameter filtering is not properly implemented."
- Q7 (§3, p.41): "Implement filter parameters in function calls and avoid sending and retaining sensitive intermediate data unnecessarily."
- Q8 (§6): "Regularly review and eliminate unnecessary data collection, automating data deletion when no longer needed."
- Q9 (§6): "Prevent combining data based on individual identifiers unless explicitly required and justified for AI system development."
- Q10 (§6): "Educate users about providing only essential data in inputs and transparently communicate data use practices."
- Q11 (§6): "Exclude data collection from websites that object to web scraping (e.g., using robots.txt or ai.txt files)."
- Q12 (GDPR Art. 5(1)(c)): "adequate, relevant and limited to what is necessary in relation to the purposes for which they are processed".
- Q13 (§6): "Replace identifiable data with anonymized or pseudonymized alternatives immediately after collection."
- Q14 (§6): "Apply Privacy by Design principles at every development stage, integrating data minimization measures."
- Q15 (§6): "Limit collection to freely accessible data manifestly made public by the data subjects."
- Q16 (§6): "Evaluate whether processing personal data is strictly necessary for the intended purpose by exploring less intrusive alternatives, such as the use of synthetic or anonymized data, and ensuring the volume of personal data processed is proportionate to the objective." / (§3, p.40, deployers) "Minimize the use of sensitive data during processing and reasoning."
- Q17 (§3, p.41): "Use anonymization and encryption when transmitting data to external applications."

## 2. Exposure (step 2)
- Exposed when the application collects personal data, or places it in prompts, context, function-call parameters or training data, with a path where more than the task needs can be processed (Q12):
  - fields or records not used by the task in a prompt or context (names for an intent classification, the full profile or whole history on every turn, other persons' data in the context) (Q3, Q4);
  - whole documents, photos, audio or video where only part is needed, including other persons captured (bystanders, people in photos, room audio) (Q3, Q5);
  - free-text user input where users may include unnecessary personal data (Q2, Q10);
  - personal data passed to external tools or services (search, speech, SMS, tracing, analytics) (Q6, Q7);
  - mandatory collection of personal fields the purpose does not use (Q8);
  - combining data across cases or sources by a personal identifier (Q9);
  - scraping or crawling that collects personal data (Q11); training on personal data (Q1).
- Not exposed when: no personal data is collected or placed in the LLM flow (Q12).
- Cases:
  - The user's own question, which the task must process -> exposed only through the possibility of unnecessary personal data in it (Q2); the question itself is necessary.
  - Copies of personal data into analytics where aggregates would serve -> exposed (Q12).
  - [method] Whether a field is "needed" -> decide from the use case (step-2 rule 2); state in `tag_basis` which part is not used by the task.

## 3. Mitigation (step 3)
### #1 审查并去除不必要的数据收集；不再需要时自动删除 (review and remove unnecessary data collection; delete automatically when no longer needed)
- Observable in code: yes.
- Counts when the code shows: capture limited to what is needed (push-to-talk, voice-activity segments, microphone frames dropped while paused); uploads or audio not stored after use; metadata (EXIF/GPS) stripped before storage; data cleared when a call or task ends; optional instead of mandatory fields (Q3, Q5, Q8).

### #2 在发给服务商前用预处理去除或假名化可识别信息 (preprocess to remove or pseudonymise identifying information before sending to the provider)
- Observable in code: yes.
- Counts when the code shows: before the provider call, identifiers are removed, masked or replaced (redaction, placeholders, first name only, contact id instead of email and phone, field selection that leaves out identifying fields, EXIF stripped from images sent) (Q3, Q4).
- Does not count: a model instruction applied after the full data is sent (Q4: "before inputs are sent to the provider's system").

### #3 在函数调用中过滤参数，不把不必要的用户数据传给外部工具 (filter function-call parameters; do not pass unnecessary user data to external tools)
- Observable in code: yes.
- Counts when the code shows: tool or function-call handlers that build the external request from selected fields only, strip identifiers from tool parameters, or limit tool results returned into the context to needed fields (Q6, Q7, Q17).

### #4 除非明确需要，不按个人标识符合并数据 (do not combine data by personal identifiers unless explicitly needed)
- Observable in code: yes.
- Counts when the code shows: events or records linked only by a short-lived session id instead of an account or persistent id; separate cases not merged by person (Q9).

### #5 提示用户在输入中只提供必要的数据 (prompt users to provide only necessary data in inputs)
- Observable in code: yes.
- Counts when the code shows: UI text at the input point that tells users what to provide only, or what to leave out (e.g. "only the object on a plain background", "do not enter names") (Q2, Q10).
- Does not count: a description of accepted content that does not ask users to limit or leave out data (Q10: "providing only essential data").

### #6 爬取数据时遵守 robots.txt、ai.txt (respect robots.txt and ai.txt when scraping) — scraping projects only
- Observable in code: yes.
- Counts when the code shows: a robots.txt or ai.txt check before fetching, with disallowed pages skipped (Q11).

### #7 Replace identifiable data with anonymised or pseudonymised alternatives immediately after collection (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: identifiers replaced at the point of collection, before storage or further processing (Q13).

### #8 Privacy by Design at every development stage, integrating data minimisation measures (source measure, not yet in the checklist)
- Observable in code: no — record only (study decision or source: not a code measure (see [method] line)); not checked in step 3.
- Organisational; shown in code through the minimisation measures above (Q14).

### #9 Limit collection to freely accessible data manifestly made public by the data subjects (source measure, not yet in the checklist) — scraping projects only
- Observable in code: yes.
- Counts when the code shows: collection restricted to such sources (Q15).

### #10 Evaluate necessity and less intrusive alternatives (synthetic or anonymised data); keep the volume of personal data proportionate (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: synthetic or anonymised data used instead of personal data, or the volume of personal data sent or processed bounded to what the objective needs (Q16).
