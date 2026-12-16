# MASVS-PRIVACY-4 The app offers user control over their data.
Source: OWASP MASVS v2.1.0, MASVS-PRIVACY-4, `docs/references/owasp_masvs_v2.1.0_privacy/MASVS-PRIVACY-4.md` (Control, Description); group introduction `12-MASVS-PRIVACY.md`.

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (MASVS-PRIVACY-4, Description): "Users should have control over their data."
- Q2 (MASVS-PRIVACY-4, Description): "This control ensures that apps provide mechanisms for users to manage, delete, and modify their data, and change privacy settings as needed (e.g. to revoke consent)."
- Q3 (MASVS-PRIVACY-4, Description): "Additionally, apps should re-prompt for consent and update their transparency disclosures when they require more data than initially specified."
- Q4 (12-MASVS-PRIVACY): "We focus on the app itself, looking at what can be tested using information that's publicly available or found within the app through methods like static or dynamic analysis."

- [method] Checklist: exposure condition "the mobile app stores users' personal data or relies on user consent". No scope note. Catalogue applies only to projects with an iOS/Android app.

## 2. Exposure (step 2)
- Exposed when (Q1, Q2): personal data collected through the mobile app is stored (on the device, e.g. files, UserDefaults, outbox queues, or on the backend) and the person cannot manage, modify or delete it from the app; or the app relies on consent/permissions and offers no way to revoke them; or the app starts using more data than initially agreed without asking again (Q3).
- Not exposed when: the mobile app stores no personal data (only server URL, token, model choice or bundle files) and relies on no consent beyond OS permissions (Q1, Q2).
- Cases:
  - Backend data collected through the app -> exposed; the control mechanism has to be in the app (Q4), although the data sits on the server.

## 3. Mitigation (step 3)
### #1 让用户管理、删除和修改自己的数据 (let users manage, delete and modify their own data)
- Observable in code: yes.
- Counts when the code shows (Q2): in-app view/edit/delete of the person's own stored data (drafts, notes, recordings, history, profile), bulk delete, deletion that also removes server copies.
### #2 让用户更改隐私设置，包括撤回同意 (let users change privacy settings, including withdrawing consent)
- Observable in code: yes.
- Counts when the code shows (Q2): an in-app setting or toggle that turns off consent and stops the related processing (server then refuses the data); in-app links to the OS settings page to change or withdraw permissions.
- Does not count: a setting that changes only the display while the processing continues (Q2).
### #3 需要更多数据时重新征求同意 (re-prompt for consent when more data is needed)
- Observable in code: yes.
- Counts when the code shows (Q3): a version or scope check that shows the consent again when the requested data or purposes change; permission requests raised again for a newly used resource with an explanation.
- Does not count: a one-time consent stored once and reused for later, broader processing (Q3).
### #4 Update transparency disclosures when more data than initially specified is required (source measure, not yet in the checklist)
- Observable in code: yes.
- Counts when the code shows: the in-app disclosure text or data declarations are updated together with the extension of data use (Q3).
