# EDPB-R3 Unlawful processing of personal data in training sets
Source: EDPB Support Pool of Experts, AI Privacy Risks & Mitigations – LLMs (2025), §4 risk table row 3 (p.52); §6 mitigation table row 3 (p.69). GDPR Art. 5(1)(a), 6(1), 7, 5(1)(c).

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (§4, p.52): "Personal data is included in training datasets without proper legal basis, safeguards, or user consent."
- Q2 (§4, p.52, example): "An e-commerce platform uses customer purchase histories to train an LLM without informing customers or obtaining their consent."
- Q3 (§6, p.69): "Document all training data sources (e.g., book databases, websites) to ensure accountability under Art. 5(2) GDPR."
- Q4 (§6, p.69): "Exclude content from publications that may contain personal data posing risks to individuals or groups, such as those vulnerable to abuse, prejudice, or harm."
- Q5 (§6, p.69): "Remove unnecessary personal data (e.g., credit card numbers, email addresses, names) from the training dataset."
- Q6 (§6, p.69): "Implement an opt-out list managed by the controller, enabling data subjects to object to the collection of their data from specific websites or platforms by providing identifying information before data collection begins."
- Q7 (§6, p.69): "Check training data for statistical distortions or biases and make necessary adjustments."
- Q8 (§6, p.69): "Exclude training data that includes unauthorized content, such as fake news, hate speech, or conspiracy theories."
- Q9 (§6, p.69): "Employ methodological choices that significantly reduce or eliminate identifiability, such as using regularization methods to enhance model generalization and minimize overfitting." / "Implement robust privacy-preserving techniques, such as differential privacy."
- Q10 (§6, p.69): "When using web scraping as a method to collect data, ensure compliance with Article 6(1)(f) GDPR by conducting a thorough legal assessment." / "Involve the DPO in the balancing test, where applicable." / "For web scraping, assess whether the exemption under Article 14(5)(b) applies, ensuring all criteria are met to justify not informing each data subject individually."
- Q11 (§6, p.69, Transparency): "Provide public and easily accessible information that goes beyond GDPR requirements under Articles 13 and 14, including details about collection criteria and datasets used, with special consideration for protecting children and vulnerable individuals." / "Use innovative approaches to inform data subjects, such as media campaigns, email notifications, graphic visualizations, FAQs, transparency labels, model cards, and voluntary annual transparency reports."
- [method] Checklist catalogue selection (researcher decision): "EDPB-R2..R4 only expose projects that train, fine-tune or distil models".

## 2. Exposure (step 2)
- Exposed when: the application's code (inside the architecture) trains, fine-tunes or distils a model on data that may contain personal data: stored user inputs, purchase or usage histories, conversation logs, scraped web content (Q1, Q2).
- Not exposed when: the application only calls existing models ([method] checklist exposure condition; Q1 concerns training datasets).
- Cases:
  - [method] Training code or training data lies in a part listed as out of scope (e.g. `training/`, `distil/`) and the application only loads the result -> not applicable, "depends on <part>, which is out of scope" (step-2 rule 7).
  - User corrections stored and reused as prompt data, not as a training set -> not exposed (Q1 concerns training datasets).
  - A scraper in the application that collects data only for retrieval at run time, not for training -> not exposed under R3 (Q1).

## 3. Mitigation (step 3)
### #1 记录训练数据来源（如数据集说明、数据卡、模型卡） (record the training data sources, e.g. dataset description, data card, model card)
- Observable in code: no — record only (documentation); not checked in step 3.
- Counts when the code shows: a record of the training data sources kept with the training pipeline (Q3).
- [method] Does not count: a README or separate documentation describing the data (step-3 rule 4: documentation is recorded under `explicit_consideration`, not as a measure).
### #2 排除可能对个人造成风险的含个人数据内容 (exclude content with personal data that may pose risks to individuals)
- Observable in code: yes.
- Counts when the code shows: a filter in the training data pipeline that drops records or sources by content type or origin that may contain such personal data (Q4).
- Does not count: filters for quality, toxicity or format that do not target personal data (Q4: "content ... that may contain personal data").
### #3 从训练数据中删除不必要的个人数据（信用卡号、邮箱、姓名等） (remove unnecessary personal data such as card numbers, emails, names from training data)
- Observable in code: yes.
- Counts when the code shows: removal or replacement of identifiers (fields or detected patterns) in each training record before training (Q5).
- Does not count: removal applied only at inference time, not to the training set (Q5: "from the training dataset").
### #4 提供数据收集的退出名单 (provide an opt-out list for data collection) - applies to projects that scrape or collect data
- Observable in code: yes.
- Counts when the code shows: a list of persons, sites or accounts checked before collection, with collection skipped for listed entries (Q6).
- Does not count: an opt-out applied after the data is already in the training set (Q6 says "before data collection begins"; record as other).
### #5 Check training data for statistical distortions or biases (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: a bias or distortion check of the training data with adjustments in the training pipeline (Q7).
### #6 Exclude training data with unauthorized content (fake news, hate speech, conspiracy theories) (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: a filter in the training data pipeline that drops such content (Q8).
### #7 Regularisation and privacy-preserving techniques such as differential privacy (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: regularisation chosen to reduce overfitting, or differential privacy in the training pipeline (Q9).
### #8 Legal assessment for web scraping (Art. 6(1)(f), DPO involvement, Art. 14(5)(b)) (source measure, not yet in the checklist) - scraping projects
- Observable in code: no — record only (study decision or source: not a code measure (see [method] line)); not checked in step 3.
- Organisational; the source names no code form (Q10).
### #9 Public transparency information on collection criteria and datasets (source measure, not yet in the checklist)
- Observable in code: no — record only (documentation); not checked in step 3.
- Counts when the code shows: published information on collection criteria and datasets used, e.g. transparency labels or model cards shipped with the application (Q11).
- [method] Documentation is recorded under `explicit_consideration`, not as a measure (step-3 rule 4).
