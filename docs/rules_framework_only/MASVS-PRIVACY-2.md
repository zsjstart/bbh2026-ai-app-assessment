# MASVS-PRIVACY-2 The app prevents identification of the user.
Source: OWASP MASVS v2.1.0, MASVS-PRIVACY-2, `docs/references/owasp_masvs_v2.1.0_privacy/MASVS-PRIVACY-2.md` (Control, Description); group introduction `12-MASVS-PRIVACY.md`.

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (MASVS-PRIVACY-2, Description): "Protecting user identity is crucial. This control emphasizes the use of unlinkability techniques like data abstraction, anonymization and pseudonymization to prevent user identification and tracking."
- Q2 (MASVS-PRIVACY-2, Description): "Another key aspect addressed by this control is to establish technical barriers when employing complex 'fingerprint-like' signals (e.g. device IDs, IP addresses, behavioral patterns) for specific purposes."
- Q3 (MASVS-PRIVACY-2, Description): "For instance, a fingerprint used for fraud detection should be isolated and not repurposed for audience measurement in an analytics SDK. This ensures that each data stream serves its intended function without risking user privacy."
- Q4 (12-MASVS-PRIVACY): "We focus on the app itself, looking at what can be tested using information that's publicly available or found within the app through methods like static or dynamic analysis."
- Q5 (12-MASVS-PRIVACY, Note): "Validating what happens to the data on remote endpoints is challenging and often not feasible due to access restrictions and the dynamic nature of server-side operations. Therefore, this issue is outside of the scope of the MASVS."

- [method] Checklist: exposure condition "the mobile app processes data or identifiers that can identify the user (device ID, advertising ID, IP, behavioural data)". No scope note. Catalogue applies only to projects with an iOS/Android app.

## 2. Exposure (step 2)
- Exposed when (Q1, Q2): the mobile app sends, stores or broadcasts identifiers or fingerprint-like signals that let the user be identified or tracked across events or contexts:
  - persistent device or install ids, advertising ids, BLE device ids broadcast with health or behaviour data;
  - stable hashes or names/e-mails/phone numbers attached to every event, upload or log line, building a timeline per person;
  - precise location sequences sent with the device's network identity to a service;
  - deterministic (unsalted) hashes of user text sent as telemetry, which link repeated queries.
- Not exposed when: the app handles no device, advertising or network identifiers and no behavioural data leaves it, or identifiers are used only for sign-in with no analytics or tracking path (Q1, Q2).
- Cases:
  - A backend route returning other users' names and stays to the mobile app -> not exposed under MASVS-PRIVACY-2; the disclosure happens at the remote endpoint (Q5).
  - Identifiers of the app user attached to records shared with external systems (e.g. worker name and device name on every capture and export) -> exposed (Q1 tracking).

## 3. Mitigation (step 3)
### #1 数据抽象、匿名化或假名化 (data abstraction, anonymisation or pseudonymisation)
- Observable in code: yes.
- Counts when the code shows (Q1): identifiers or content replaced before leaving the app or being logged — keyed hash/HMAC of sender ids, hash of text, random per-session or per-install ids instead of account ids, coarse location instead of precise coordinates, abstraction of content to categories or shapes.
- Does not count: limiting when requests are made (e.g. no map tiles while hidden) — it does not change what they contain (Q1).
- [method] No judgement of hash strength; state salted/unsalted in `covers`.
### #2 设备 ID、IP 等指纹信号按用途隔离，不交给分析或广告 SDK (isolate fingerprint signals such as device IDs and IP by purpose; do not pass them to analytics or advertising SDKs)
- Observable in code: yes.
- Counts when the code shows (Q2, Q3): separate identifiers per purpose (e.g. a fraud/security id not used in analytics events); analytics/ads SDK calls that receive no device id, IP or account id; SDK configuration disabling collection of device identifiers.
- Does not count: a single identifier reused across purposes with a different field name (Q3).
