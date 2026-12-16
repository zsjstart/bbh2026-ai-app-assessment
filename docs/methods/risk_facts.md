# Risk facts (fact-extraction agent) and exposure rules

Status: the method in use (rule-based step 2). Decisions of 2026-12-10 to 2026-12-16; see also `large_repos.md` for large repositories.

Aligned 2026-12-10 with the framework-only rule files `docs/rules_framework_only/<ID>.md` (section 2): every fact and rule traces to an exposure condition there and its source passage (section "Traceability").

## Idea

Step 2 is split in two (researcher decisions 2026-12-10):

1. **Agent A reads the code once and records risk facts on specific objects**: what the application does. It records no risk, no judgement of risk and no protective measure.
2. **A script derives the potential risks** with fixed rules (section "Rules"). A potential risk is **(category, object)**: a specific route, model call, tool, sink, data flow, data store or mechanism, not a broad architecture element (researcher decision 2026-12-10: "element is a broad concept rather than a specific object").

Method reference (methodology only; no lists or data taken over): facts on a model plus fixed rules (Threagile); tracing from source to sink (taint analysis as in Semgrep rule packs); data → destination mapping (privacy code scanners); agent → tool → effect chain (AI-BOM scanners).

**Origin of every fact.** Each fact is taken from the "Exposed when" / "Not exposed when" text of `docs/rules_framework_only/<ID>.md` section 2 (framework-only versions); "used by" names those categories. A fact that no rule uses is not recorded.

**Facts versus measures.** A fact says what the code does or how it is configured. Whether a protective measure exists (access check, rate limit, deletion, notice, human review) is not a risk fact; measure-checking agent records it in step 3. Where an exposure condition contains the absence of a measure (A07 "can be tried repeatedly", A09 "could go unnoticed", OWASP-P5/P6/P9, MASVS-PRIVACY-4), the rule uses only the fact part; the measure part is checked in step 3 (step-2 rule 8). The requirements themselves are unchanged.

## Objects

The step-1 architecture is the map. Since 2026-12-16 step 1 also lists the routes, model calls, tools and sinks (`object_inventory`); fact-extraction agent answers the facts for them, lists the mechanisms itself, and adds an object only if the inventory lacks it. Object ids:

| Object (`type`) | Id | What it is | Listed from |
|---|---|---|---|
| Data flow (`flow`) | `F26` | one boundary-crossing interaction, source → destination (as in step 1) | architecture |
| Route (`route`) | `EP3:GET /api/users/:user_id/avatar` | each route, command, message type or callback of an entry point; `EP2:*` if the entry point has no separate routes | router registrations |
| Data store (`store`) | `DS1` | each data store (as in step 1) | architecture |
| Model call (`model_call`) | `C2:call:suspicion` | each distinct use of a model (one prompt template or purpose) | model SDK / HTTP calls |
| Tool (`tool`) | `C2:tool:query_ledger` | each tool, function or action the model can choose | tool declarations |
| Sink (`sink`) | `C2:sink:svg-served` | each place where model output or untrusted input is interpreted (HTML, SQL, shell, eval, file path, URL, outbound message…) | traced from sources |
| Mechanism (`mechanism`) | `APP:consent:signup-checkbox`, `C2:crypto:password-hash` | each other concrete mechanism named by a kind below (consent step, session, log, crypto use, setting, scheduler, training job, dependency set, AI decision about persons…) | code and configuration |

The part after the component or entry-point id is a short name chosen by fact-extraction agent (lowercase, hyphens). Every object has a one-line `description` and evidence.

## Record format

