# EDPB-R1 Insufficient protection of personal data what eventually can be the cause of a data breach
Source: EDPB Support Pool of Experts, AI Privacy Risks & Mitigations – LLMs (2025), §4 risk table row 1 (p.51–52); §6 mitigation table row 1 (p.67–68); §3 data-flow tables (p.29–30, 39–42). GDPR Art. 32, 5(1)(f), 9.

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (§4): "Safeguards for the protection of personal data are not implemented or are insufficient."
- Q2 (§4, examples): "Sensitive data disclosure in user inputs or during training, inference and output. Unauthorized access, insufficient encryption during data transmission, API misuse, interface vulnerabilities, inadequate anonymization or filtering techniques, third party exposure."
- Q3 (§3, p.29): "If the web interface, application, databases or input tool lacks robust access controls, unauthorized individuals may gain access to user accounts or systems, allowing them to view previously submitted data or queries."
- Q4 (§3, p.31): "Unauthorized access to logs: Logs containing user inputs and outputs could be accessed by unauthorized personnel or exploited in the event of a data breach."
- Q5 (§3, p.31): "Third-party exposure: If the provider relies on external cloud infrastructure or third-party tools for LLM processing, there's an added risk of data exposure through those dependencies."
- Q6 (§3, p.41): "Generated outputs might inadvertently include sensitive or private information."
- Q7 (§6, p.67): "APIs are securely implemented (Use API gateways with rate limiting and monitoring capabilities to control and monitor access)".
- Q8 (§6, p.67): "There is an adequate access control mechanism implemented."
- Q9 (§6, p.67): "There are measures implemented for anonymization and pseudonymization of personal data, or for masking of data or use of synthetic data."
- Q10 (§6, p.67): "A Defense in Depth approach can be implemented by layering multiple risk mitigation measures to prevent single points of failure. This may include model-level protections, network security, user authentication, encryption, PETs, access control and continuous monitoring to detect misuse, bias, or vulnerabilities in real time."
- Q11 (§6, p.67): "To mitigate memorization risk, implement differential privacy techniques to prevent sensitive data encoding and regularly test for data regurgitation. Consider also using smaller models to avoid the memorization effect from overparametrized model."
- Q12 (§6, p.67): "Also access and change logs are established to document access and changes to digitized records."
- Q13 (§6, p.68): "Effective RAG systems require careful model alignment to prevent unauthorized access and sensitive data exposure. Integration with multiple data sources necessitates robust security measures to ensure confidentiality and data integrity, while adhering to data protection principles like necessity and proportionality."
- Q14 (§3, p.42): "Input filters function as gatekeepers, screening data before it reaches the core model. For example, they might block personal data, detect harmful prompts, or sanitize inappropriate language. Output filters ensure that system responses meet privacy, ethical, or contextual requirements before they are shown to users or passed to downstream systems. An output filter might, for instance, remove sensitive content or rephrase a response to align with organizational policies." / filters "can take various forms — including Python scripts, prompt templates, or even other LLMs."
- Q15 (§6, p.67): "Transmission of data are protected with the adequate encryption protocols, data at rest is encrypted."
- Q16 (§6, p.67): "Additional technical and organizational measures (TOMs) are implemented to further enhance security. These measures may include, but are not limited to, ensuring a secure environment through data segregation, backups, regular physical and digital security audits, incident response mechanisms, awareness and training." / (p.68) "Employees and users are trained on security best practices."
- Q17 (§6, p.67): "Also measures for protection and identification of insider threats, measures to mitigate supply chain attacks that could give access to the training data and/or the data storage and encryption keys, measures implemented to prevent risks associated to different LLM security threats such as membership inference, model inversion and poisoning attacks."
- Q18 (§3, p.29): "implement data segregation practices to isolate user data, preventing unauthorized individuals from accessing or compromising multiple accounts or datasets." / "Ensure encryption in transit using robust protocols (e.g., TLS) and encryption at rest for stored data."
- Q19 (§3, p.29–30): "the implementation of secure password practices based on the latest NIST and ENISA recommendations: require a minimum password length of 8 characters, update passwords if they are compromised or forgotten, enforce the use of multifactor authentication (MFA), ensure passwords differ significantly from previous ones, check passwords against blacklists, enforce account lockout policies, monitor failed login attempts, discourage the use of password hints, and store passwords securely using hashing and salting techniques with robust algorithms such as bcrypt, Argon2, or PBKDF2." / (deployers, p.30) "Require secure user authentication to restrict access to the input interface and protect session data."
- Q20 (§3, p.32): "Enforce strong access controls, encrypt log data, and monitor access logs for suspicious activity to prevent breaches."
- Q21 (§3, p.30–31): "Perform regular security testing, apply input validation to prevent attacks, and implement robust session management controls." / (deployers) "if the deployer integrates the provider's API into their own systems, they are additionally responsible for securing the integration, including encryption, monitoring, and safeguarding data in transit. Both provider and deployer should design, develop, deploy and test applications and APIs in accordance with leading industry standards (e.g., OWASP for web applications)".
- Q22 (§3, p.32): "Providers must implement a robust third-party risk management program, adhering to best known frameworks to ensure a secure environment. Key measures include conducting thorough vendor assessments, ensuring compliance with security standards, requiring strong data encryption during transmission and storage, conducting security audits, implementing real-time monitoring and incident response plans tailored to third-party dependencies."

