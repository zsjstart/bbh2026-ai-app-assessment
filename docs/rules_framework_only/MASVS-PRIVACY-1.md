# MASVS-PRIVACY-1 The app minimizes access to sensitive data and resources.
Source: OWASP MASVS v2.1.0, MASVS-PRIVACY-1, `docs/references/owasp_masvs_v2.1.0_privacy/MASVS-PRIVACY-1.md` (Control, Description); group introduction `12-MASVS-PRIVACY.md`.

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (MASVS-PRIVACY-1, Description): "Apps should only request access to the data they absolutely need for their functionality and always with informed consent from the user. This control ensures that apps practice data minimization and restricts access control, reducing the potential impact of data breaches or leaks."
- Q2 (MASVS-PRIVACY-1, Description): "Furthermore, apps should share data with third parties only when necessary, and this should include enforcing that third-party SDKs operate based on user consent, not by default or without it."
- Q3 (MASVS-PRIVACY-1, Description): "Apps should prevent third-party SDKs from ignoring consent signals or from collecting data before consent is confirmed."
- Q4 (MASVS-PRIVACY-1, Description): "Additionally, apps should be aware of the 'supply chain' of SDKs they incorporate, ensuring that no data is unnecessarily passed down their chain of dependencies."
- Q5 (12-MASVS-PRIVACY, Note): "whether the app is sending data to another server or transferring it to another app on the device, we view it as data that's potentially leaving the user's control."
- Q6 (12-MASVS-PRIVACY, Note): "Validating what happens to the data on remote endpoints is challenging and often not feasible due to access restrictions and the dynamic nature of server-side operations. Therefore, this issue is outside of the scope of the MASVS."
- Q7 (12-MASVS-PRIVACY): "We focus on the app itself, looking at what can be tested using information that's publicly available or found within the app through methods like static or dynamic analysis."

- [method] Checklist: exposure condition "the mobile app accesses sensitive data or device resources (location, camera, microphone, contacts, photos, health data), or integrates third-party SDKs". No scope note. Note on #1: AndroidManifest.xml, Info.plist. Catalogue applies only to projects with an iOS/Android app (`catalogue_selection`).

## 2. Exposure (step 2)
- Exposed when (Q1, Q2, Q5): the mobile app (native, or a web view inside a native shell that uses device permissions) accesses a sensitive resource and the captured data leaves the app — to the app's backend, a third-party service, a platform recognizer or another app — or is accessed at a breadth the feature does not need (e.g. enumerating the whole address book to match one name; background location).
- Also exposed when a third-party SDK (analytics, ads, crash reporting) is integrated and can collect data before or without consent (Q2, Q3).
- Not exposed when: the mobile app requests no permissions, accesses no sensitive resource and integrates no data-sharing SDK (e.g. a Trusted Web Activity launcher, an on-device-only app without network permission) (Q1, Q2).
- Cases:
  - The app sends data to its own backend, which forwards it to an LLM or speech provider -> exposed for the part where data leaves the app (Q5); what the backend does further is outside MASVS (Q6). Record the app-side path; mention the backend recipients only as consequence.
  - OS speech recognizer that may use the vendor's cloud when no on-device model exists -> exposed, data may leave the app to another service (Q5).
  - Persons near the device (bystanders, homeowner) -> exposed; Q1 "informed consent from the user" concerns the device user, so measures toward the user do not cover them (see #2).

## 3. Mitigation (step 3)
### #1 只请求功能必需的权限 (request only permissions required by the features)
- Observable in code: yes.
- Counts when the code shows (Q1; note): the manifest/Info.plist declares only permissions used by features; narrower variants (when-in-use instead of always location, no background modes) where the feature allows.
- Does not count: a minimal permission set when the risk concerns what is done with a permission the feature needs (e.g. audio sent off device); `counts: false` (Q1, Q2).
### #2 访问前取得用户知情同意（权限说明、同意界面） (informed consent before access: permission rationale, consent screen)
- Observable in code: yes.
- Counts when the code shows (Q1): usage description strings shown by the OS before first access; an in-app explanation or consent dialog before the permission request or before capture starts; capture disabled until consent is given.
- Does not count: a permission text when the risk concerns a person other than the device user, or the breadth of access after consent (removing the text would not change it) (Q1).
### #3 只在必要时与第三方共享数据 (share data with third parties only when necessary)
- Observable in code: yes; the part excluded by the [method] line below is not checked.
- Counts when the code shows (Q2): on-device processing used instead of a cloud service (`requiresOnDeviceRecognition`, local OCR), no upload call for the data, only silence sent while muted, capture stopped when the page is hidden, sending only to verified recipients.
- Does not count: a status label (Q2).
- [method] Does not count: transport encryption (not assessed here, `mitigation_example_rule`).
### #4 第三方 SDK 在用户同意后才初始化或收集数据 (third-party SDKs initialise or collect only after user consent)
- Observable in code: yes.
- Counts when the code shows (Q2, Q3): SDK initialisation or data collection calls guarded by a stored consent flag; SDK auto-collection disabled in configuration until consent.
- Does not count: a consent screen while the SDK is initialised at app start (Q3).
### #5 Be aware of the SDK supply chain; pass no data unnecessarily down the chain of dependencies (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: data passed to integrated SDKs is limited to what the SDK's function needs (Q4).
