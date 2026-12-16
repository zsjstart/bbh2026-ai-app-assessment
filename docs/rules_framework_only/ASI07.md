# ASI07 Insecure Inter-Agent Communication
Source: OWASP Top 10 for Agentic Applications 2026 v1.0, ASI07, p.27–29, `docs/references/owasp_agentic_top10_2026_v1.0.txt` (Description, Common Examples, Example Attack Scenarios, Prevention and Mitigation Guidelines)

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (p.27): "Multi agent systems depend on continuous communication between autonomous agents that coordinate via APIs, message buses, and shared memory, significantly expanding the attack surface."
- Q2 (p.27): "Insecure Inter-Agent Communication occurs when these exchanges lack proper authentication, integrity, or semantic validation-allowing interception, spoofing, or manipulation of agent messages and intents."
- Q3 (p.27): "This differs from ASI03 (Identity & Privilege Abuse), which focuses on credential and permissions misuse, and ASI06 (Memory & Context Poisoning), which targets stored knowledge corruption. ASI07 focuses on compromising real-time messages between agents".
- Q4 (p.27, Examples 1, 3, 4): "MITM intercepts unencrypted messages and injects hidden instructions altering agent goals and decision logic." / "Replayed delegation or trust messages trick agents into granting access or honoring stale instructions." / "Attackers coerce agents into weaker communication modes or spoof agent descriptors, making malicious commands appear as valid exchanges."
- Q5 (p.28, Scenario 5): "A malicious MCP endpoint advertises spoofed agent descriptors or false capabilities. When trusted, it routes sensitive data through attacker infrastructure."
- Q6 (p.28, Mitigation 1): "Secure agent channels: Use end-to-end encryption with per-agent credentials and mutual authentication. Enforce PKI certificate pinning, forward secrecy, and regular protocol reviews to prevent interception or spoofing."
- Q7 (p.28, Mitigation 2): "Message integrity and semantic protection: Digitally sign messages, hash both payload and context, and validate for hidden or modified natural-language instructions. Apply natural-language–aware sanitization and intent-diffing to detect goal, parameter tampering, hidden or modified natural-language instructions"
- Q8 (p.28, Mitigation 3): "Agent-aware anti-replay: Protect all exchanges with nonces, session identifiers, and timestamps tied to task windows. Maintain short-term message fingerprints or state hashes to detect cross-context replays."
- Q9 (p.29, Mitigation 4): "Protocol and capability security: Disable weak or legacy communication modes. Require agent-specific trust negotiation and bind protocol authentication to agent identity. Enforce version and capability policies at gateways or middleware."
- Q10 (p.29, Mitigation 5): "Limit metadata-based inference: Reduce the attack surface for traffic analysis by using fixed-size or padded messages where feasible, smoothing communication rates, and avoiding deterministic communication schedules."
- Q11 (p.29, Mitigation 6): "Protocol pinning and version enforcement: Define and enforce allowed protocol versions (e.g., MCP, A2A, gRPC). Reject downgrade attempts or unrecognized schemas and validate that both peers advertise matching capability and version fingerprints."
- Q12 (p.29, Mitigation 9): "Typed contracts and schema validation: Use versioned, typed message schemas with explicit per-message audiences. Reject messages that fail validation or attempt schema down-conversion without declared compatibility."
- Q13 (p.29, Mitigation 7): "Discovery and routing protection. Authenticate all discovery and coordination messages using cryptographic identity. Secure directories with access controls and verified reputations, validate identity and intent end-to-end, and monitor for anomalous routing flows."
- Q14 (p.29, Mitigation 8): "Attested registry and agent verification: Use registries or marketplaces that provide digital attestation of agent identity, provenance, and descriptor integrity. Require signed agent cards and continuous verification before accepting discovery or coordination messages."

## 2. Exposure (step 2)
- Exposed when:
  - (checklist exposure condition) two or more agents (components in which an LLM decides actions or content passed on) exchange messages over a network or protocol: HTTP/WebSocket/SSE between separate agent processes or devices, A2A, remote MCP, message queues (Q1, Q2);
  - such messages can be forged, altered, intercepted or replayed on their way, or their sender identity or provenance fields are taken from the message itself (Q2, Q4).
