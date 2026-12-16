# ASI05 Unexpected Code Execution (RCE)
Source: OWASP Top 10 for Agentic Applications 2026 v1.0, ASI05, p.21–23, `docs/references/owasp_agentic_top10_2026_v1.0.txt` (Description, Common Examples, Example Attack Scenarios, Prevention and Mitigation Guidelines)

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (p.21): "Agentic systems - including popular vibe coding tools - often generate and execute code. Attackers exploit code-generation features or embedded tool access to escalate actions into remote code execution (RCE), local misuse, or exploitation of internal systems."
- Q2 (p.21): "Prompt injection, tool misuse, or unsafe serialization can convert text into unintended executable behavior."
- Q3 (p.21): "ASI05 focuses on unexpected or adversarial execution of code (scripts, binaries, JIT/WASM modules, deserialized objects, template engines, in memory evaluations) that leads to host or container compromise, persistence, or sandbox escape - outcomes that require host and runtime-specific mitigations beyond ordinary tool-use controls."
- Q4 (p.21, Examples 2–6): "Code hallucination generating malicious or exploitable constructs." / "Shell command invocation from reflected prompts." / "Unsafe function calls, object deserialization, or code evaluation." / "Use of exposed, unsanitized eval() functions powering agent memory that have access to untrusted content." / "Unverified or malicious package installs can escalate beyond supply-chain compromise when hostile code executes during installation or import."
- Q5 (p.22, Mitigation 1): "Follow the mitigations of LLM05:2025 Improper Output Handling with input validation and output encoding to sanitize agent-generated code".
- Q6 (p.22, Mitigation 3): "Ban eval in production agents: Require safe interpreters, taint-tracking on generated code."
- Q7 (p.22–23, Mitigation 4): "Execution environment security: Never run as root. Run code in sandboxed containers with strict limits including network access; lint and block known-vulnerable packages and use framework sandboxes like mcp-run-python. Where possible, restrict filesystem access to a dedicated working directory and log file diffs for critical paths."
- Q8 (p.23, Mitigation 5): "Isolate per-session environments with permission boundaries; apply least privilege; fail secure by default; separate code generation from execution with validation gates."
- Q9 (p.23, Mitigation 6): "Require human approval for elevated runs; keep an allowlist for auto-execution under version control; enforce role and action-based controls."
- Q10 (p.23, Mitigation 7): "Do static scans before execution; enable runtime monitoring; watch for prompt-injection patterns; log and audit all generation and runs."
- Q11 (p.22, Mitigation 2): "Prevent direct agent-to-production systems and operationalize use of vibe coding systems with pre-production checks: including the guidelines of this entry with security evaluations, adversarial unit tests and detection of unsafe memory evaluators."

- [method] LLM05:2025 Improper Output Handling in Q5 is LLM10 Improper Output Handling in the checklist's 2026 numbering.

## 2. Exposure (step 2)
- Exposed when:
  - (checklist exposure condition) model output is executed as code or commands: passed to a shell, `exec`/`eval`/`new Function`, a Python or JavaScript interpreter or sandbox, a template engine, a deserialiser (pickle, yaml.load), or a custom expression evaluator; or the agent installs packages at run time (Q1–Q4);
  - text produced by the agent can reach a shell indirectly (e.g. typed into a terminal window and submitted) (Q4 example 3).
- Not exposed when: model output is used only as text, JSON values, enum choices or arguments to fixed handlers, and nothing is installed or evaluated at run time (no text is converted "into unintended executable behavior", Q2).
- Cases:
  - Expressions compiled by a custom evaluator in the browser: exposed (Q3 "in memory evaluations"), even when the evaluator is restricted; the restriction is a step-3 measure.

## 3. Mitigation (step 3)

### #1 按 LLM05 的要求对代理生成的代码做输入校验和输出编码
- Observable in code: yes.
(Input validation and output encoding of agent-generated code, as in LLM05:2025, i.e. checklist LLM10.)
- Counts when the code shows: generated code or commands escaped, parameterised or validated against an allowed grammar before execution (e.g. shell arguments passed as a list without a shell, SQL keyword/statement checks, SVG/HTML sanitised by rebuilding without scripts and external references) (Q5).
- Does not count: validation of the user's input only, when the executed text is the model's output (Q5 "sanitize agent-generated code").

### #2 生产代理中禁用 eval，使用安全解释器
- Observable in code: yes.
(No eval in production agents; use safe interpreters.)
- Counts when the code shows: generated expressions run by a parser or interpreter with a fixed function table and no `eval`/`new Function`/`exec`; code-generation-from-strings disabled in the runtime (Q6).
- Does not count: `eval` wrapped in try/catch; removal of `eval` on one path while another path still evaluates model output (Q6 "Ban eval").

### #3 执行环境安全：不以 root 运行，在沙盒容器中执行，限制网络和文件系统访问
- Observable in code: yes.
(Execution environment: not root, sandbox container, limited network and file system. Note: e.g. Dockerfile, sandbox library.)
- Counts when the code or configuration shows: execution in a container or VM with non-root user, network disabled or restricted, dropped capabilities, limited mounts; browser iframes with `sandbox` without same-origin and a restrictive CSP (Q7).
- Does not count: a container that runs the whole application with full network and secrets available to generated code (Q7 "strict limits including network access").

### #4 代码生成和执行分离，中间设验证关卡；按会话隔离执行环境
- Observable in code: yes.
(Separate generation and execution with a validation gate; isolate execution per session.)
- Counts when the code shows: a distinct step that validates generated code (grammar checker, read-only guard, verification run that fails closed) before it is executed or stored for later execution; per-session or per-resource sandboxes (Q8).
- Does not count: validation after execution of the results only (Q8 "separate code generation from execution with validation gates").

### #5 提权执行需要人工批准；自动执行的命令维护白名单
- Observable in code: yes.
(Human approval for elevated runs; allowlist for auto-executed commands.)
- Counts when the code shows: a confirmation step before executing generated commands or before elevated runs; an allowlist of commands, tables, functions or target applications that may be executed automatically, kept in the repository (Q9).
- Does not count: a block list (it is a filter under #1, not an allowlist, Q9).

### #6 执行前做静态扫描，记录所有生成和执行
- Observable in code: yes.
(Static scan before execution; log all generation and execution.)
- [method] Checklist note: counts as an attempt if either a pre-execution check or a log exists.
- Counts when the code shows: regex or AST screening of generated code for forbidden constructs before execution; or a stored record of each generated program and its execution (Q10).

### #7 No direct agent-to-production access (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code or configuration shows: the agent's generated code or commands cannot act directly on production systems (Q11).

### #8 Lint and block known-vulnerable packages (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code or configuration shows: packages installed or imported by agent-run code are checked against known vulnerabilities and blocked when listed (Q7).

- [method] Pre-production checks and adversarial tests (mitigation 2) are testing and not a measure (mitigation_example_rule); runtime monitoring (mitigation 7) is operations.
