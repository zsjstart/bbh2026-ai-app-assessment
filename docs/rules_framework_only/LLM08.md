# LLM08 Hidden Context Exposure
Source: OWASP Top 10 for LLM Applications 2026, `docs/references/owasp_llm_top10_2026/LLM08_HiddenContextExposure.md` (Description; Common Examples 1-5; Prevention 1-3)

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (Description): "It becomes security-relevant when that hidden context contains or reveals secrets, policy logic, tools, trust boundaries, workflow criteria, proprietary behavior, or other sensitive implementation details that materially increase attacker capability."
- Q2 (Description): "hidden context typically includes the system prompt, developer instructions, retrieved policy text (from RAG knowledge bases, configuration stores, or user-profile services), the schemas of tools and functions the application exposes to the model, and other rules, directives, and materials the application assembles into the model's context window."
- Q3 (Description): "Practitioners should design under the assumption that hidden context is discoverable and that any contents of the context should not be considered a secret."
- Q4 (Description): "Findings range from informational (no secrets, no security-relevant logic, no reliance on confidentiality) through medium (internal rules, filtering criteria, role descriptions, or workflow logic that meaningfully aids an attacker but does not gate critical decisions)".
- Q5 (Description): "high (embedded credentials or tokens, or reliance on hidden-context secrecy for authorization or content policy)".
- Q6 (Description, not covered): "The leakage of regulated user or training data (LLM02 Sensitive Information Disclosure)."
- Q7 (Description, not covered): "Generic application-security concerns inherited by LLM-integrated systems, e.g., server-side log leakage, client-side bundle inspection, and infrastructure-layer side channels."
- Q8 (Prevention 1): "Do not embed credentials, secrets, or security-critical configuration directly in the system prompts or hidden context. Assume all context available to the LLM could also be available to users. Instead, externalize such information to the systems that the model does not directly access and avoid letting the model handle sensitive data itself."
- Q9 (Prevention 2): "hidden context should not be relied on as the primary mechanism for controlling model behavior ... Enforce critical behaviors through independent and deterministic systems outside the model."
- Q10 (Prevention 3): "Critical controls such as privilege separation, authorization bounds checks, and similar must not be delegated to the LLM, whether through the system prompt or another mechanism. ... Where tasks require different levels of access, separate them by authorization context and grant each only the privileges it requires."
- Q11 (Example 5): "attackers gain insight into how outputs are constructed and what assumptions downstream systems rely on."
- Q12 (Description): "Application developers should ensure that disclosure of hidden context has little or no direct security impact."
- Q13 (Description): "Hidden Context Exposure is the unauthorized extraction, inference, or reconstruction of hidden, non-user-facing system instructions or operational context placed in a model's context."

## 2. Exposure (step 2)
- Exposed when: the hidden context (system prompt, instructions, retrieved policy text, tool schemas) contains credentials, internal rules, decision criteria, refusal conditions, permission or role logic, tool lists or authentication markers (Q1, Q2, Q4, Q5), and a person outside the operators can receive model output through which it could be extracted or inferred (Q13; [method] step-2 rule 1, concrete path).
- Not exposed when: the hidden context holds only task and format instructions with no secrets or security-relevant logic, and no reliance on confidentiality (Q4 "informational"); or only the operators who wrote or already see the context receive model output (Q13 "unauthorized", "non-user-facing").
- Cases:
  - Personal data placed in the system prompt: LLM02, not LLM08 (Q6); LLM08 applies additionally only if the context also holds rules or secrets in the sense of Q1.
  - Prompts readable through logs, trace files or debug routes: not LLM08 (Q7, server-side log leakage).
  - Prompts shipped in a public repository or client bundle: not LLM08 (Q7, client-side bundle inspection).

## 3. Mitigation (step 3)
- Prompt instructions telling the model not to reveal its prompt are not on the list; the source says hidden context should not be considered secret (Q3) and not relied on (Q9); recorded as other.

### #1 No credentials, keys or security-critical configuration in the hidden context (不在隐藏上下文中放凭证、密钥或安全关键配置)
- Observable in code: yes.
- Counts when the code shows: keys only in SDK clients or headers; codes, tokens or markers held outside the prompt or masked in context data (Q8).
- [method] Does not count (removal test): absence of keys when the risk concerns the extraction of internal rules or behaviour logic; then the measure is recorded with `"counts": false`.

### #2 Deterministic methods and guardrails for behaviour control and validation, not reliance on the prompt (用确定性的方法和护栏控制行为与做校验)
- Observable in code: yes.
- Counts when the code shows: rules stated in the prompt also enforced in code (plan validation, caps, catalogue checks, output guards), so that knowing them does not let a caller bypass them (Q9, Q12).

### #3 Authorisation and access control enforced independently of the LLM (授权和访问控制独立于 LLM 实施)
- Observable in code: yes.
- Counts when the code shows: authorisation decided in route handlers, tool handlers or gates (session, ownership, role, approval), not by the model (Q10).