## 2. Exposure (step 2)
- Exposed when:
  - personal data in inputs, prompts, outputs, logs, RAG stores or agent memory is held by the application and reachable through an API, UI, file, WebSocket or database by persons other than those it belongs to or is meant for (Q2 "unauthorized access", Q3, Q4);
  - personal data is written to logs, telemetry or committed files (Q4);
  - personal data is sent to an LLM provider or other third-party service (speech, SMS, search, tracing, geodata) (Q2 "third party exposure", Q5);
  - model output can carry personal data of one person to another (e.g. a shared knowledge base or other guests' records in the context) (Q6);
  - personal data travels to an external service over a channel the code sets to plain HTTP/WS or with certificate validation disabled (Q2 "insufficient encryption during data transmission").
- Not exposed when: the architecture shows no personal data anywhere in the LLM flow (e.g. a game with only fictional content) (Q1: "protection of personal data").
- Cases:
  - Data of persons who are not users (homeowners, employees, bystanders) in the flow -> exposed; Q2 names data in inputs and outputs without restricting it to users.
  - Data stored only on the user's own device -> exposed only when another person or process can reach it (shared device, open local port, LAN mode), per Q3.
  - [method] Encryption at rest and HTTPS of the application's own server -> not assessed (`mitigation_example_rule`), so they create no exposure on their own.

## 3. Mitigation (step 3)
- [method] A measure counts only for the path it acts on (step-3 rule 2 and loose test).
- [method] Record access checks on specific records under #2, not #4; record the same measure under one example only.

### #1 API 安全实现（限流、监控访问） (API security implementation: rate limiting, access monitoring)
- Observable in code: yes.
- Counts when the code shows: a request limit per client, key or session on an endpoint that returns or sends personal data; caps on outbound messages carrying personal data (e.g. SMS per hour); recording of API access for monitoring (Q7, Q20 "monitor access logs").

### #2 适当的访问控制机制 (appropriate access control mechanism)
- Observable in code: yes.
- Counts when the code shows: a check before returning or changing a personal-data record that the caller is allowed to access it (session or token bound to the record, role check, signed short-lived URLs, owner-only file permissions, CORS allow-list restricting cross-origin reads, unguessable ids for single-record fetches) (Q3, Q8); access controls on logs holding personal data (Q4, Q20).

### #3 对个人数据匿名化、假名化或遮蔽，或使用合成数据 (anonymise, pseudonymise or mask personal data, or use synthetic data)
- Observable in code: yes.
- Counts when the code shows: identifiers replaced by pseudonyms, placeholders or masks in data that is stored, logged or sent; synthetic or demo data instead of real data on the path; speaker labels renumbered (Q9).

### #4 纵深防御：模型层防护、用户认证、隐私增强技术、访问控制 (defense in depth: model-level protection, user authentication, PETs, access control) — any one suffices
- Observable in code: yes.
- Counts when the code shows any of: user authentication before the input interface or data views (login, signed cookie, token) (Q10, Q19 "restrict access to the input interface"); a model-level protection (system prompt or tool rule forbidding the model to disclose other persons' data, provider safety settings); a PET (Q10).

### #5 建立访问和变更日志 (access and change logs)
- Observable in code: yes.
- Counts when the code shows: an audit record written when a personal-data record is accessed or changed, with at least the record and the action (Q12).
- Does not count: general request or debug logs without record identity; logs of an unrelated action (Q12: "document access and changes to digitized records").

### #6 RAG：多数据源集成时的访问控制和数据保护 (RAG: access control and data protection when integrating multiple data sources) — RAG projects
- Observable in code: yes.
- Counts when the code shows: retrieval restricted by tenant, user, case or permission before results enter the prompt; personal data excluded or masked in indexed documents (Q13).
- Does not count: retrieval without a filter on who may see the result (Q13: "prevent unauthorized access").

### #7 输入、输出过滤器拦截或去除个人数据 (input and output filters that block or remove personal data)
- Observable in code: yes.
- Counts when the code shows: a step between the data and the model (input) or between model and user/downstream (output) that detects personal data and blocks, removes or replaces it — regex redaction, PII detector, guard model, output leak check; a prompt template that selects only certain record fields for the model (Q14: filters "can take various forms — including Python scripts, prompt templates").
- Does not count: content-safety filters that do not target personal data (Q14: "block personal data", "remove sensitive content").

### #8 差分隐私（防模型记忆） (differential privacy against memorisation) — only projects that train or fine-tune
- Observable in code: yes.
- Counts when the code shows: DP training (e.g. DP-SGD, noise and clipping parameters) in an in-scope training pipeline (Q11). Not applicable otherwise.

### #9 Encryption of data in transmission and at rest (source measure, not yet in the checklist)
- Observable in code: yes, for encryption in transit only (TLS, certificate validation); encryption at rest is not assessed (see [method] line).
- Counts when the code shows: TLS/HTTPS/WSS with certificate validation for personal data sent to external services; encryption of stored personal data or log data (Q15, Q18, Q20 "encrypt log data", Q21 "safeguarding data in transit").
- [method] Encryption at rest and HTTPS of the application's own server are not assessed (`mitigation_example_rule`).

### #10 Additional TOMs: data segregation, backups, security audits, incident response, awareness and training (source measure, not yet in the checklist)
- Observable in code: yes; the part excluded by the [method] line below is not checked.
- Counts when the code shows: user data isolated per user or account so that access to one account does not reach other accounts or datasets (Q16, Q18); backup or incident-response mechanisms in the application (Q16). Audits, awareness and training are organisational (Q16).

### #11 Measures against insider threats, supply-chain attacks, membership inference, model inversion and poisoning (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: a measure that protects training data, data storage or encryption keys against these threats (Q17).

### #12 Regular tests for data regurgitation; smaller models against memorisation (source measure, not yet in the checklist) — only projects that train or fine-tune
- Observable in code: yes.
- Counts when the code shows: regurgitation tests of an in-scope trained model, or choice of a smaller model to avoid memorisation (Q11).

### #13 Secure password practices and secure user authentication (NIST/ENISA) (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: the practices listed in Q19, e.g. minimum password length, MFA, blacklist checks, account lockout, monitoring of failed logins, password hashing with salt (bcrypt, Argon2, PBKDF2) (Q19).

### #14 Secure interface and integration: input validation, session management, development to industry standards (e.g. OWASP) (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: input validation, session management controls and security of the provider-API integration (Q2 "interface vulnerabilities", Q21).

### #15 Third-party risk management (vendor assessments, security standards, encryption, audits, monitoring, incident response for dependencies) (source measure, not yet in the checklist)
- Observable in code: no — record only (organisational (third-party risk management)); not checked in step 3.
- Counts when the code shows: real-time monitoring or incident-response handling of third-party dependencies (Q5, Q22). Vendor assessments and audits are organisational (Q22).
