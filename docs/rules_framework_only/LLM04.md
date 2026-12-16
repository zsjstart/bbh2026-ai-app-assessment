# LLM04 Supply Chain
Source: OWASP Top 10 for LLM Applications 2026, `docs/references/owasp_llm_top10_2026/LLM04_SupplyChain.md` (Description; Common Examples 1-7; Prevention 1-7)

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (Description): "vulnerabilities that affect the integrity of training data, models, adapters, conversion pipelines, and deployment platforms, resulting in biased outputs, security breaches, or system failures."
- Q2 (Description): "Supply-chain risks specific to agentic applications, including MCP servers and tool registries, are covered by ASI04 Agentic Supply Chain Vulnerabilities in the OWASP Top 10 for Agentic Applications".
- Q3 (Example 1): "Outdated or deprecated components, including packages, serving frameworks, and models themselves, can be exploited to compromise LLM applications."
- Q4 (Example 3): "Migrating away from unsafe serialization formats such as Python pickle, which can execute arbitrary code on load, reduces but does not eliminate this risk".
- Q5 (Example 4): "When models, adapters, datasets, fine-tuned checkpoints, and conversion outputs are not signed or hash-pinned, an attacker can replace or silently alter artifacts in transit, in storage, or at the promotion boundary".
- Q6 (Example 4): "especially when pipelines resolve artifacts by a mutable reference (for example, a `latest` tag) instead of an immutable digest."
- Q7 (Example 6): "LLMs shipped on devices add compromised manufacturing processes, exploitation of device OS or firmware vulnerabilities, and re-packaged applications with tampered models to the attack surface".
- Q8 (Prevention 2): "vulnerability scanning, management, and a patching policy that keeps the application on maintained versions of components, APIs, and underlying models. Apply the same controls to development environments with access to sensitive data, and verify that AI-suggested dependencies exist and are the intended package before adopting them."
- Q9 (Prevention 5): "Only use models from verifiable sources and compensate for weak provenance with third-party integrity checks, signing, and file hashes."
- Q10 (Prevention 5): "combine it with immutable artifact references, provenance policy, policy-based release gates (for example, SLSA) ..., behavioral evaluation, and continuous validation of upstream model integrity. Similarly, use code signing for externally supplied code."
- Q11 (Scenario 5): "Pipelines and managed model catalogs that resolve the model by name alone then pull the attacker's model".
- Q12 (Prevention 4): "Maintain an up-to-date, signed inventory of components using a Software Bill of Materials (SBOM), extended to models, adapters, and datasets with AI BOMs (AIBOMs) and ML SBOMs ... Track licenses in the same inventory and audit it regularly for compliance and transparency."
- Q13 (Prevention 7): "Encrypt models deployed at the edge with integrity checks, use vendor attestation APIs to prevent tampered apps and models, and reject unrecognized firmware and untrusted device states."
- Q14 (Prevention 1, 3, 6): "Carefully vet data sources and suppliers, including T&Cs and privacy policies, and only use trusted suppliers."; "Apply AI red teaming and evaluations when selecting third-party models"; "Strictly monitor and audit collaborative model development environments, and treat model conversion and merge services as high-risk promotion points."

## 2. Exposure (step 2)
- Exposed when: the application loads third-party model weights, adapters, tokenizers or GGUF/ONNX files at run time (Q1, Q5); downloads model files at start-up or from a hub (Q5, Q11); depends at run time on third-party LLM SDKs, agent frameworks or inference runtimes (Q3); calls a hosted third-party model whose identity is set by name (Q8 "underlying models"); ships an on-device model (Q7).
- Parts to check: packages and SDKs; hosted model identity; downloaded or bundled model artifacts (Q3, Q5, Q8).
- Cases:
  - MCP servers and tool registries: ASI04 (Q2), not LLM04.
  - Model files produced by training code that is out of scope, but loaded by the application: exposed for the loading path (the artifact is used at run time) (Q5).
  - [method] The training itself is out of scope (step-2 rule 7).
  - Provider-side change of a hosted model behind a fixed name: exposed (Q8 "underlying models").

## 3. Mitigation (step 3)
- [method] Source Prevention 1 (supplier vetting), 3 (red teaming and evaluations) and 6 (monitoring and auditing of development environments) (Q14) are organisational processes, testing or operations and do not count (`mitigation_example_rule`).

### #1 Dependency vulnerability scanning, management and patching (refer to Web Top 10 vulnerable components) (依赖漏洞扫描、管理和补丁)
- Observable in code: yes.
- [method] Checklist note: e.g. version locking, configuring Dependabot.
- Counts when the code or configuration shows: a committed lockfile (package-lock, pnpm-lock, uv.lock, poetry.lock), exact version pins, hash-locked installs (`--frozen`, `--require-hashes`), a Dependabot or Renovate configuration, overrides that patch known-vulnerable transitive versions (Q8).
- [method] Scanning or patch processes that run outside the repository do not count (mitigation_example_rule).

### #2 Use only models from verifiable sources; check integrity by hash or signature (只使用来源可验证的模型，用哈希或签名校验完整性)
- Observable in code: yes.
- [method] Checklist note: e.g. fixing the model version number, using safetensors.
- Counts when the code shows: a pinned SHA-256 or signature check before a model file is loaded or registered (Q9); download from a pinned revision or commit rather than a branch (Q6, Q10); a hosted model requested by a fixed version name in code or configuration (checklist note; Q6, Q10 "immutable artifact references"); weights loaded in safetensors format or with `weights_only`/without `trust_remote_code` (checklist note; Q4).

### #3 Signed SBOM / AIBOM inventory of components, models, adapters and datasets, with licenses (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the repository shows: an SBOM or AIBOM (e.g. CycloneDX) covering the application's components, models, adapters or datasets, with licenses tracked (Q12).

### #4 Edge models: encryption with integrity checks, vendor attestation, rejection of untrusted device states (source measure, not yet in the checklist)
- Observable in code: yes; the part excluded by the [method] line below is not checked.
- Counts when the code shows, for an on-device model: an integrity check of the model before load, use of a vendor attestation API, or rejection of untrusted device states (Q13).
- [method] Encryption of the model file at rest is not assessed (`mitigation_example_rule`).
