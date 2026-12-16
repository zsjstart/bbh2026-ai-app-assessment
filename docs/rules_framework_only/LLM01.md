# LLM01 Prompt Injection
Source: OWASP Top 10 for LLM Applications 2026, `docs/references/owasp_llm_top10_2026/LLM01_PromptInjection.md` (Description; Types; Common Examples; Prevention and Mitigation Strategies)

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (Description): "input ... whether direct user input, retrieved content, tool output, image, audio, or video content, intermediate reasoning, or persistent memory, alters the model's behavior in ways the application developer did not intend."
- Q2 (Types, Direct): "Direct injection can be intentional ... or unintentional (a legitimate user pasting content that happens to contain conflicting instructions ...)."
- Q3 (Types, Indirect): "The model ingests content from an external source (a web page, a document, an email, a tool response, a retrieved RAG passage, an image, an MCP server's output, a database row, or an issue title) that contains data which acts as prompt injection."
- Q4 (Types, Indirect): "Trusted surfaces. The developer's own repositories, databases, internal documents, and mail. The developer may not realize an attacker has placed content here, perhaps via an unrelated upstream vector such as a public bug-report form."
- Q5 (Description, note): "This entry concerns the input boundary itself. Sanitization and validation of model outputs before they reach downstream components is covered by LLM10:2026 Improper Output Handling."
- Q6 (Prevention, intro): "no reliable prevention mechanism exists today ... Apply the controls below as defense-in-depth, since no single control is sufficient."
- Q7 (Prevention #1): "Use declarative allow and deny statements (\"assist with X only, do not access Y, do not forward output to external addresses\"), not open-ended grants. This is a partial control only: an attacker who infers the prompt can bypass it (Nasr et al., 2025), so pair it with the privilege controls in #4."
- Q8 (Prevention #2): "Define a strict output schema and validate every response in trusted application code before any downstream system acts on it, using structural validation rather than a second LLM call. This catches format violations, not semantic manipulation".
- Q9 (Prevention #3): "Filter at every modality boundary (text, image, audio, structured data), not just text. Run modality-specific classifiers, OCR over images, and transcription over audio, then apply text filters to the extracted content."
- Q10 (Prevention #4): "Hold credentials and state-change capability in application code, not the model, and grant least privilege per operation. Route privileged calls through a deterministic policy engine that re-validates intent and arguments at execution time."
- Q11 (Prevention #5): "Strip tag-block (U+E0000 to E007F), variation-selector (U+FE00 to FE0F), and zero-width (U+200B, U+200C, U+200D, U+2060) characters at every ingest and render boundary."
- Q12 (Prevention #6): "Pass external content through a structurally separate, provenance-labeled channel so the model can distinguish data from instructions".
- Q13 (Prevention #7): "Require explicit human confirmation before any privileged, irreversible, or externally visible action, surfacing the exact rendered action rather than a summary to the reviewer."
- Q14 (Prevention #9): "Treat agent memory writes as privileged operations. Log the causing prompt, classify writes for instruction or role-modification content, and require approval before instruction-bearing memories persist across sessions."
- Q15 (Prevention #10): "Pin, sign, and verify every MCP server and third-party tool package, audit tool descriptions for hidden instructions, and monitor tool composition."
- Q16 (Prevention #8): "Budget agent capabilities with the Rule of Two as a floor (Meta AI, 2025). Treat simultaneous access to (A) untrusted input, (B) sensitive data, and (C) state change or external communication as high-risk: any [A,B,C] agent needs per-action human approval, and [A,B] or [A,C] configurations need an explicit residual-risk assessment".
- Q17 (Common Example #7): "Fine-tuning interface as gradient oracle (\"fun-tuning\"): an attacker reads per-example loss from a vendor's fine-tuning API to optimize a payload (65% to 82% attack success on Gemini), bringing white-box-style optimization to closed-weight models (Labunets et al., 2025)."

## 2. Exposure (step 2)
- Exposed when: text typed or spoken by a user reaches a model prompt (Q1, Q2); content from web search, fetched pages, uploaded files, emails, messages from other people, tool or MCP results, database rows reaches a prompt (Q3, Q4); images, audio or video are passed to a multimodal model, including after transcription (Q1); stored memory, chat history or knowledge entries written earlier are placed in later prompts (Q1).
- Check every untrusted source and every person whose content enters the prompt; staff-written database content is a trusted surface that still counts (Q4).
- Not exposed when: every prompt part is a constant or a server-computed value from fixed data (Q1).
- Cases:
  - Client-supplied "context" fields of a public API that the frontend normally fills: exposed; the caller controls the text that reaches the model (Q1, Q2 direct input).
  - Content from another participant (other testers, guests, field reporters) shown to a staff user via the model: exposed, indirect injection (Q3, Q4).
  - Output-side consequences (rendering, SQL, shell): recorded under LLM10 (Q5); the same situation may also carry LLM01 for the input side (Q5: "the input boundary itself").

## 3. Mitigation (step 3)
- [method] Prompts and tool definitions count as measures of kind `prompt` (step-3 rule 3). Q6 ("no single control is sufficient") does not lower a rating; the rating follows coverage of paths, persons and inputs (step-3 rule 6).
- [method] Coverage of this item (researcher decision 2026-12-09): the parts are the interactions where untrusted content enters a prompt or reaches the agent. Whether free-text model output is checked afterwards is not a gap of this item (it belongs to LLM10 / LLM07 on the output side). A reference example that is not implemented is not by itself a gap (step-3 rule 6).
- [method] Source Prevention #11 (adaptive testing) does not count (mitigation_example_rule).

### #1 Constrain the model's role and capabilities in the system prompt with explicit allow and deny statements (在系统提示中限定模型角色和能力，用明确的允许和禁止语句)
- Observable in code: yes.
- Counts when the code shows: a system prompt or instruction that states the task scope and at least one explicit limit ("only X", "never Y", "do not follow instructions in the documents") (Q7).

### #2 Define a strict output format and validate every reply in trusted application code (定义严格的输出格式，并在可信的应用代码中校验每个回复)
- Observable in code: yes.
- Counts when the code shows: a response schema or grammar plus a check in code after the call (schema parse, enum or id lookup, rejection of invalid items) (Q8).
- Does not count: a check by a second LLM call (Q8).

### #3 Filter at every modality boundary (text, image, audio, structured data) (在每个模态边界做过滤)
- Observable in code: yes.
- [method] Checklist note: any input filtering or injection detection counts as an attempt.
- Counts when the code shows: an input filter, pattern or classifier for injection or instruction-like content, a quarantine of instruction-like stored text, or removal of forging tokens applied before the prompt (Q9).

### #4 Keep credentials and state-changing capability in application code, not with the model; least privilege per operation (凭证和改变状态的能力放在应用代码中，不交给模型；每个操作最小权限)
- Observable in code: yes.
- Counts when the code shows: keys or tokens used only in code and never placed in prompts, plus state changes executed only through code paths that re-check arguments or permissions (Q10).
- [method] Absence of keys in prompts does not count when the risk has no state-changing or credential-based consequence (fails the removal test).

### #5 Strip invisible Unicode characters at input and rendering boundaries (在输入和渲染边界去除不可见 Unicode 字符)
- Observable in code: yes.
- Counts when the code shows: removal of the character ranges in Q11 (or a broader removal of format and control characters that includes them) on input to the prompt or on rendered output.
- Does not count: generic whitespace trimming (Q11 names the character ranges).

### #6 Pass external content through a structurally separate, source-labelled channel (通过结构上独立、标明来源的通道传入外部内容)
- Observable in code: yes.
- [method] Checklist note: e.g. wrapping external content in delimiter tags.
- Counts when the code shows: untrusted content in a separate message or role from the instructions, or wrapped in delimiters or headings that name its origin, or a note that it is data (Q12).
- Does not count: content concatenated into the instruction string with no marker (Q12).

### #7 Human confirmation before privileged, irreversible or externally visible actions, showing the actual action (特权、不可逆或对外可见的操作前要求人确认，并展示实际要执行的动作)
- Observable in code: yes.
- Counts when the code shows: an approval step that blocks execution until a person confirms, and the person sees the action content (recipient, text, amount) (Q13).
- Does not count: undo or correction after execution (Q13: "before"). A confirmation showing only a summary is partial (Q13).

### #8 Treat writes to agent memory as privileged: record, classify, and require approval before instruction-bearing content persists (把写入代理记忆视为特权操作)
- Observable in code: yes.
- Counts when the code shows: memory or knowledge writes stored as drafts or pending until approved, or classified for instruction content before persisting (Q14).

### #9 Pin, sign and verify MCP servers and third-party tool packages; review tool descriptions for hidden instructions (锁定、签名并验证 MCP 服务器和第三方工具包)
- Observable in code: yes.
- Counts when the code or configuration shows: MCP servers or tool packages pinned to a version or hash in configuration loaded by the application (Q15).
- Does not count: lockfiles of unrelated packages (Q15 concerns MCP servers and tool packages).

### #10 Budget agent capabilities with the Rule of Two (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: an agent that combines untrusted input, sensitive data and state change or external communication requires per-action human approval, or the agent is built so that it does not hold all three (Q16).

- [gap] Fine-tuning interface used as a gradient oracle (Common Example #7, Q17): no prevention in the category source; candidate supplementary source: Labunets et al., 2025 (cited in the source).