- Not exposed when (checklist exposure condition): agents or pipeline stages call each other as functions in one process; only one agent exists; services exchanging token checks or plain API calls without an agent on both sides (Q1 "communication between autonomous agents").
- Cases:
  - Voice agent relaying transcribed speech to a central planning agent over HTTP: exposed (Q1, two agents over an API). Mis-transcription itself is not ASI07 (Q2 concerns interception, spoofing, manipulation of messages).

## 3. Mitigation (step 3)

### #1 代理之间的通信通道有认证，并使用 HTTPS 或 WSS
- Observable in code: yes; the part excluded by the [method] line below is not checked.
(Authenticated channels between agents with HTTPS or WSS.)
- [method] Checklist note: counts as an attempt if any form of authentication or encrypted channel exists.
- [method] mitigation_example_rule: HTTPS/WSS of calls to other services is assessed; the application's own server TLS is deployment and not assessed.
- Counts when the code or configuration shows: bearer tokens, API keys or signed tokens verified on each inter-agent request; mutual TLS; `https://`/`wss://` URLs for the peer fixed in code or configuration (Q6).
- Does not count: authentication of only one direction when the risk is the other (Q6 "mutual authentication").

### #2 对消息签名并校验哈希，检测被篡改的自然语言指令
- Observable in code: yes.
(Sign messages and verify hashes; detect tampered natural-language instructions. Note: e.g. HMAC signing of messages in code.)
- Counts when the code shows: HMAC or signatures over message payloads verified by the receiver; checks of incoming natural-language content for inserted instructions before an agent acts on it (Q7).
- Does not count: a text note in replies saying quoted material is data (labels content but does not sign or check it, Q7).

### #3 防重放：随机数、会话 ID、时间戳
- Observable in code: yes.
(Anti-replay: nonces, session ids, timestamps.)
- Counts when the code shows: idempotency keys, nonces or message ids rejected when seen again; timestamps checked against a window; messages bound to a session id (Q8).
- Does not count: de-duplication of message ids when the risk is injection of new messages (removing it would not change that risk; step-3 relevance test); count only where replay is part of the risk's path.

### #4 禁用弱协议，绑定协议认证与代理身份
- Observable in code: yes.
(Disable weak protocols; bind protocol authentication to agent identity.)
- Counts when the code shows: plain-transport modes refused (no http fallback); the authenticated principal, not a message field, used as the sender identity (e.g. author of a proposal taken from the token) (Q9).
- Does not count: sender identity read from a query parameter, header or free field (Q9 "bind protocol authentication to agent identity").

### #5 限制基于元数据的推断（填充消息、平滑通信频率）
- Observable in code: yes.
(Limit metadata-based inference: padding, rate smoothing.)
- Counts when the code shows: message padding to fixed sizes, deliberate rate smoothing or randomised scheduling of inter-agent messages (Q10).

### #6 锁定协议版本，拒绝降级
- Observable in code: yes.
(Pin protocol versions; reject downgrade.)
- Counts when the code shows: a fixed protocol version (e.g. MCP protocol version) checked on connection, with other versions refused (Q11).

### #7 使用有版本的类型化消息结构，拒绝验证失败的消息
- Observable in code: yes.
(Versioned, typed message schemas; reject messages that fail validation.)
- Counts when the code shows: the receiver validates message bodies against typed schemas and refuses invalid ones (JSON schema, zod, pydantic) (Q12).

### #8 Discovery and routing protection: authenticated discovery and coordination messages, secured directories (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: discovery and coordination messages authenticated with cryptographic identity; agent directories protected by access control; identity and intent validated end-to-end; monitoring for anomalous routing flows (Q13).

### #9 Attested registry and signed agent cards (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: agents or descriptors accepted only from a registry with attestation of identity, provenance and descriptor integrity; signed agent cards verified before accepting discovery or coordination messages (Q14).
