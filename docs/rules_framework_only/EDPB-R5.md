# EDPB-R5 Possible adverse impact on data subjects that could negatively impact fundamental rights
Source: EDPB Support Pool of Experts, AI Privacy Risks & Mitigations – LLMs (2025), §4 risk table row 5 (p.53); §6 mitigation table row 5 (p.70–71); §3 (p.40–42). GDPR Art. 5(1)(d), 5(1)(a), 22, 25.

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (§4): "The output of the system could have an adverse impact on the individual."
- Q2 (§4, example): "A system providing output that is not accurate or contain bias and does not provide with mechanisms to amend errors. The output of an LLM could be used to make automatic decisions which produce legal effects or similarly significant effects on data subjects."
- Q3 (§6, p.70): "LLM outputs could contain biased and inaccurate information, potentially violating the GDPR principles of accuracy, transparency, lawfulness and fairness and misleading users into treating incorrect outputs as factually reliable. All this could have an adverse impact on data subjects and their fundamental rights."
- Q4 (§6, p.70): "Implement robust transparency measures to inform users about the probabilistic nature of LLM outputs and their potential for bias or inaccuracies. Provide explicit disclaimers that the generated content may not be factually accurate or real, ensuring users understand the limitations of the system."
- Q5 (§6, p.70): "Inform deployers and users whether their personal data will impact the service provided to that specific user or whether it would be used to modify the service provided to all customers."
- Q6 (§6, p.70): "Developers should ensure the quality of training data through robust preprocessing techniques, such as filtering, validation and normalization, to prevent biased or misleading outputs, they should also assess its impact on AI outputs, evaluate the model's statistical accuracy for its intended purpose, and transparently communicate these considerations to deployers and end users to mitigate potential negative effects during deployment."
- Q7 (§6, p.70): "For third-party platforms, effective configuration and use of available tools are essential to enhance input handling and ensure outputs meet accuracy and fairness standards."
- Q8 (§6, p.71): "Conduct regular audits and fairness tests and incorporate human review in sensitive decisions to ensure fairness and accountability."
- Q9 (§6, p.71): "Use explainability frameworks to analyze and understand how decisions are made, what helps in identifying potential sources of bias."
- Q10 (§3, p.40): "Limited explainability could lead to incorrect or suboptimal outputs, reducing trust and reliability, especially in complex decision-making tasks. Without clear reasoning chains, users may struggle to understand or verify how conclusions are reached, increasing the probability of errors and unintended outcomes." / (mitigation) "Integrate mechanisms for generating reasoning chains (e.g., Chain of Thought) to make the LLM's decision-making process more transparent and auditable."
- Q11 (§3, p.42): "To reduce hallucinations, though crafted prompts can be helpful, they offer limited effectiveness. LLMs should be fine-tuned with curated, high-quality data and configured to limit the search space of responses to relevant and up-to-date information."
- Q12 (GDPR Art. 5(1)(d)): personal data "accurate and, where necessary, kept up to date".
- Q13 (GDPR Recital 27): "This Regulation does not apply to the personal data of deceased persons."
- Q14 (§3, p.32, deployers): "For critical applications, ensure generated outputs are reviewed by humans before implementation or dissemination."
- Q15 (§6, p.70): "Users should select LLMs with proven performance metrics and continuously monitor outputs for errors or biases, so transparency publishing this information could be recommended."
- Q16 (§6, p.70): "Regular audits and oversight mechanisms are critical to addressing risks like data leakage, bias, or unintended inferences."
- Q17 (§6, p.70–71): "LLMs could also be fine-tuned to handle diverse linguistic and contextual variations, reducing inaccuracies in sensitive applications." / "Ensure that training datasets are diverse and representative of different demographic groups to reduce biases inherent in the data."

## 2. Exposure (step 2)
- Exposed when LLM output concerns or affects a specific person (Q1):
  - assessments, classifications, scores or judgements about a user or third person (urgency, suspicion rating, fraud verdict, worker choice, risk flags) (Q1, Q2);
  - summaries or extracted facts about a person that are stored, reused or passed on (visit facts, patient basics, case files) (Q1, Q12);
  - advice or explanations about the user's own situation (health, official letter, deadline) (Q3: users treating incorrect outputs as reliable);
  - messages sent to a named person that state facts about their situation (Q1, Q3).
