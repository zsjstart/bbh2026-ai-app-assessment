# OWASP-P8 Missing or insufficient Session Expiration
Source: OWASP Top 10 Privacy Risks Countermeasures v2.0, P8 (PDF p.8; `countermeasures_v2.0.txt`); risk table `tab_topprivacy.md`, row P8.

<!-- Framework-only version (researcher decision 2026-12-10, cleanup option 2): every condition cites a source passage (Qn) and follows from it; entries that rest on runs (digest), on proposals not settled by the source, or on no source were removed. Lines marked [method] are general method decisions of this study, not category content. -->

## 1. Source basis
- Q1 (P8, description): "Failure to effectively enforce session termination. May result in collection of additional user-data without the user's consent or awareness."
- Q2 (P8, Countermeasures): "Automatic session expiration should be set. Expiration time could differ widely depending on the criticality of the application and data."
- Q3 (P8, Countermeasures): "Session timeout should be configurable by the user according to his or her needs."
- Q4 (P8, Countermeasures): "If a user has not used the logout-button to finish his session the last time, the user should see a reminder message at next login."
- Q5 (P8, Countermeasures): "If the user is unable to logout, or the logout does not terminate the session completely, data may continue to be collected (e.g. tracking sites the user visits elsewhere)."
- Q6 (P8, How to check): "Is the logout button easy to find and promoted?"
- Q7 (P8, Example): "In case the user does not actively log out and someone else uses the device he or she can access or manipulate the user's profile."
- [method] Checklist exposure condition: "the project has user login or sessions". No scope note. Note on #1 (researcher decision): "the duration is quality and is not rated".

## 2. Exposure (step 2)
- Exposed when (Q1, Q5, Q7): the app has a login or session (cookie, stored token, persisted SDK session, guest session cookie) giving access to personal data, and a session left open could let another person on the same device read or add data, or data collection could continue without the user's awareness:
  - sessions persisted in cookies/localStorage with or without expiry;
  - sessions refreshed automatically without end;
  - a link or invite opened once that leaves a session cookie in the browser;
  - live streams (SSE, WebSocket) that keep sending after the session ends (Q5).
- Not exposed when: no login or session exists (Q1).
- Cases:
  - Long but finite session lifetime (30 or 90 days): exposed (the shared-device path exists, Q7).
  - [method] The length of the lifetime is not rated (checklist note on #1).

## 3. Mitigation (step 3)
### #1 自动会话过期 (automatic session expiration)
- Observable in code: yes.
- Counts when the code shows (Q2): a server-side expiry or idle timeout checked on each request; cookie `Max-Age`/`Expires`; a signed token whose `exp` is verified; expiry of guest tokens at a fixed point (e.g. check-out).
- [method] The duration is not rated (checklist note).
- Does not count: an issue time stored but never checked; short-lived access tokens with unlimited automatic refresh (the session itself does not end); expiry of server state that does not stop the collection or access in the risk (Q1 "effectively enforce session termination").

### #2 能完全终止会话的退出功能 (logout that fully terminates the session)
- Observable in code: yes.
- Counts when the code shows (Q5, Q6): a logout/sign-out/stop control in the UI that revokes the session on the server and clears the client cookie/token.
- Does not count: a logout route that no UI control calls (Q6 "easy to find").

### #3 用户可自行配置超时时间 (user-configurable timeout)
- Observable in code: yes.
- Counts when the code shows (Q3): a user setting for session length.
- Does not count: an operator-only configuration (environment variable TTL) (Q3 "by the user").

### #4 上次未退出时，下次登录提醒用户 (remind the user at next login if they did not log out last time)
- Observable in code: yes.
- Counts when the code shows (Q4): a stored flag of a session ended without logout and a message shown at the next login.
- Does not count: a generic security hint shown to everyone (Q4 "If a user has not used the logout-button").