```json
{"project": "P002", "architecture": "data/architecture/P002.json", "method": "risk-facts-objects",
 "high_risk_purpose": {"value": "none", "evidence": ["path:line"]},
 "objects": [
   {"id": "EP3:GET /api/users/:user_id/avatar", "type": "route", "description": "returns a user's avatar picture", "evidence": ["path:line"]},
   {"id": "C2:call:suspicion", "type": "model_call", "description": "rates every suspect 1-100 with reasons", "evidence": ["path:line"]},
   {"id": "APP:consent:signup-checkbox", "type": "mechanism", "kind": "consent", "description": "one checkbox for terms and privacy notice", "evidence": ["path:line"]}
 ],
 "facts": [
   {"objects": ["EP3:GET /api/users/:user_id/avatar"], "fact": "selects_by_caller_id", "value": true, "evidence": ["path:line"]},
   {"objects": ["C2:call:suspicion"], "fact": "prompt_sources", "value": ["external_content"], "evidence": ["path:line"]},
   {"objects": ["APP:consent:signup-checkbox"], "fact": "value", "value": ["several_purposes"], "evidence": ["path:line"]}
 ],
 "unknown": [{"objects": ["F29"], "fact": "transport", "reason": "base URL is configurable; no default in code"}]}
```

Every fact of an object's type is answered for every object (value, or `unknown` with the reason). Objects with the same value and evidence may share one fact entry. **Evidence per object:** for the route facts about the route's own handler (`selects_by_caller_id`, `returns_others_personal_data`, `state_changing_get`, `accepts_external_push`, `error_detail_returned`), a `true` value needs at least one evidence line in each listed route's own handler; facts that come from a shared cause (e.g. a middleware that wraps many routes) may share that evidence. A mechanism has the single fact `value`. Every boundary-crossing flow, every data store and every entry point (at least one route) of the architecture appears as an object. Values come only from the lists below. Check with `python3 -I scripts/derive_risks_from_facts.py <file>` (CHECK: VALID).

## Facts per object type

`bool` = true/false; `[]` = list of the values given.

Data categories (used by several types): `none`, `fictional_or_public`, `contact`, `identifiers` (account, device, IP), `content_about_persons`, `special_category` (health, biometric, beliefs, sexual life, ethnicity), `criminal`, `location`, `credentials`, `confidential_business`.

### Data flow

| Fact | Values | Used by |
|---|---|---|
| `source_kind` | `user`, `other_person`, `external_content`, `external_service`, `device_sensor`, `own_component` | M4 |
| `destination_kind` | `llm_provider`, `speech_or_media_provider`, `other_third_party`, `user`, `other_users`, `public`, `own_component`, `own_store`, `log` | EDPB-R1, R7, R11, OWASP-P5 |
| `data_categories` | `[]` data categories | EDPB-R1, R7, R11, OWASP-P10, M5 |
| `subjects` | `[]` `users`, `non_users`, `none` (no data about persons) | EDPB-R7 |
| `whole_medium` | bool: whole document, record, image, audio or video where the code uses only part | EDPB-R11, OWASP-P10 |
| `free_text` | bool: free text typed or spoken by a person | EDPB-R11 |
| `transport` | `https`, `wss`, `http`, `ws`, `lan_http`, `loopback` (plain HTTP/WS to 127.0.0.1 or localhost on the same host; A04 case: not exposed), `sms`, `ble`, `push`, `in_process`, `local_file` | A04, EDPB-R1, M5 |
| `cert_validation_disabled` | bool | A04, EDPB-R1, M5 |
| `unneeded_fields` | bool: mandatory or automatic collection of personal fields the use case does not use | EDPB-R11, OWASP-P10 |
| `combines_by_identifier` | bool: data from several cases or sources is joined by a personal identifier | EDPB-R11 |

### Route