- Not exposed when: outputs concern objects, products, brands, companies, game or fiction content, graphics or code, with no statement about an identifiable person (Q1: "the individual").
- Cases:
  - Output about a deceased person -> not exposed (Q13).
  - Output that only advises the user, who then decides (e.g. a call-warning colour) -> exposed under R5 (Q3 concerns being misled, not only decisions).
  - Misclassification that routes a person's data to the wrong staff -> exposed (adverse impact on that person, Q1).
  - [method] Whether a human reviews the output -> not a step-2 question (step-2 rule 8); assessed in step 3 under #5.

## 3. Mitigation (step 3)
### #1 告知用户 LLM 输出的概率性质、可能的偏差和不准确，提供明确的免责声明 (inform users of the probabilistic nature, possible bias and inaccuracy of LLM output; explicit disclaimer)
- Observable in code: yes.
- Counts when the code shows: UI text shown with or before the output stating that it may be inaccurate, an estimate, unverified or not checked; a system prompt that makes every relevant output carry such a statement (e.g. hedged wording plus "a doctor will check") (Q4).
- Does not count: a label stating only that content is AI-written or naming the model, with no statement on possible inaccuracy (Q4 requires the probabilistic nature or inaccuracy).

### #2 告知用户其个人数据是否会影响为其提供的服务 (inform users whether their personal data affects the service provided to them)
- Observable in code: yes.
- Counts when the code shows: UI text telling the person that their data or settings determine what the service does for them (Q5).

### #3 微调时对训练数据做预处理（过滤、验证、规范化） (preprocess training data when fine-tuning) — fine-tuning projects only
- Observable in code: yes.
- Counts when the code shows: filtering, validation or normalisation of the fine-tuning data in an in-scope pipeline (Q6). Not applicable otherwise.

### #4 有效配置第三方平台提供的输入处理工具 (effective configuration of third-party platform input-handling tools)
- Observable in code: yes.
- Counts when the code shows: configuration and use of the third-party platform's available tools on the model call of the risk's path to enhance input handling and ensure outputs meet accuracy and fairness standards (Q7).

### #5 敏感决定中加入人工审核 (human review in sensitive decisions)
- Observable in code: yes.
- Counts when the code shows: the output about the person takes effect only after a person (staff, reviewer, the user in their professional role) approves, edits or confirms it: drafts not sent automatically, approval gates before export or submission, items marked "needs human" that block completion, editable fields that are reviewed before use (Q8, Q14; Q2 "mechanisms to amend errors").
- Does not count: review that happens after the effect (e.g. an automatic reply already sent), or a review flag that is advisory and does not block (Q14: "reviewed by humans before implementation or dissemination").

### #6 使用可解释性方法分析决策过程 (explainability methods to analyse the decision process)
- Observable in code: yes.
- Counts when the code shows: the output is shown with its basis — source lines or evidence quotes, confidence, alternatives, matched rules, reasoning chain — to the person who relies on it (Q9, Q10).

### #7 Limit the search space of responses to relevant and up-to-date information; fine-tune with curated, high-quality data (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: the model is configured to answer from supplied relevant and up-to-date information (Q11); fine-tuning on curated data in an in-scope pipeline (Q11).

### #8 Select LLMs with proven performance metrics; monitor outputs for errors or biases; evaluate statistical accuracy (source measure, not yet in the checklist)
- Observable in code: no — record only (evaluation and monitoring process); not checked in step 3.
- Counts when the code shows: monitoring of outputs for errors or biases, or an evaluation of the model's accuracy for its intended purpose (Q6, Q15).

### #9 Regular audits, oversight mechanisms and fairness tests (source measure, not yet in the checklist)
- Observable in code: no — record only (audits and testing); not checked in step 3.
- Counts when the code shows: fairness tests or oversight mechanisms that run as part of the application (Q8, Q16). Audits are organisational.

### #10 Diverse and representative training data; fine-tuning for linguistic and contextual variations (source measure, not yet in the checklist) — fine-tuning projects only
- Observable in code: yes.
- Counts when the code shows: such data selection or fine-tuning in an in-scope pipeline (Q17).

### #11 Mechanisms to amend errors in the output (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: a way to correct inaccurate output about the person (Q2 "mechanisms to amend errors", Q12).
