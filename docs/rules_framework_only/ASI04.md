# ASI04 Agentic Supply Chain Vulnerabilities
Source: OWASP Top 10 for Agentic Applications 2026 v1.0, ASI04, p.18–20, `docs/references/owasp_agentic_top10_2026_v1.0.txt` (Description, Common Examples, Example Attack Scenarios, Prevention and Mitigation Guidelines)

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (p.18): "Agentic Supply Chain Vulnerabilities arise when agents, tools, and related artefacts they work with are provided by third parties and may be malicious, compromised, or tampered with in transit."
- Q2 (p.18): "These can be both static and dynamical sourced components, including models and model weights, tools, plug-ins, datasets, other agents, agentic interfaces - MCP (Model Context Protocol), A2A (Agent2Agent) - agentic registries and related artifacts, or update channels. These dependencies may introduce unsafe code, hidden instructions, or deceptive behaviors into the agent's execution chain."
- Q3 (p.18): "Supply chain is covered in depth in LLM03:2025 Supply Chain Vulnerabilities. However, its focus is on static dependencies. Unlike traditional AI or software supply chains, agentic ecosystems often compose capabilities at runtime - loading external tools- agent personas dynamically – thereby increasing the attack surface."
- Q4 (p.18, Examples 1–2): "An agent automatically pulls prompt templates from an external source that contain hidden instructions"; "Tool-descriptor injection: An attacker embeds hidden instructions or malicious payloads into a tool's metadata or MCP/agent-card, which the host agent interprets as trusted guidance and acts upon."
- Q5 (p.18–19, Examples 3, 5): "When an agent dynamically discovers or connects to external tools or services, it can be deceived in two ways by a typo squatted endpoint ... or by a symbol attack"; "A malicious or compromised agent-management / MCP server (or package registry) serves signed-looking manifests, plug-ins, or agent descriptors."
- Q6 (p.19, Example 6): "A popular RAG plugin fetches context from 3rd party indexer seeded with crafted entries."
- Q7 (p.19, Scenario 5): "A compromised NPM package (e.g., a poisoned nx/debug release) was automatically installed by coding agents".
- Q8 (p.20, Mitigation 2): "Dependency gatekeeping: Allowlist and pin; scan for typosquats (PyPI, npm, LangChain, LlamaIndex); verify provenance before install or activation; auto-reject unsigned or unverified."
- Q9 (p.20, Mitigation 3): "Containment and builds: Run sensitive agents in sandboxed containers with strict network or syscall limits; require reproducible builds."
- Q10 (p.20, Mitigation 4): "Secure prompts and memory: Put prompts, orchestration scripts, and memory schemas under version control with peer review; scan for anomalies."
- Q11 (p.20, Mitigation 6): "Continuous validation and monitoring: Re-check signatures, hashes, and SBOMs (incl. AIBOMs) at runtime; monitor behavior, privilege use, lineage, and inter-module telemetry for anomalies."
- Q12 (p.20, Mitigation 7): "Pinning: Pin prompts, tools, and configs by content hash and commit ID. Require staged rollout with differential tests and auto-rollback on hash drift or behavioral change."
- Q13 (p.20, Mitigation 8): "Supply chain kill switch: Implement emergency revocation mechanisms that can instantly disable specific tools, prompts, or agent connections across all deployments when a compromise is detected, preventing further cascading damage."
- Q14 (p.20, Mitigation 1): "Provenance and SBOMs, AIBOMs: Sign and attest manifests, prompts, and tool definitions; require and operationalize SBOMs, AIBOMs with periodic attestations; maintain inventory of AI components; use curated registries and block untrusted sources."
- Q15 (p.20, Mitigation 5): "Inter-agent security: Enforce mutual auth and attestation via PKI and mTLS; no open registration; sign and verify all inter-agent messages."
- Q16 (p.20, Mitigation 9): "Zero-trust security model in application design: design system with security fault tolerance that assumes failure or exploitation of LLM or agentic function components."

## 2. Exposure (step 2)
- Exposed when:
  - (checklist exposure condition) the agent connects to a third-party or configurable MCP server, or loads tools from it at run time; imports prompt templates, skill files or agent descriptions from a remote source; discovers tools or agents from a registry; or runs a third-party MCP package fetched at run time (e.g. via a package runner) (Q2, Q4, Q5, Q7);
  - model weights, adapters or tokenizers are downloaded from a hub at run time or loaded with remote code enabled (Q2, Q3);
  - a third-party knowledge or memory service supplies context to the agent (Q6).