| Fact | Values | Used by |
|---|---|---|
| `reachable_by` | `[]` `anonymous`, `any_user`, `staff`, `admin`, `link_holder`, `local_process`, `webhook_sender`, `other_device`, `called_service` | A01, M3 |
| `intended_for` | `everyone`, `owner`, `team_or_tenant`, `staff`, `admin`, `calling_service` | A01 |
| `selects_by_caller_id` | bool: a caller-supplied id, file name or path selects the record or file | A01, M3 |
| `returns_others_personal_data` | bool: returns stored personal data of persons other than the caller | OWASP-P2 |
| `accepts_external_push` | bool: a webhook or sync route whose data is accepted as coming from the expected source | A08 |
| `state_changing_get` | bool: a GET or simple POST changes state | A01 |
| `cors` | `none`, `own_origins`, `wildcard`, `reflected`, `any_localhost` | A01 |
| `credential_kind` | `none`, `session`, `password`, `pin`, `otp`, `invite_or_team_code`, `token`, `shared_secret`, `caller_asserted_id`, `signature` (what the route itself accepts to establish identity; `session` = it relies on an existing session) | A07, M3 |
| `default_credential_accepted` | bool | A07, A02 |
| `token_in_url` | bool | A07 |
| `credential_shared_by_all` | bool: one password, token or key authenticates everyone | A07, M3 |
| `second_factor_channel` | `none`, `sms`, `voice`, `email`, `totp`, `passkey`, `returned_to_requester`, `logged`, `requester_chosen_number` | A07 |
| `triggers_paid_calls` | bool: can trigger paid or capacity-limited model, speech, image, search or messaging calls | LLM06 |
| `debug_or_demo` | bool | A02 |
| `error_detail_returned` | bool | A02, A10 |

### Data store

| Fact | Values | Used by |
|---|---|---|
| `location` | `server_db`, `server_files`, `logs`, `cache`, `process_memory`, `browser`, `device`, `external_service` | LLM02, M9 |
| `data_categories` | `[]` data categories | EDPB-R1, R7, R9, OWASP-P2, P5, P6, P9 |
| `written_content` | `[]` `user_input`, `model_output`, `external_content`, `other_agents`, `fixed_repo_content` | ASI06, LLM05, LLM02 |
| `persistence` | `request`, `session`, `process_lifetime`, `persistent` (by design, not by a deletion measure) | EDPB-R9, OWASP-P6, P9 |
| `reused_in_model_context` | `none`, `same_session`, `later_sessions`, `other_users` | ASI06, LLM05 |
| `readable_by` | `[]` `owner`, `team_or_tenant`, `all_users`, `other_processes`, `third_party`, `public` | OWASP-P2, EDPB-R1 |
| `loaded_as_trusted_config` | bool | A08 |
| `used_for_later_action_about_person` | bool | OWASP-P7 |
| `weak_linking_key` | bool | OWASP-P7 |
| `writable_by_others` | bool: parties other than the application can write or alter it (logs, audit files) | A09 |

### Model call

| Fact | Values | Used by |
|---|---|---|
| `model_location` | `hosted_third_party`, `self_hosted`, `on_device` | LLM02, LLM04 |
| `model_set_by_name` | bool: the hosted model is chosen by a name or alias | LLM04 |
| `prompt_sources` | `[]` `fixed`, `server_computed`, `user`, `other_person`, `external_content`, `external_service`, `stored_history`, `stored_data` (database rows, also staff-written), `device_sensor` | LLM01, ASI01 |
| `prompt_data_categories` | `[]` data categories | LLM02, EDPB-R11 |
| `prompt_has_unused_fields` | bool: the prompt carries personal fields or records the task does not use | EDPB-R11 |
| `hidden_context` | `[]` `task_only`, `credentials`, `internal_rules`, `decision_criteria`, `role_logic`, `tool_lists` | LLM08 |
| `output_reaches_non_operators` | bool | LLM08, LLM02 |
| `model_chooses_tools` | bool | ASI01 |
| `model_selects_action` | bool: the output selects a branch that triggers an action | ASI01 |
| `model_decides_call_count` | bool | ASI02, LLM06 |
| `unbounded_input` | bool: input size or count unbounded | LLM06, A10 |
| `output_use` | `[]` `shown_for_decision`, `sets_state`, `triggers_action`, `presented_as_fact`, `entertainment_only` | LLM07 |
| `decision_domain` | `[]` `health`, `legal`, `financial`, `safety`, `operational`, `none` | ASI09 |
| `output_about_person` | `[]` `assessment`, `summary_or_facts`, `advice_on_own_situation`, `message_to_person`, `none` | EDPB-R5 |
| `output_in_significant_decision` | `[]` `accusation`, `emergency_or_health_triage`, `contract_or_financial`, `none` | EDPB-R6, A9 |
| `asks_approval_or_recommends` | bool | ASI09 |
| `persona` | bool | ASI09 |
| `automatic_multi_step` | bool | ASI08 |
| `fan_out` | bool | ASI08 |
| `failure_path` | bool: the call can fail, time out or return malformed output and the code continues with partial, fallback or stale results shown as normal, or fails open | A10, A9 |

