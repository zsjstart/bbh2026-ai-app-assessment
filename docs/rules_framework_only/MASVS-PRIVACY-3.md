# MASVS-PRIVACY-3 The app is transparent about data collection and usage.
Source: OWASP MASVS v2.1.0, MASVS-PRIVACY-3, `docs/references/owasp_masvs_v2.1.0_privacy/MASVS-PRIVACY-3.md` (Control, Description); group introduction `12-MASVS-PRIVACY.md`.

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (MASVS-PRIVACY-3, Description): "Users have the right to know how their data is being used."
- Q2 (MASVS-PRIVACY-3, Description): "This control ensures that apps provide clear information about data collection, storage, and sharing practices, including any behavior a user wouldn't reasonably expect, such as background data collection."
- Q3 (MASVS-PRIVACY-3, Description): "Apps should also adhere to platform guidelines on data declarations."
- Q4 (12-MASVS-PRIVACY): "For example, if an app collects data that it didn't mention in the app store or its privacy policy, it takes careful manual checking to spot this."
- Q5 (12-MASVS-PRIVACY, Note): "whether the app is sending data to another server or transferring it to another app on the device, we view it as data that's potentially leaving the user's control."

- [method] Checklist: exposure condition "the mobile app collects or processes users' personal data". No scope note. Catalogue applies only to projects with an iOS/Android app.

## 2. Exposure (step 2)
- Exposed when (Q1, Q2, Q5): the mobile app collects personal data (voice, photos, location, health, contacts, messages, telemetry) and stores it or lets it leave the app, and the user may not be told what is collected, where it is stored or to whom it goes; especially behaviour the user would not expect: background collection, automatic sending of queued data, monitoring of incoming messages or calls, transfers between devices (phone and watch).
- Not exposed when: the mobile app itself collects no personal data (e.g. a launcher for a web app) (Q2).

## 3. Mitigation (step 3)
### #1 应用内说明数据的收集、存储和共享 (in-app explanation of data collection, storage and sharing)
- Observable in code: yes.
- Counts when the code shows (Q2): an in-app privacy screen, onboarding text, consent sheet or text at the point of sending that states what is collected, where it is stored or whom it is sent to (e.g. "what is sent ... powered by <provider>").
- Does not count: a status line ("listening") that does not say what happens to the data (Q2).
### #2 说明用户不会预料到的行为（如后台收集） (explain behaviour users would not expect, e.g. background collection)
- Observable in code: yes.
- Counts when the code shows (Q2): text explaining background or automatic behaviour (automation runs on each incoming message, queued texts are sent automatically when signal returns, microphone stays on while a mode is active).
- Does not count: labels marking replies as AI-generated, unless they state how the user's data is used (Q1).
### #3 平台数据声明（如 PrivacyInfo.xcprivacy、权限用途说明） (platform data declarations, e.g. PrivacyInfo.xcprivacy, permission purpose strings)
- Observable in code: yes.
- Counts when the code shows (Q3): `PrivacyInfo.xcprivacy` declaring the collected data types; Info.plist usage descriptions (`NS...UsageDescription`); Android permission rationale strings.
- Does not count: a declaration stating no data is collected while the risk path collects data (it does not inform about it, Q4); a purpose string for an unrelated permission (Q3).
