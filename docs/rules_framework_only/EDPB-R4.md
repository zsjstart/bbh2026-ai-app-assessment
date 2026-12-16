# EDPB-R4 Unlawful processing of special categories of personal data and data relating to criminal convictions and offences in training data
Source: EDPB Support Pool of Experts, AI Privacy Risks & Mitigations – LLMs (2025), §4 risk table row 4 (p.52); §6 mitigation table row 4 (p.70). GDPR Art. 9(1), 9(2), 10.

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (§4, p.52): "Training datasets include sensitive data, such as health or criminal records, without meeting GDPR exceptions for lawful processing."
- Q2 (§4, p.52, example): "Medical records scraped from unsecured online sources are used to train a healthcare chatbot without applying GDPR compliant safeguards."
- Q3 (§6, p.70): "Given the challenges of case-by-case assessment in large-scale web scraping, implement safeguards such as filtering to exclude data falling under Article 9(1) GDPR both during and immediately after data collection."
- Q4 (§6, p.70): "When relying on Article 9(2)(e), confirm that the data subject explicitly and intentionally made the data publicly accessible through a clear affirmative action. The mere fact that personal data is publicly accessible does not imply that the data subject has manifestly made such data public".
- Q5 (GDPR Art. 9(1)): "Processing of personal data revealing racial or ethnic origin, political opinions, religious or philosophical beliefs, or trade union membership, and the processing of genetic data, biometric data for the purpose of uniquely identifying a natural person, data concerning health or data concerning a natural person's sex life or sexual orientation shall be prohibited."
- Q6 (§6, p.70): "For the lawful processing of special categories of personal data, ensure that an exception under Article 9(2) GDPR applies".
- Q7 (§6, p.70): "Maintain robust documentation and proof of these measures to comply with accountability requirements under Articles 5(2) and 24 GDPR."
- [method] Checklist catalogue selection (researcher decision): "EDPB-R2..R4 only expose projects that train, fine-tune or distil models".

## 2. Exposure (step 2)
- Exposed when: the application's code trains, fine-tunes or distils a model on data that may contain special-category data (Q5) or criminal-offence data, e.g. health messages, medical records, biometric data (voice or face used for identification), stored or scraped by the application (Q1, Q2).
- Not exposed when: the application only calls existing models, even if special-category data is in prompts ([method] checklist exposure condition; Q1 concerns training datasets).
- Cases:
  - [method] Training in an out-of-scope part -> not applicable, "depends on <part>, which is out of scope" (step-2 rule 7).
  - Training data that is public on the web (Q4) -> exposed; public availability does not remove the exposure.
  - Training on data with no person reference (e.g. product images) -> not exposed (Q1 requires sensitive personal data).

## 3. Mitigation (step 3)
### #1 在数据收集期间及之后过滤掉第 9(1) 条所列的特殊类别数据 (filter out Art. 9(1) special-category data during and after collection)
- Observable in code: yes.
- Counts when the code shows: a filter in the collection or training-data pipeline that detects and drops or removes records or passages with special-category content (health, biometric, religion, etc.) before training (Q3, Q5).

### #2 Ensure an Art. 9(2) exception applies; for Art. 9(2)(e), confirm the data subject manifestly made the data public (source measure, not yet in the checklist)
- Observable in code: no — record only (study decision or source: not a code measure (see [method] line)); not checked in step 3.
- Legal assessment; the source names no code form (Q4, Q6).

### #3 Documentation and proof of the measures (Art. 5(2), 24 GDPR) (source measure, not yet in the checklist)
- Observable in code: no — record only (documentation); not checked in step 3.
- [method] Documentation is recorded under `explicit_consideration`, not as a measure (step-3 rule 4) (Q7).

- [gap] Data relating to criminal convictions and offences (Art. 10 GDPR, named in Q1): no prevention in the category source (the filtering measure names only Article 9(1) data); candidate supplementary source: EDPB Opinion 28/2024 on certain data protection aspects related to the processing of personal data in the context of AI models.