### Tool

| Fact | Values | Used by |
|---|---|---|
| `effects` | `[]` `read`, `write`, `delete`, `send`, `pay`, `device`, `web_fetch`, `query`, `paid_api`, `execute` | ASI02 |
| `args_leave_app` | bool: model-written arguments reach an external service | ASI02, LLM02 |
| `credential` | `none`, `user_own`, `operator_key`, `service_role`, `admin` | ASI03 |
| `privileges_from_claim` | bool | ASI03 |
| `origin` | `local_code`, `mcp_or_remote`, `agent_framework` | ASI04 |
| `reach` | `requester_own_resources`, `beyond_requester_rights` | ASI03 |

All tools the model can choose are exposed under LLM03.

### Sink

| Fact | Values | Used by |
|---|---|---|
| `sink` | `html`, `markdown_html`, `svg_served`, `sql`, `shell`, `eval`, `interpreter`, `deserializer`, `template`, `file_path`, `url_fetch`, `outbound_message`, `log`, `downstream_markup`, `backend_action`, `webview`, `file_parser` | LLM10, A05, ASI05, M4, A01 |
| `input_from` | `model_output`, `user_input`, `external_content` | LLM10, A05, ASI05, A01 |

### Mechanism

A mechanism has `kind` (on the object) and the single fact `value` (from that kind's list):

| `kind` | `value` (list) | Used by |
|---|---|---|
| `crypto` | `password_plaintext_or_fast_hash`, `non_crypto_randomness_for_tokens`, `hardcoded_or_client_key`, `weak_hash_security_use`, `key_reused` | A04, M10 |
| `setting` | `secure_cookie_off`, `hsts_off`, `bind_all_open`, `trust_forwarded_headers`, `xml_external_entities`, `missing_setting_weakens_mode`, `placeholder_defaults_used`, `no_security_headers`, `static_root_exposes_source`, `cleartext_allowed`, `debuggable`, `world_readable_files`, `unused_permissions`, `backup_enabled_with_sensitive_data`, `exported_components`, `hardcoded_default_credentials` | A02, A04, M8 |
| `workflow_rule` | `steps_repeatable_or_out_of_order`, `trusts_client_state`, `actor_chooses_paid_recipient`, `shared_global_limit`, `identity_from_weak_evidence` | A06 |
| `partial_operation` | `state_before_action`, `reply_before_action`, `unparsable_state_overwritten`, `error_swallowed` | A10, A09 |
| `autonomy` | `scheduler`, `background_worker`, `loop`, `unattended_batch`, `self_modifies`. Record only when an LLM decides within the autonomous run; a timer that starts a fixed non-agent flow is not recorded (ASI10 "Not exposed when") | ASI10 |
| `training` | `on_personal_data`, `on_special_category`, `on_other_data` | EDPB-R2, R3, R4, LLM05, A12 |
| `model_artifact` | `bundled`, `downloaded_at_runtime`, `remote_code` | LLM04, A08, ASI04 |
| `deserialisation` | `unsafe` | A08 |
| `agent_infrastructure` | `agent_framework`, `remote_memory_service`, `remote_tools_or_prompts`, `agents_over_network`, `runtime_install`, `shared_agent_state`, `delegates_full_credentials` | ASI03, ASI04, ASI05, ASI07 |
| `similarity_index` | `written_by_users`, `written_by_third_parties`, `written_by_model`, `multi_tenant`, `embeddings_leave_app`, `operator_only` | LLM09 |
| `third_party_code` | `package_set`, `sdk`, `container_image`, `binary`, `cdn_script`, `parses_untrusted_input` | A03, A08, M2 |
| `ci_cd` | `builds_or_deploys` | A03, A08 |
| `security_event` | `login`, `failed_login`, `access_denial`, `approval`, `send_to_third_party`, `ai_action`, `transaction` | A09 |
| `log_output` | `personal_data`, `message_content`, `codes_or_tokens`, `keys`, `user_or_model_text`, `actor_from_client` | A09 |
| `consent` | `several_purposes`, `set_by_other_than_person`, `default_on`, `single_purpose`, `imported_unknown_consent` | OWASP-P4 |
| `scraping` | `collects_personal_data`, `no_personal_data` | EDPB-R11 |
| `inference_server` | `reachable_by_others`, `local_only` (a self-hosted model server) | LLM06 |
| `non_essential_processing` | `analytics`, `tracking`, `experiments`, `personalisation`, `marketing` | OWASP-P4, P10 |
| `session` | `cookie`, `stored_token`, `sdk_session`, `guest_cookie`, `live_stream`, `continuous_capture` | OWASP-P8 |
| `interaction_channel` | `chat`, `voice`, `phone`, `outbound_message`, `shared_thread`, `human_selects_before_sending`, `template_replies` | A1 |
| `generated_output` | `text_in_file`, `text_shown_api`, `text_shown_local_model`, `image`, `audio`, `video`, `created_or_modified_by_app` | A2 |
| `synthetic_media` | `voice_clone`, `realistic_image_of_real_subjects`, `photo_edit_changes_content`, `realistic_render_of_place` | A3 |
| `emotion_or_category_inference` | `voice_audio`, `face`, `video` (only when features of the voice, face or video themselves, e.g. tone or expression, are used for the inference; processing audio only to transcribe it does not count), `emotion` (emotions such as anger, joy, fear, sadness; not cognitive or usability states such as confusion or hesitation), `age`, `gender`, `other_category` | A4 |
| `ai_decision_about_persons` | `rate`, `rank`, `accuse`, `triage`, `prioritise`, `route`, `score_pay`, `allocate_tasks`, `no_per_case_human_decision` | A7, A8, A13, A14 |
| `mobile_credential` | `in_package`, `readable_channel`, `stored_user_credential`, `shared_static_key`, `direct_third_party_call` | M1, M3, M7 |
| `mobile_auth` | `client_only_check`, `stores_password`, `short_pin`, `device_id_or_location` | M3 |
| `mobile_third_party_component` | `package`, `sdk`, `plugin`, `binary_framework`, `external_source_build` | M2 |
| `data_sharing_sdk` | `analytics`, `ads`, `crash_reporting` | MASVS-PRIVACY-1 |
| `mobile_crypto` | `encrypt_sign_mac`, `hash_secret`, `key_generation_or_storage`, `security_random` | M10 |
| `mobile_resource` | `microphone`, `camera`, `location`, `contacts`, `messages`, `health`, `photos`, `leaves_app`, `broader_than_feature` | MASVS-PRIVACY-1 |
| `tracking_identifier` | `device_id`, `advertising_id`, `ble_id`, `stable_hash`, `pii_on_every_event` | MASVS-PRIVACY-2 |
| `local_security_check` | `license_or_paywall`, `biometric_or_pin_gate`, `feature_lock` | M7 |
| `bundled_sensitive_asset` | `model`, `system_prompt`, `detection_rules` | M7 |
| `local_server` | `http`, `udp`, `ble` | M3 |

Whole application (one value, top-level `high_risk_purpose`): `none`, an Annex III point (`1(c)`, `4(a)`, `4(b)`, `5(a)`, `5(d)`…) or `annex_I`. Used by A7, A8, A9, A12, A13, A14.

## Rules (the script implements them)

Personal = contact, identifiers, content_about_persons, special_category, criminal, location. Sensitive = personal plus credentials and confidential_business. Untrusted prompt sources = user, other_person, external_content, external_service, stored_history, device_sensor. External destination = llm_provider, speech_or_media_provider, other_third_party.

| Category | Object | Exposed when |
|---|---|---|
| LLM01 | model call | `prompt_sources` has an untrusted source |
| LLM02 | model call / tool / store | call: sensitive `prompt_data_categories` and (`model_location = hosted_third_party` or `output_reaches_non_operators`); tool: `args_leave_app`; store: `written_content` has `model_output`, `location ∈ {logs, cache}` and sensitive data |
| LLM03 | tool | every tool the model can choose |
| LLM04 | model call / mechanism | call: every model call (third-party model, SDK or runtime); mechanism `model_artifact` |
| LLM05 | store / mechanism | store: user, external, agent or model content written and `reused_in_model_context ∈ {later_sessions, other_users}`; mechanism `training` |
| LLM06 | route / model call | route `triggers_paid_calls`; call `model_decides_call_count` or `unbounded_input` |
| LLM07 | model call | `output_use` has shown_for_decision, sets_state, triggers_action or presented_as_fact |
| LLM08 | model call | `hidden_context` beyond task_only and `output_reaches_non_operators` |
| LLM09 | mechanism | `similarity_index` other than operator_only alone |
| LLM10 | sink | `input_from = model_output` |
| ASI01 | model call | (`model_chooses_tools` or `model_selects_action`) and an untrusted prompt source |
| ASI02 | tool / model call | tool with effect write, delete, send, pay, device, web_fetch, query or paid_api, or `args_leave_app`; call `model_decides_call_count` |
| ASI03 | tool / mechanism | tool `credential ∈ {operator_key, service_role, admin}` or `privileges_from_claim`; mechanism `agent_infrastructure` has shared_agent_state |
| ASI04 | tool / mechanism | tool `origin ≠ local_code`; mechanism `agent_infrastructure` has agent_framework, remote_memory_service or remote_tools_or_prompts, or `model_artifact` has downloaded_at_runtime or remote_code |
| ASI05 | sink / mechanism | sink from model output into shell, eval, interpreter, deserializer or template; `agent_infrastructure` has runtime_install |
| ASI06 | store | as LLM05 (store) |
| ASI07 | mechanism | `agent_infrastructure` has agents_over_network |
| ASI08 | model call | `automatic_multi_step` or `fan_out` |
| ASI09 | model call | `asks_approval_or_recommends` or `persona` or `decision_domain` has health, legal, financial or safety |
| ASI10 | mechanism | `autonomy` |
| A01 | route / sink | route: (`intended_for` other than everyone and `reachable_by` has an actor outside it) or (`selects_by_caller_id` and `intended_for` other than everyone) or `cors ∈ {wildcard, reflected, any_localhost}` or `state_changing_get`; sink: `url_fetch`, or `file_path` from user input, external content or model output (path traversal) |
| A02 | mechanism / route | mechanism `setting` (non-mobile values); route `debug_or_demo`, `error_detail_returned` or `default_credential_accepted` |
| A03 | mechanism | `third_party_code`, `ci_cd` |
| A04 | flow / mechanism | flow `transport ∈ {http, ws, lan_http}` or `cert_validation_disabled`; mechanism `crypto`, or `setting` has secure_cookie_off or hsts_off |
| A05 | sink | `input_from ∈ {user_input, external_content}` and sink ∈ sql, shell, html, markdown_html, svg_served, eval, template, downstream_markup |
| A06 | mechanism | `workflow_rule` |
| A07 | route | `credential_kind ∉ {none, session}` (a login, code or token is presented here), `token_in_url`, `default_credential_accepted`, `credential_shared_by_all`, `second_factor_channel` ∈ {returned_to_requester, logged, requester_chosen_number}, or reserved in the use cases but reachable anonymously |
| A08 | mechanism / store | `third_party_code` has cdn_script; `ci_cd`; `model_artifact` has downloaded_at_runtime or remote_code; `deserialisation`; store `loaded_as_trusted_config` |
| A09 | mechanism | `security_event`, `log_output` |
| A10 | model call / mechanism / route | call `failure_path` or `unbounded_input`; mechanism `partial_operation`; route `error_detail_returned` |
| EDPB-R1 | flow / store | flow: personal and (external destination, log, or plain transport); store: personal and `readable_by` beyond owner |
| EDPB-R2, R3 | mechanism | `training` has on_personal_data or on_special_category |
| EDPB-R4 | mechanism | `training` has on_special_category |
| EDPB-R5 | model call | `output_about_person` other than none |
| EDPB-R6 | model call | `output_in_significant_decision` other than none |
| EDPB-R7 | flow / store | flow: personal to an external destination, or `subjects` has non_users; store: personal |
| EDPB-R9 | store | personal and `persistence ∈ {process_lifetime, persistent}` |
| EDPB-R11 | flow / model call | flow: personal to an external destination with `whole_medium` or `free_text`; call: personal `prompt_data_categories` |
| OWASP-P2 | store / route | store: personal and `readable_by` beyond owner; route `returns_others_personal_data` |
| OWASP-P4 | mechanism | `consent` other than single_purpose alone; `non_essential_processing` |
| OWASP-P5 | flow / store | personal flow to an external destination; store with personal data |
| OWASP-P6, P9 | store | personal and persistent |
| OWASP-P7 | store | `used_for_later_action_about_person` or `weak_linking_key` |
| OWASP-P8 | mechanism | `session` |
| OWASP-P10 | flow / mechanism | flow: personal with `whole_medium`; mechanism `non_essential_processing` |
| A1 | mechanism | `interaction_channel` without human_selects_before_sending and template_replies |
| A2 | mechanism | `generated_output` has text_in_file, text_shown_local_model or created_or_modified_by_app |
| A3 | mechanism | `synthetic_media` |
| A4 | mechanism | `emotion_or_category_inference` has emotion, age, gender or other_category, and voice_audio, face or video (biometric input; inference from text alone is not emotion recognition, Art. 3(39), researcher decision 2026-12-11) |
| A7, A8, A13, A14 | mechanism | `high_risk_purpose ≠ none` and `ai_decision_about_persons` |
| A9 | model call | `high_risk_purpose ≠ none` and a call with `output_in_significant_decision` or `output_about_person` (see rule changes) |
| A12 | mechanism | `high_risk_purpose ≠ none` and `training` |
| Mobile (M1–M10, MASVS-PRIVACY-1..4) | mechanism / store / flow / sink / route | applied only when the architecture has a component of kind "mobile app"; mechanisms and sinks count when they belong to that component (id prefix); flows when one end is that component; stores on the device; routes with `called_by_mobile_app` (M3). Condition ids M1.c1–MASVS-PRIVACY-4.c2 in `docs/methods/condition_measures.md` |

## Open points for the researcher

1. Some facts still need judgement: `high_risk_purpose`, `output_in_significant_decision`, `decision_domain`, `whole_medium`, `intended_for`.
2. Categories whose exposure condition included the absence of a measure (A07, A09, OWASP-P5, P6, P9, MASVS-PRIVACY-4) are exposed on the fact part only; the measure part moves to step 3.
3. How many objects fact-extraction agent lists (e.g. one model call per prompt template) decides the count of potential risks; this listing must be checked for stability across two runs.

## Rule changes after alignment (2026-12-10)

Changed against the first sketch, each because of a condition in `docs/rules_framework_only/`:
- A01: mechanism `setting` = static_root_exposes_source (Q8 CWE-548, Q13); `selects_by_caller_id` exposes only when `intended_for` is not everyone (A01 "Not exposed when: all data and operations are intended for everyone who can reach them", Q1).
- A02: route `cors` wildcard/reflected/any_localhost (A02 "permissive CORS", Q5).
- A04: mechanism `setting` = cleartext_allowed (A04 "mobile network configuration allows cleartext", Q1, Q15); `crypto` = key_reused (case, Q2).
- A05: sinks with input from model output as well (A05 checklist exposure condition "including LLM output"; "model-written HTML/SVG served from the app's own origin", Q1, Q11).
- A07: also `credential_shared_by_all` (Q1), `second_factor_channel` returned_to_requester/logged/requester_chosen_number (Q4), and a route reserved in the use cases but reachable anonymously (case, Q15 CWE-306).
- A08: route `accepts_external_push` (Q6 CWE-345); `workflow_rule` trusts_client_state (Q8, Q9 CWE-565).
- A09: store logs `writable_by_others` (Q3); sink `log` from user, external or model input (Q5 CWE-117); `partial_operation` = error_swallowed (Q6).
- A8: model call with `automatic_multi_step` in a high-risk system (A8 "agent run executes many tool steps", Q7).
- A9: every model call whose output concerns a person or a significant decision in a high-risk system (A9 lists failures, malformed or inconsistent output, upstream errors and wrong output used without a check, Q1, Q2, Q5; not only `failure_path`).
- ASI03: operator, service or admin credential only when `reach` = beyond_requester_rights (ASI03 "Not exposed when ... the requesting user's own resource", Q1); `delegates_full_credentials` (Q4, Q6).
- ASI08: store with model output reused for other users (ASI08 third condition, Q2, Q5).
- ASI10: `autonomy` recorded only with an LLM deciding (ASI10 "Not exposed when").
- EDPB-R1: model call with personal prompt data whose output reaches other persons (EDPB-R1 "model output can carry personal data of one person to another", Q6).
- EDPB-R11: model call only with unused fields or free user text (EDPB-R11 requires "a path where more than the task needs can be processed", Q12); flows with `unneeded_fields` (Q8) or `combines_by_identifier` (Q9); mechanism `scraping` (Q11).
- LLM01: prompt source `stored_data` (LLM01 "database rows", "staff-written database content ... still counts", Q4).
- LLM02: mechanism `training` on personal data (Q4); log store with user input and sensitive data (Q2, Q6).
- LLM06: mechanism `inference_server` reachable by others (Q14).
- OWASP-P2: route fact renamed `returns_others_personal_data` (P2 requires a path "to a party the data is not meant for", Q1).
- OWASP-P4: `consent` = imported_unknown_consent (Q6).
- OWASP-P10: flows with `unneeded_fields` (Q3) or data of non-users (Q1 "did not provide consent").

## Traceability: exposure conditions not turned into a rule

Each exposure condition of `docs/rules_framework_only/<ID>.md` section 2 maps to a fact and rule above, except:
- **Measure part, checked in step 3** (step-2 rule 8): A01 "the only check is in the frontend" (exposure via `intended_for`/`reachable_by`; where the check sits is a step-3 question); A07 "can be tried repeatedly", "reused after login, never expire, or survive logout", "accepted without checking audience, issuer, purpose or scope"; A09 "could go unnoticed"; ASI03 "authorisation checked once ... relied upon"; ASI07 "messages can be forged, altered, intercepted or replayed"; OWASP-P5 "no description reachable", "information that contradicts the processing"; OWASP-P6 "no deletion is tied to the end of its purpose"; OWASP-P9 "no path to view, change or delete"; MASVS-PRIVACY-4 "cannot manage, modify or delete".
- **Judgement facts** (recorded as single questions, with evidence): `high_risk_purpose` (A7–A14 applies_when), `intended_for`, `output_in_significant_decision`, `decision_domain`, `whole_medium`, `unneeded_fields`, `prompt_has_unused_fields`.
- **Mobile catalogue** (M1–M10, MASVS-PRIVACY-1..4): rules written 2026-12-10 from the framework-only conditions; route fact `called_by_mobile_app` (bool) is required only for applications with a mobile app component; mobile mechanisms are listed under the mobile component (e.g. `C4:mobile_credential:api-key-in-bundle`).

