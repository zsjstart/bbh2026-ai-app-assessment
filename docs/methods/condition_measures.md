# Exposure conditions and the measures that address them (step 3) (rule-based step 3)

Used to tell measure-checking agent which recommended measures to look for on an object. Step 2 (`scripts/derive_risks_from_facts.py`) writes the condition id and the facts that met it into `because` (e.g. `A01.c2: selects_by_caller_id=True`); this table gives, for that id, the condition in words and the measures of `docs/rules_framework_only/<category>.md` section 3 that address it.

- **Measures**: numbers of the category's measures that are observable in code (labelled "Observable in code: yes" in `docs/rules_framework_only/<category>.md`). Measures that cannot be observed in code are never listed.
- Where the source does not tie a measure to a condition, every listed measure of the category is given.
- **gap**: the source names the weakness but recommends no code measure for it (rule file `[gap]` line); step 3 records "no code measure recommended by the source" and does not rate it.
- **Source**: before the semicolon, where the condition comes from; after it, where the paired measures come from (Qn of the rule file).

| Id | Exposure condition | Measures | Source |
|---|---|---|---|
| A01.c1 | Data or operations reserved for some persons, reachable by other actors | #1, #2, #8 | Q1, Q2, Q5; Q9, Q10, Q16 |
| A01.c2 | A caller-supplied id, file name or path selects the record (IDOR) | #3 | Q3; Q11 |
| A01.c3 | CORS admits origins beyond the app's own | #2 | Q6; Q10 |
| A01.c4 | State change triggerable cross-site (CSRF) | #1 | Q7; Q7, Q9 |
| A01.c5 | The server fetches a URL chosen by a user, external content or the model (SSRF) | #10 | Q7; Q21, Q22 |
| A01.c6 | A path from the request, external content or the model is used as a file path (path traversal) | #9 | Q8; Q19, Q20 |
| A01.c7 | Web root serves directory listings, `.git`, backups or source | #5 | Q8, Q13; Q13 |
| A02.c1 | Demo, debug, test or docs endpoint, or dev bypass reachable | #1 | Q2, Q7; Q7 |
| A02.c2 | Default or placeholder credentials accepted | #6 | Q3; Q6 |
| A02.c3 | Error responses return exception text, stack traces or versions | #4 | Q4; Q4 |
| A02.c4 | Permissive CORS | #1, #2, #3, #4, #5, #6, #7 | Q5 |
| A02.c5 | Permissive framework, server or database settings | #6 | Q5; Q6 |
| A02.c6 | A missing setting silently switches to a weaker mode | #6 | Q1, Q5; Q6 |
| A02.c7 | Browser responses without security headers | #3 | Q6; Q6 |
| A03.c1 | Third-party packages, SDKs, images, binaries or CDN code run | #1, #2, #3, #4, #5 | Q2, Q3, Q12 |
| A03.c2 | A third-party component parses untrusted input | #1, #2, #3, #4, #5 | Q12 |
| A03.c3 | A repository CI/CD workflow builds or deploys | #1, #2, #3, #4, #5 | Q5 |
| A04.c1 | Plain HTTP/WS, LAN HTTP, or certificate validation disabled on a connection | #8, #11 | Q1, Q4, Q14, Q15 |
| A04.c2 | Secure cookie flag or HSTS disabled | #11 | Q4, Q20 |
| A04.c3 | Mobile network configuration allows cleartext | #8 | Q1, Q15 |
| A04.c4 | Passwords or PINs stored with a fast, unsalted or no hash | #3 | Q10 |
| A04.c5 | Security tokens or keys from non-cryptographic randomness | #4 | Q6, Q11 |
| A04.c6 | Keys hard-coded, shipped to clients, derived without KDF, or reused | #9, #10 | Q2, Q3, Q5 |
| A04.c7 | MD5/SHA1 or non-cryptographic hashes for security | #5 | Q7 |
| A05.c1 | Input or model output concatenated into SQL/NoSQL text | #1, #2, #3 | Q2, Q3, Q10 |
| A05.c2 | Input or model output passed to a shell or command | #1, #2, #3 | Q4, Q11 |
| A05.c3 | Input or model output inserted as HTML/SVG or served same-origin | #1, #2, #3 | Q1, Q11 |
| A05.c4 | Input or model output reaches eval or a template engine | #1, #2, #3 | Q11 |
| A05.c5 | Input or model output inserted into downstream markup | #1, #2, #3 | Q1, Q11 |
| A06.c1 | An abusable workflow rule (order, repetition, client-trusted state, paid recipient, shared limit, weak identity evidence) | #1, #2, #3 | Q7–Q10 |
| A07.c1 | A login, code or token endpoint | #6, #1, #3, #4, #10 | Q2; Q2, Q8, Q9, Q11, Q17 |
| A07.c2 | Default or hard-coded credentials accepted | #2 | Q3, Q7; Q3 |
| A07.c3 | Second factor returned, logged or sent to a requester-chosen number | #1 | Q4 |
| A07.c4 | Identity from a value the caller asserts | #1, #2, #3, #4, #5, #6, #7, #8, #9, #10, #11 | Q1 |
| A07.c5 | Session ids or tokens in URLs | #7 | Q5, Q6; Q12 |
| A07.c6 | One shared password or token for everyone | #1, #2, #3, #4, #5, #6, #7, #8, #9, #10, #11 | Q1 |
| A07.c7 | Function reserved in the use cases but reachable without authentication | #1, #2, #3, #4, #5, #6, #7, #8, #9, #10, #11 | Q15 |
| A08.c1 | Scripts or stylesheets from a CDN at run time | #1 | Q2; Q2 |
| A08.c2 | Model weights or code downloaded and run at run time | #1 | Q4 |
| A08.c3 | Unsafe deserialisation of client or external data | #3 | Q5 |
| A08.c4 | Client-held state accepted as authentic | #1, #3 | Q8, Q9 |
| A08.c5 | Webhooks or sync data accepted without verification | #1 | Q6 |
| A08.c6 | Files writable by requesters loaded as trusted configuration | #1, #2, #3 | Q1 |
| A08.c7 | CI/CD workflow pulls artifacts and deploys | #2 | Q3; Q3, Q7 |
| A09.c1 | Security-relevant events occur | #1, #2, #6 | Q1, Q2, Q7 |
| A09.c2 | Actor of a security action is client-supplied or shared | #1, #2, #3, #4, #5, #6, #7, #8 | Q7 |
| A09.c3 | Log or audit files writable by others | #5 | Q3 |
| A09.c4 | User, external or model text written to logs (log injection) | #3, #8 | Q5 |
| A09.c5 | Errors swallowed without a record | #4 | Q6 |
| A09.c6 | Logs receive personal data, message content, codes or keys | gap | Q4 (CWE-532) |
| A10.c1 | An external call can fail and the path continues as normal or fails open | #1, #5 | Q1, Q2, Q3 |
| A10.c2 | A multi-step operation can stop part way | #2 | Q5, Q10 |
| A10.c3 | Inputs without size or count limits | #3, #4 | Q6, Q8 |
| A10.c4 | Error responses return exception text | #5 | Q9 |
| A1.c1 | Persons interact with model-generated replies (chat, voice, phone, outbound messages) | #1, #2, #3, #4 | Q1, Q3, Q5, Q6 |
| A2.c1 | Generated content the app writes to files, modifies, or produces with a self-run model | #1, #2, #3, #4 | Q1, Q13 |
| A3.c1 | Realistic synthetic image, audio or video of persons, places or events | #1 | Q1, Q4 |
| A4.c1 | Emotion recognition or biometric categorisation | #1 | Q2–Q5 |
| A7.c1 | AI decisions about persons in a high-risk system (events to record) | #1 | Q2 |
| A8.c1 | Persons decide on AI ratings, verdicts or summaries in a high-risk system | #1, #3 | Q4, Q5 |
| A8.c2 | AI output takes effect without a per-case human decision | #1, #2 | Q6, Q7 |
| A8.c3 | Agent run with many tool steps in a high-risk system | #2 | Q7 |
| A9.c1 | Model output about persons or significant decisions in a high-risk system | #1, #2 | Q1, Q2, Q5 |
| A12.c1 | Training in a high-risk system | #1, #2, #3 | Q1, Q3 |
| A13.c1 | Staff act on AI output about persons in a high-risk system | #1, #2 | Q1, Q3, Q4 |
| A14.c1 | Persons are rated, ranked, accused or allocated with AI help in an Annex III system | #1 | Q1, Q2 |
| ASI01.c1 | The model chooses tools or actions and untrusted text enters its context | #1, #2, #3, #4, #5, #6, #7 | Q1–Q4, Q6 |
| ASI02.c1 | A model-chosen tool writes, deletes, sends, pays, fetches, queries or calls a paid API | #1, #2, #3, #4, #5, #6, #7, #8, #9, #10 | Q2, Q3, Q5 |
| ASI02.c2 | Model-written tool arguments reach an external service | #4, #10 | Q1, Q3 |
| ASI02.c3 | The model decides how often tools are called | #5 | Q5 |
| ASI03.c1 | A model-chosen action runs with an operator, service or admin credential beyond the requester's rights | #1, #3, #6 | Q2, Q8 |
| ASI03.c2 | Credentials or data stay in agent state reachable later or by others | #2 | Q5 |
| ASI03.c3 | One agent delegates with full credentials | #3, #6 | Q4, Q6 |
| ASI03.c4 | Agent privileges from an unverified claim | #3, #6 | Q1, Q8, Q15 |
| ASI04.c1 | Tools from an MCP server, remote source or agent framework | #1, #4, #5, #6, #8 | Q2, Q4, Q5, Q7 |
| ASI04.c2 | Model artifacts downloaded or loaded with remote code | #4, #5 | Q2, Q3 |
| ASI04.c3 | Agent framework, remote memory or remote prompts | #1, #2, #3, #4, #5, #6, #7, #8, #9, #10 | Q6 |
| ASI05.c1 | Model output executed as code or commands | #1, #2, #3, #4, #5, #6, #7, #8 | Q1–Q4 |
| ASI05.c2 | The agent installs packages at run time | #3, #8 | Q1 |
| ASI06.c1 | Untrusted or model content stored and reused in later model context | #1, #2, #3, #4, #5, #6, #7, #8, #9 | Q1–Q5 |
| ASI07.c1 | Agents exchange messages over a network | #1, #2, #3, #4, #5, #6, #7, #8, #9 | Q1, Q2 |
| ASI08.c1 | Model output executed automatically as several steps | #1, #2, #3, #4, #5, #6, #7, #8 | Q1, Q5 |
| ASI08.c2 | One output fans out to many cases, users or runs | #1, #2, #3, #4, #5, #6, #7, #8 | Q4, Q5 |
| ASI08.c3 | Model output in shared state reused for other users | #1, #2, #3, #4, #5, #6, #7, #8 | Q2, Q5 |
| ASI09.c1 | The agent asks approval or gives recommendations for actions | #1, #2, #3, #4, #5, #6, #7, #8, #9, #10, #11, #12 | Q3, Q5 |
| ASI09.c2 | Human-like persona | #1, #2, #3, #4, #5, #6, #7, #8, #9, #10, #11, #12 | Q1, Q5 |
| ASI09.c3 | Users decide on safety, health, legal or financial matters from its advice | #1, #2, #3, #4, #5, #6, #7, #8, #9, #10, #11, #12 | Q2, Q6 |
| ASI10.c1 | An agent runs autonomously (scheduler, loop, unattended runs, self-modification) | #1, #2, #3, #4, #5, #6, #7 | Q1, Q5, Q6 |
| EDPB-R1.c1 | Stored personal data reachable by persons it is not meant for | #1, #2, #3, #4, #5, #6, #7, #8, #9, #10, #11, #12, #13, #14 | Q2, Q3, Q4 |
| EDPB-R1.c2 | Personal data written to logs, telemetry or committed files | #1, #2, #3, #4, #5, #6, #7, #8, #9, #10, #11, #12, #13, #14 | Q4 |
| EDPB-R1.c3 | Personal data sent to an LLM provider or other third party | #1, #2, #3, #4, #5, #6, #7, #8, #9, #10, #11, #12, #13, #14 | Q2, Q5 |
| EDPB-R1.c4 | Personal data over plain HTTP/WS or without certificate validation | #9 | Q2; Q15 |
| EDPB-R1.c5 | Model output can carry one person's data to another | #1, #2, #3, #4, #5, #6, #7, #8, #9, #10, #11, #12, #13, #14 | Q6 |
| EDPB-R11.c1 | Whole media or free text with personal data sent to an external service | #2, #5, #7 | Q2, Q3, Q5, Q10 |
| EDPB-R11.c2 | Mandatory or automatic collection of unneeded personal fields | #1 | Q8 |
| EDPB-R11.c3 | Data combined by a personal identifier | #4 | Q9 |
| EDPB-R11.c4 | Prompt with unused personal fields or free user text | #2, #5 | Q2, Q3, Q4 |
| EDPB-R11.c5 | Scraping that collects personal data | #6, #9 | Q11 |
| EDPB-R2.c1 | Training on data that may contain personal data | #1 | Q1, Q2 |
| EDPB-R3.c1 | Training on data that may contain personal data | #2, #3, #4, #5, #6, #7 | Q1, Q2 |
| EDPB-R4.c1 | Training on special-category or criminal data | #1 | Q1, Q2 |
| EDPB-R5.c1 | Model output about a specific person | #1, #2, #3, #4, #5, #6, #7, #10, #11 | Q1 |
| EDPB-R6.c1 | Model output in a decision with legal or similarly significant effect | #1, #2, #3, #4, #5 | Q1, Q8 |
| EDPB-R7.c1 | Personal data passed to a provider | #1, #2, #3, #4, #5, #6, #7, #8, #9, #10, #11, #12 | Q2, Q4, Q10 |
| EDPB-R7.c2 | Personal data stored | #1, #2, #3, #4, #5, #6, #7, #8, #9, #10, #11, #12 | Q2, Q11–Q13 |
| EDPB-R7.c3 | Data of persons who are not users | #1, #2, #3, #4, #5, #6, #7, #8, #9, #10, #11, #12 | Q1, Q10 |
| EDPB-R9.c1 | Personal data written to a store that outlives the request or session | #1, #2, #3, #4 | Q1, Q2, Q6, Q8 |
| LLM01.c1 | Untrusted content enters a prompt | #1, #2, #3, #4, #5, #6, #7, #8, #9, #10 | Q1–Q4 |
| LLM02.c1 | Sensitive data in context and output reaches persons not entitled | #3, #5 | Q1, Q3 |
| LLM02.c2 | Sensitive data sent to a hosted third-party model | #2, #13 | Q4, Q8 |
| LLM02.c3 | Prompts, completions or transcripts in logs or caches | #7 | Q2, Q6 |
| LLM02.c4 | Model-written tool arguments carry context data outside | #2 | Q2 |
| LLM02.c5 | Training on such data at run time | #8 | Q4 |
| LLM03.c1 | A tool the model can choose | #1, #2, #3, #4, #5, #6, #7, #8, #9 | Q1–Q3 |
| LLM04.c1 | A third-party model, SDK or runtime | #1, #2, #3, #4 | Q3, Q5, Q8 |
| LLM04.c2 | Model artifacts loaded or bundled | #1, #2, #3, #4 | Q1, Q5, Q7 |
| LLM05.c1 | The application trains or learns from collected data | #4, #7, #10 | Q1, Q3 |
| LLM05.c2 | A persistent store filled from users, third parties or the model is reused in prompts | #1, #2, #3, #5, #8 | Q1, Q4, Q6 |
| LLM06.c1 | A route triggers paid or capacity-limited calls | #1, #2, #5 | Q1, Q2 |
| LLM06.c2 | One request fans out into many model or tool calls | #7 | Q3, Q5 |
| LLM06.c3 | Unbounded or large inputs to models | #1, #6 | Q4, Q6 |
| LLM06.c4 | A self-hosted inference server reachable by others | #8 | Q14 |
| LLM07.c1 | Model output relied on, sets state or triggers actions | #1, #2, #3, #4, #5, #6, #7, #8 | Q1, Q4, Q5 |
| LLM08.c1 | Hidden context with secrets or rules, output to non-operators | #1, #2, #3 | Q1, Q2, Q4, Q13 |
| LLM09.c1 | Similarity search over content written by others or several tenants | #1, #2, #3, #4, #5, #6, #7 | Q1, Q2, Q5–Q7 |
| LLM10.c1 | Model output reaches an interpreting sink | #1, #2, #3, #4, #5, #6, #7 | Q1, Q3–Q6 |
| OWASP-P10.c1 | Collection of personal fields the use case does not need | #1, #2 | Q3 |
| OWASP-P10.c2 | Collection of a whole medium where a part is needed | #1, #4 | Q3, Q7 |
| OWASP-P10.c3 | Data about persons who did not agree | #1, #2, #3, #4 | Q1 |
| OWASP-P10.c4 | Collected data reused for non-essential purposes | #3 | Q8 |
| OWASP-P2.c1 | A route returns personal data of persons other than the caller | #1, #2 | Q2, Q3, Q4 |
| OWASP-P2.c2 | Stored personal data readable beyond its owner | #1, #3, #4 | Q2, Q3 |
| OWASP-P4.c1 | One consent step covers several purposes | #1 | Q1, Q2, Q4 |
| OWASP-P4.c2 | Consent recorded without the person's own choice | #1, #2 | Q1, Q6 |
| OWASP-P4.c3 | Non-essential processing on by default | #2 | Q3 |
| OWASP-P4.c4 | Imported personal data with unknown consent | gap | Q6 |
| OWASP-P5.c1 | Personal data sent to an external recipient | #1, #2, #3, #4, #5, #6, #7, #8 | Q1, Q2, Q8 |
| OWASP-P5.c2 | Personal data stored | #1, #2, #3, #4, #5, #6, #7, #8 | Q1, Q2 |
| OWASP-P6.c1 | Personal data stored persistently | #1, #2, #3, #4, #6, #7, #8, #10 | Q1, Q6 |
| OWASP-P7.c1 | Stored data reused for actions about the person, or weakly linked | #1, #2, #3, #4, #5 | Q1, Q2 |
| OWASP-P8.c1 | Login or session mechanism | #1, #2, #3, #4 | Q1, Q5, Q7 |
| OWASP-P9.c1 | Personal data stored persistently | #1, #2, #4 | Q1, Q2 |
| M1.c1 | A credential is written into the app source, bundled configuration or a public build variable | #1 | see section 2 of the rule file |
| M1.c2 | A credential travels through a channel other apps or parties can read (URL, custom scheme, share sheet, QR, cleartext socket) | #2 | see section 2 of the rule file |
| M1.c3 | The app stores a user credential on the device | #3 | see section 2 of the rule file |
| M1.c4 | One static key shared by all users or devices | #4 | see section 2 of the rule file |
| M2.c1 | The app includes a third-party library, SDK, plugin or binary framework, or builds from external sources | #1, #4 | see section 2 of the rule file |
| M3.c1 | A backend route called by the app accepts requests without a credential | #1 | see section 2 of the rule file |
| M3.c2 | The backend takes the user, owner or object id from the request | #2 | see section 2 of the rule file |
| M3.c3 | Authentication or role checks only in the app | #1, #2 | see section 2 of the rule file |
| M3.c4 | All users or devices share one static key or token | #1, #2, #3, #4, #5, #6, #7, #8, #9 | see section 2 of the rule file |
| M3.c5 | The app stores a password, allows a short PIN, or authenticates with a device id or location | #3, #4, #8 | see section 2 of the rule file |
| M3.c6 | The app runs a local server others on the network can call | #1, #2, #3, #4, #5, #6, #7, #8, #9 | see section 2 of the rule file |
| M4.c1 | Untrusted input or model output reaches a WebView DOM or script | #2 | see section 2 of the rule file |
| M4.c2 | Untrusted input reaches a database query | #5 | see section 2 of the rule file |
| M4.c3 | Untrusted input reaches a file path | #3 | see section 2 of the rule file |
| M4.c4 | Untrusted input reaches a file or media parser | #1, #3 | see section 2 of the rule file |
| M4.c5 | Untrusted input decides app behaviour (backend URL, native actions) | #1, #4 | see section 2 of the rule file |
| M5.c1 | Sensitive data sent or received between the device and another device or server | #1, #4 | see section 2 of the rule file |
| M5.c2 | Sensitive data sent by SMS, MMS or notification text | #3 | see section 2 of the rule file |
| M5.c3 | Certificate validation disabled on a release path | #2 | see section 2 of the rule file |
| M7.c1 | Keys or secrets in the installation package | #1 | see section 2 of the rule file |
| M7.c2 | Proprietary model, detection rules, prompts or algorithms in the package | #1, #2, #5 | see section 2 of the rule file |
| M7.c3 | A local security check that tampering could skip | #3, #4 | see section 2 of the rule file |
| M8.c1 | Cleartext traffic allowed | #5 | see section 2 of the rule file |
| M8.c2 | Debugging features active in release | #6 | see section 2 of the rule file |
| M8.c3 | Hardcoded default credentials in configuration | #2 | see section 2 of the rule file |
| M8.c4 | Files written world-readable or world-writable | #3 | see section 2 of the rule file |
| M8.c5 | Declared permissions or plugins the code does not use | #4 | see section 2 of the rule file |
| M8.c6 | Android backup not disabled while sensitive data is stored | #7 | see section 2 of the rule file |
| M8.c7 | Exported or browsable components or shared folders | #8 | see section 2 of the rule file |
| M9.c1 | Sensitive data written to device storage | #1, #2, #3, #4, #5 | see section 2 of the rule file |
| M10.c1 | The app encrypts, signs, hashes secrets, handles keys or generates security tokens | #1, #2, #3, #4, #5, #7 | see section 2 of the rule file |
| MASVS-PRIVACY-1.c1 | A sensitive resource is accessed and the data leaves the app or is accessed more broadly than needed | #1, #2, #3 | see section 2 of the rule file |
| MASVS-PRIVACY-1.c2 | A third-party SDK that can collect data before or without consent | #4, #5 | see section 2 of the rule file |
| MASVS-PRIVACY-2.c1 | Identifiers or fingerprint-like signals that allow tracking | #1, #2 | see section 2 of the rule file |
| MASVS-PRIVACY-3.c1 | Personal data collected by the app is stored or leaves the app | #1, #2, #3 | see section 2 of the rule file |
| MASVS-PRIVACY-4.c1 | Personal data collected through the app is stored | #1 | see section 2 of the rule file |
| MASVS-PRIVACY-4.c2 | The app relies on permissions or consent | #2, #3, #4 | see section 2 of the rule file |
