# LLM06 Unbounded Consumption
Source: OWASP Top 10 for LLM Applications 2026, `docs/references/owasp_llm_top10_2026/LLM06_UnboundedConsumption.md` (Description; Common Examples 1-9; Prevention 1-10)

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (Description): "an LLM application allows excessive and uncontrolled inferences, enabling attackers to disrupt service availability, inflict unsustainable financial costs, or steal intellectual property through model cloning".
- Q2 (Description): "Attackers can trigger disproportionately expensive computation at negligible cost to themselves, whether through crafted prompts, stolen credentials, or manipulated workflows."
- Q3 (Description): "agentic architectures and tool-use protocols (such as MCP) that amplify a single request into cascading downstream operations".
- Q4 (Example 6): "Multimodal models convert images, audio, and video into large numbers of tokens, so a single request can cost substantially more than a comparable text-only request."
- Q5 (Example 8): "Attackers can publish tools that overuse LLM resources by forcing an LLM-based application into recursive or infinite tool-calling loops."
- Q6 (Scenario 8): "An attacker or a benign user maintains an open agentic session ... Per-turn cost climbs as the context grows".
- Q7 (Prevention 1): "Apply rate limiting and user quotas to restrict the number of requests a single source entity can make in a given time period. Move beyond requests per second to enforce limits on tokens-per-minute, tokens-per-day, and estimated cost per request. Use pre-flight token estimation to reject requests before inference begins. This includes validation to ensure inputs do not exceed reasonable size limits."
- Q8 (Prevention 2): "Set non-overridable budget ceilings per API key, user, team, and cloud account. These must be enforcement mechanisms that halt inference when exceeded, rather than alerting thresholds that fast-accumulating workloads can outpace."
- Q9 (Prevention 4): "Restrict the LLM's access to network resources, internal services, and APIs."
- Q10 (Prevention 5): "Design the system to degrade gracefully under heavy load, maintaining partial functionality rather than complete failure."
- Q11 (Prevention 6): "Implement restrictions on the number of queued actions and total actions, while incorporating dynamic scaling and load balancing to handle varying demands".
- Q12 (Prevention 7): "Scan model inputs, particularly visual inputs to LVLMs (large visual language models), for evidence of adversarial perturbations that could cause model resource overconsumption."
- Q13 (Prevention 9): "Enforce step limits, recursion depth limits, time limits, and per-run cost ceilings on all agent executions. Use state hashing to detect recursive loops."
- Q14 (Prevention 10): "Keep serving frameworks updated. Disable unsafe deserialization, restrict special-token passthrough, and enforce authentication on all inference endpoints."
- Q15 (Prevention 3, 8): "Monitor and manage resource allocation dynamically to prevent any single user or request from consuming excessive resources."; "Monitor agent-tool interactions to identify if a particular session appears to be causing a recursive or resource-intensive action without a clear end state."

## 2. Exposure (step 2)
- Exposed when: a person or process outside the operator (public or unauthenticated clients, link holders, message senders, other local processes) can trigger paid or capacity-limited model, speech, image or search calls (Q1, Q2); signed-in users can trigger such calls repeatedly or with large inputs (Q2, Q6); one request fans out into many model or tool calls or an agent loop (Q3, Q5); large media inputs are sent to multimodal models (Q4); a self-hosted inference server is reachable by others (Q14).
- Paths to check: per triggering person or entry point, and per resource (paid quota, local compute) (Q1, Q2).
- Cases:
  - A benign user exhausting a shared quota by normal heavy use: exposed (Q6 "or a benign user").

## 3. Mitigation (step 3)
- [method] Source Prevention 3 (resource allocation management) and 8 (detect resource-intensive tool interactions) (Q15) are monitoring and not on the list; recorded as other if found in code.

### #1 Rate limits and user quotas (per request, token or cost), and input size limits (限流和用户配额，并限制输入大小)
- Observable in code: yes.
- Counts when the code shows: per-client, per-user, per-IP or per-session request or token limits; body size limits; caps on characters, files, media size or duration before the model call; output token caps (Q7).

### #2 Non-overridable spending ceilings (设置不可突破的支出上限)
- Observable in code: yes.
- [method] Checklist note: caps are often set in the provider console; if not in the repository, record "cannot be determined". Absence of a cap in the repository is not listed as a gap in `not_covered`; the rating rests on the other examples.
- Counts when the code shows: a budget counter that stops calls when a cost or unit ceiling is reached (Q8).

### #3 Limit the LLM's access to network, internal services and APIs (限制 LLM 对网络、内部服务和 API 的访问)
- Observable in code: yes.
- Counts when the code shows: the model's tools cannot reach arbitrary URLs or internal services; outbound hosts allow-listed (Q9).

### #4 Graceful degradation under high load, keeping part of the function (高负载时平稳降级，保留部分功能)
- Observable in code: yes.
- Counts when the code shows: fallbacks to rules, templates, cached or smaller-model results when the model is slow, rate-limited or a cap is reached (Q10).
- [method] Does not count (removal test): a fallback after errors that does not reduce the calls a caller can trigger, when the risk is cost; it counts when the risk is availability.

### #5 Limit queued and total operations (限制排队和总操作数量)
- Observable in code: yes.
- Counts when the code shows: caps on concurrent sessions, parallel calls, queue length, stored items, global request counts or total runs (Q11).

### #6 Scan inputs for adversarial perturbations (especially images) (扫描输入中的对抗扰动)
- Observable in code: yes.
- Counts when the code shows: an input check that rejects or alters images or inputs for perturbation (Q12).

### #7 Agent circuit breakers: step, recursion depth, time and per-run cost limits (代理熔断)
- Observable in code: yes.
- Counts when the code shows: maximum tool rounds or model calls per turn or run, timeouts on model calls, retry limits, per-run budgets (Q13).

### #8 Inference service hardening: authentication on self-hosted model servers, no unsafe deserialisation (推理服务加固)
- Observable in code: yes.
- [method] Checklist note: applies to projects that deploy their own model service.
- Counts when the code shows: a token or key check before the self-hosted inference endpoint processes a request; model loading without pickle (Q14).
- A loopback-only binding of the model server is recorded as other (not authentication) (Q14: "enforce authentication").