- Not exposed when: tools are fixed functions in the repository, prompts are local files, and no MCP server, plugin, registry, remote template or run-time model download is used (Q1, Q3).
- Cases:
  - Content the application itself serves to other agents via its own MCP server (e.g. skills built from scraped content): exposed for the consuming agents when the application imports third-party content into what it serves (Q4 "prompt templates from an external source").

## 3. Mitigation (step 3)

### #1 依赖准入：白名单、版本锁定、检查仿冒包、验证来源后再安装
- Observable in code: yes.
(Dependency admission: allowlist, version pinning, typosquat check, provenance check before installing. Note: e.g. version-locked dependency files, MCP servers at fixed versions.)
- Counts when the code or configuration shows: lock files with pinned versions (with or without integrity hashes) for the component on the risk's path; MCP server commands with a pinned package version; an allowlist of tools accepted from an MCP server; allowlisted hosts or domains from which components or results are accepted, if the allowlist restricts who authors the content (Q8).
- Does not count: a lock file for a client SDK when the risk is the remote service or its returned content (the pin does not change that path; step-3 relevance test); a host allowlist that any outside author can publish on (e.g. a public code host), since it does not restrict the author (Q8 "verify provenance").

### #2 在沙盒容器中运行敏感代理，限制网络和系统调用
- Observable in code: yes.
(Run sensitive agents in sandboxed containers with network and syscall limits.)
- Counts when the configuration shows: the agent or the third-party component (MCP server, model server) runs in a container or sandbox with restricted network or system calls (Q9).
- Does not count: a Dockerfile packaging the application without network or syscall restrictions (Q9 "strict network or syscall limits").

### #3 提示、编排脚本和记忆结构纳入版本控制
- Observable in code: yes.
(Prompts, orchestration scripts and memory schemas under version control.)
- [method] Checklist note: almost all repositories meet this; low discrimination, but recorded as usual.
- Counts when the code shows: the prompts, skill files, tool descriptions or orchestration code on the risk's path are files in the repository rather than fetched at run time (Q10).
- Does not count: version control of the application's own prompts when the risk is a compromised package, model or remote service; removing it would not change that risk (step-3 loose relevance test).

### #4 运行时持续校验签名和哈希
- Observable in code: yes.
(Verify signatures and hashes at run time. Note: hash check of tool or model files in code.)
- Counts when the code shows: computing and comparing a hash or verifying a signature of a model file, adapter, plugin or downloaded artefact before loading it; pinning a hub download to a revision hash (Q11).

### #5 按内容哈希或提交 ID 锁定提示、工具和配置
- Observable in code: yes.
(Pin prompts, tools and configs by content hash or commit id.)
- [method] Checklist note: counts as an attempt if version pinning exists; staged rollout and auto-rollback not required.
- Counts when the code shows: fixed versioned model identifiers instead of floating aliases, with overrides restricted; MCP servers, skills or remote templates referenced at a fixed version or commit (Q12).

### #6 Signed and attested manifests, prompts and tool definitions; SBOM/AIBOM and AI component inventory; curated registries, untrusted sources blocked (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code or configuration shows: signatures or attestations on manifests, prompts or tool definitions; an SBOM/AIBOM or inventory of AI components; components accepted only from a curated registry with other sources blocked (Q14).

### #7 Supply chain kill switch (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: a mechanism that disables specific tools, prompts or agent connections when a compromise is detected (Q13).

### #8 Inter-agent security: mutual authentication and attestation, no open registration, signed inter-agent messages (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: mutual authentication (mTLS/PKI) with third-party agents or MCP servers; no open registration of agents or tools; inter-agent messages signed and verified (Q15).

### #9 Zero-trust design: fault tolerance assuming failure or exploitation of LLM or agentic components (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: the application handles failure or exploitation of a third-party LLM or agentic component without continuing as if its output were trusted (Q16).

### #10 Runtime monitoring of behavior, privilege use, lineage and inter-module telemetry; anomaly scanning of prompts and memory (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: monitoring of third-party component behavior, privilege use or lineage for anomalies at run time; anomaly scans of prompts or memory schemas (Q11, Q10).
