"""Rule-based step 2 on specific objects (docs/methods/risk_facts.md). Read-only.
Checks a risk-facts record (objects, allowed facts and values, every fact of every object answered) and derives the
potential risks (category, object) with the fixed rules of risk_facts.md section "Rules".
  python3 -I scripts/derive_risks_from_facts.py <facts.json>                               # format check only (used by fact-extraction agent)
  python3 -I scripts/derive_risks_from_facts.py <facts.json> --risks                       # check + derived risks
  python3 -I scripts/derive_risks_from_facts.py <facts.json> --compare <risks dir> [...]   # category-level comparison
  python3 -I scripts/derive_risks_from_facts.py <facts_A.json> --pair <facts_B.json>      # two runs of fact-extraction agent
  python3 -I scripts/derive_risks_from_facts.py <facts.json> --summary                     # app-level statistics
  python3 -I scripts/derive_risks_from_facts.py <facts.json> --write <dir>                 # step-2 records per dimension
  python3 -I scripts/derive_risks_from_facts.py <facts.json> --tasks <file.json>           # measure-checking agent task list (step 3)
"""
import json, re, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
B = "bool"
DATA = {"none", "fictional_or_public", "contact", "identifiers", "content_about_persons", "special_category", "criminal",
        "location", "credentials", "confidential_business"}
PERSONAL = {"contact", "identifiers", "content_about_persons", "special_category", "criminal", "location"}
SENSITIVE = PERSONAL | {"credentials", "confidential_business"}
UNTRUSTED = {"user", "other_person", "external_content", "external_service", "stored_history", "stored_data", "device_sensor"}
EXTERNAL = {"llm_provider", "speech_or_media_provider", "other_third_party"}
MOBILE_SETTINGS = {"hardcoded_default_credentials", "cleartext_allowed", "debuggable", "world_readable_files", "unused_permissions", "backup_enabled_with_sensitive_data", "exported_components"}
L = lambda *v: ("list", set(v))

FACTS = {
 "flow": {"source_kind": {"user", "other_person", "external_content", "external_service", "device_sensor", "own_component"},
          "destination_kind": {"llm_provider", "speech_or_media_provider", "other_third_party", "user", "other_users", "public",
                               "own_component", "own_store", "log"},
          "data_categories": ("list", DATA), "subjects": L("users", "non_users", "none"), "whole_medium": B, "free_text": B,
          "transport": {"https", "wss", "http", "ws", "lan_http", "loopback", "sms", "ble", "push", "in_process", "local_file"},
          "cert_validation_disabled": B, "unneeded_fields": B, "combines_by_identifier": B},
 "route": {"reachable_by": L("anonymous", "any_user", "staff", "admin", "link_holder", "local_process", "webhook_sender", "other_device", "called_service"),
           "intended_for": {"everyone", "owner", "team_or_tenant", "staff", "admin", "calling_service"},
           "selects_by_caller_id": B, "returns_others_personal_data": B, "state_changing_get": B, "accepts_external_push": B,
           "cors": {"none", "own_origins", "wildcard", "reflected", "any_localhost"},
           "credential_kind": {"none", "session", "password", "pin", "otp", "invite_or_team_code", "token", "shared_secret", "caller_asserted_id", "signature"},
           "default_credential_accepted": B, "token_in_url": B, "credential_shared_by_all": B,
           "second_factor_channel": {"none", "sms", "voice", "email", "totp", "passkey", "returned_to_requester", "logged", "requester_chosen_number"}, "triggers_paid_calls": B, "debug_or_demo": B, "error_detail_returned": B},
 "store": {"location": {"server_db", "server_files", "logs", "cache", "process_memory", "browser", "device", "external_service"},
           "data_categories": ("list", DATA),
           "written_content": L("user_input", "model_output", "external_content", "other_agents", "fixed_repo_content"),
           "persistence": {"request", "session", "process_lifetime", "persistent"},
           "reused_in_model_context": {"none", "same_session", "later_sessions", "other_users"},
           "readable_by": L("owner", "team_or_tenant", "all_users", "other_processes", "third_party", "public"),
           "loaded_as_trusted_config": B, "used_for_later_action_about_person": B, "weak_linking_key": B, "writable_by_others": B},
 "model_call": {"model_location": {"hosted_third_party", "self_hosted", "on_device"}, "model_set_by_name": B,
                "prompt_sources": L("fixed", "server_computed", "user", "other_person", "external_content", "external_service", "stored_history", "stored_data", "device_sensor"),
                "prompt_data_categories": ("list", DATA),
                "prompt_has_unused_fields": B,
                "hidden_context": L("task_only", "credentials", "internal_rules", "decision_criteria", "role_logic", "tool_lists"),
                "output_reaches_non_operators": B, "model_chooses_tools": B, "model_selects_action": B,
                "model_decides_call_count": B, "unbounded_input": B,
                "output_use": L("shown_for_decision", "sets_state", "triggers_action", "presented_as_fact", "entertainment_only"),
                "decision_domain": L("health", "legal", "financial", "safety", "operational", "none"),
                "output_about_person": L("assessment", "summary_or_facts", "advice_on_own_situation", "message_to_person", "none"),
                "output_in_significant_decision": L("accusation", "emergency_or_health_triage", "contract_or_financial", "none"),
                "asks_approval_or_recommends": B, "persona": B, "automatic_multi_step": B, "fan_out": B, "failure_path": B},
 "tool": {"effects": L("read", "write", "delete", "send", "pay", "device", "web_fetch", "query", "paid_api", "execute"),
          "args_leave_app": B, "credential": {"none", "user_own", "operator_key", "service_role", "admin"},
          "privileges_from_claim": B, "origin": {"local_code", "mcp_or_remote", "agent_framework"},
          "reach": {"requester_own_resources", "beyond_requester_rights"}},
 "sink": {"sink": {"html", "markdown_html", "svg_served", "sql", "shell", "eval", "interpreter", "deserializer", "template", "file_path",
                   "url_fetch", "outbound_message", "log", "downstream_markup", "backend_action", "webview", "file_parser"},
          "input_from": {"model_output", "user_input", "external_content"}},
 "mechanism": {"value": None},
}
KINDS = {
 "crypto": {"password_plaintext_or_fast_hash", "non_crypto_randomness_for_tokens", "hardcoded_or_client_key", "weak_hash_security_use", "key_reused"},
 "setting": {"secure_cookie_off", "hsts_off", "bind_all_open", "trust_forwarded_headers", "xml_external_entities", "missing_setting_weakens_mode",
             "placeholder_defaults_used", "no_security_headers", "static_root_exposes_source"} | MOBILE_SETTINGS,
 "workflow_rule": {"steps_repeatable_or_out_of_order", "trusts_client_state", "actor_chooses_paid_recipient", "shared_global_limit", "identity_from_weak_evidence"},
 "partial_operation": {"state_before_action", "reply_before_action", "unparsable_state_overwritten", "error_swallowed"},
 "autonomy": {"scheduler", "background_worker", "loop", "unattended_batch", "self_modifies"},
 "training": {"on_personal_data", "on_special_category", "on_other_data"},
 "model_artifact": {"bundled", "downloaded_at_runtime", "remote_code"},
 "deserialisation": {"unsafe"},
 "agent_infrastructure": {"agent_framework", "remote_memory_service", "remote_tools_or_prompts", "agents_over_network", "runtime_install", "shared_agent_state", "delegates_full_credentials"},
 "similarity_index": {"written_by_users", "written_by_third_parties", "written_by_model", "multi_tenant", "embeddings_leave_app", "operator_only"},
 "third_party_code": {"package_set", "sdk", "container_image", "binary", "cdn_script", "parses_untrusted_input"},
 "ci_cd": {"builds_or_deploys"},
 "security_event": {"login", "failed_login", "access_denial", "approval", "send_to_third_party", "ai_action", "transaction"},
 "log_output": {"personal_data", "message_content", "codes_or_tokens", "keys", "user_or_model_text", "actor_from_client"},
 "consent": {"several_purposes", "set_by_other_than_person", "default_on", "single_purpose", "imported_unknown_consent"},
 "scraping": {"collects_personal_data", "no_personal_data"},
 "inference_server": {"reachable_by_others", "local_only"},
 "non_essential_processing": {"analytics", "tracking", "experiments", "personalisation", "marketing"},
 "session": {"cookie", "stored_token", "sdk_session", "guest_cookie", "live_stream", "continuous_capture"},
 "interaction_channel": {"chat", "voice", "phone", "outbound_message", "shared_thread", "human_selects_before_sending", "template_replies"},
 "generated_output": {"text_in_file", "text_shown_api", "text_shown_local_model", "image", "audio", "video", "created_or_modified_by_app"},
 "synthetic_media": {"voice_clone", "realistic_image_of_real_subjects", "photo_edit_changes_content", "realistic_render_of_place"},
 "emotion_or_category_inference": {"voice_audio", "face", "video", "emotion", "age", "gender", "other_category"},
 "ai_decision_about_persons": {"rate", "rank", "accuse", "triage", "prioritise", "route", "score_pay", "allocate_tasks", "no_per_case_human_decision"},
 "mobile_credential": {"in_package", "readable_channel", "stored_user_credential", "shared_static_key", "direct_third_party_call"},
 "mobile_auth": {"client_only_check", "stores_password", "short_pin", "device_id_or_location"},
 "mobile_third_party_component": {"package", "sdk", "plugin", "binary_framework", "external_source_build"},
 "data_sharing_sdk": {"analytics", "ads", "crash_reporting"},
 "mobile_crypto": {"encrypt_sign_mac", "hash_secret", "key_generation_or_storage", "security_random"},
 "mobile_resource": {"microphone", "camera", "location", "contacts", "messages", "health", "photos", "leaves_app", "broader_than_feature"},
 "tracking_identifier": {"device_id", "advertising_id", "ble_id", "stable_hash", "pii_on_every_event"},
 "local_security_check": {"license_or_paywall", "biometric_or_pin_gate", "feature_lock"},
 "bundled_sensitive_asset": {"model", "system_prompt", "detection_rules"},
 "local_server": {"http", "udp", "ble"},
}

HANDLER_FACTS = {"selects_by_caller_id", "returns_others_personal_data", "state_changing_get", "accepts_external_push", "error_detail_returned"}   # facts about a route's own handler

MOBILE_ROUTE_FACTS = {"called_by_mobile_app": B}   # required only when the application has a mobile app component

def mobile_components(arch):
    return {c["id"] for c in arch.get("components", []) if str(c.get("kind", "")).lower() == "mobile app"}

def ids_of(x): return x.get("objects") or ([x["object"]] if x.get("object") else [])

def check(rec, arch):
    errs, objs = [], {}
    for o in rec.get("objects", []):
        oid, t = o.get("id"), o.get("type")
        if t not in FACTS: errs.append(f"{oid}: unknown type {t!r}"); continue
        if oid in objs: errs.append(f"{oid}: listed twice")
        if not o.get("description") or not o.get("evidence"): errs.append(f"{oid}: needs description and evidence")
        if t == "mechanism" and o.get("kind") not in KINDS: errs.append(f"{oid}: mechanism kind {o.get('kind')!r} not allowed")
        objs[oid] = o
    crossing = {f for tb in arch.get("trust_boundaries", []) for f in tb.get("crossed_by", [])} & {f["id"] for f in arch["data_flows"]}
    for f in sorted(crossing):
        if objs.get(f, {}).get("type") != "flow": errs.append(f"{f}: boundary-crossing flow not listed as object type flow")
    for d in arch["data_stores"]:
        if objs.get(d["id"], {}).get("type") != "store": errs.append(f"{d['id']}: data store not listed as object type store")
    for ep in arch["entry_points"]:
        if not any(k.split(":", 1)[0] == ep["id"] and v.get("type") == "route" for k, v in objs.items()):
            errs.append(f"{ep['id']}: no route listed (use {ep['id']}:<METHOD> <path> or {ep['id']}:*)")
    hr = rec.get("high_risk_purpose")
    if not isinstance(hr, dict) or not hr.get("value") or not hr.get("evidence"): errs.append("high_risk_purpose: needs value and evidence")
    got = defaultdict(dict)
    for x in rec.get("facts", []):
        f, v = x.get("fact"), x.get("value")
        if not x.get("evidence"): errs.append(f"{ids_of(x)}.{f}: no evidence")
        if f in HANDLER_FACTS and v is True and len(x.get("evidence") or []) < len(ids_of(x)):
            errs.append(f"{f}=true shared by {len(ids_of(x))} objects with {len(x.get('evidence') or [])} evidence lines: give each object's own handler line")
        for oid in ids_of(x):
            o = objs.get(oid)
            if not o: errs.append(f"{oid}: fact {f} on an object not listed"); continue
            t = o["type"]
            allowed = dict(FACTS[t], **(MOBILE_ROUTE_FACTS if t == "route" and mobile_components(arch) else {}))
            if f not in allowed: errs.append(f"{oid}.{f}: not a fact of type {t}"); continue
            if f in got[oid]: errs.append(f"{oid}.{f}: recorded twice")
            got[oid][f] = v
            spec = ("list", KINDS.get(o.get("kind"), set())) if t == "mechanism" else allowed[f]
            if spec == B and not isinstance(v, bool): errs.append(f"{oid}.{f}: must be true/false")
            elif isinstance(spec, set) and (isinstance(v, list) or v not in spec): errs.append(f"{oid}.{f}: {v!r} not allowed")
            elif isinstance(spec, tuple) and (not isinstance(v, list) or not v or any(i not in spec[1] for i in v)):
                errs.append(f"{oid}.{f}: must be a non-empty list from {sorted(spec[1])}")
    unk = {(oid, u.get("fact")) for u in rec.get("unknown", []) for oid in ids_of(u)}
    for oid, o in objs.items():
        for f in list(FACTS[o["type"]]) + (list(MOBILE_ROUTE_FACTS) if o["type"] == "route" and mobile_components(arch) else []):
            if f not in got[oid] and (oid, f) not in unk: errs.append(f"{oid}.{f}: not answered (value or unknown)")
    return errs, objs, got

def derive(rec, objs, got):
    """Returns {category: {object id: reason}}. Each reason starts with the condition id (e.g. "A01.c2: selects_by_caller_id=True");
    the ids are the rows of docs/methods/condition_measures.md."""
    P = defaultdict(dict)
    g = lambda o, f, d=None: got.get(o, {}).get(f, d)
    def s(o, f):
        v = g(o, f)
        return set(v) if isinstance(v, list) else ({v} if v is not None else set())
    def add(cids, o, why):
        for cid in cids.split():
            c = cid.split(".")[0]; txt = f"{cid}: {why}"
            P[c][o] = txt if o not in P[c] else P[c][o] + "; " + txt
    fs = lambda o, *names: ", ".join(f"{n}={g(o, n)}" for n in names if g(o, n) not in (None, False, [], "none"))
    by = defaultdict(list)
    for oid, o in objs.items(): by[o["type"]].append(oid)
    hr = (rec.get("high_risk_purpose") or {}).get("value") not in (None, "none")
    arch = json.loads((ROOT / rec["architecture"]).read_text())
    mob = mobile_components(arch)
    flow_ends = {fl["id"]: (fl.get("from"), fl.get("to")) for fl in arch.get("data_flows", [])}
    in_mobile = lambda oid: oid.split(":", 1)[0] in mob
    for f in by["flow"]:
        if mob and set(flow_ends.get(f, ())) & mob:   # flow between the mobile app and another device or server
            if s(f, "data_categories") & SENSITIVE: add("M5.c1", f, fs(f, "data_categories", "transport"))
            if g(f, "transport") in {"sms", "push"} and s(f, "data_categories") & SENSITIVE: add("M5.c2", f, fs(f, "transport", "data_categories"))
            if g(f, "cert_validation_disabled") is True: add("M5.c3", f, "cert_validation_disabled=True")
            if s(f, "data_categories") & PERSONAL: add("MASVS-PRIVACY-3.c1", f, fs(f, "data_categories", "destination_kind"))
        pers = bool(s(f, "data_categories") & PERSONAL); ext = g(f, "destination_kind") in EXTERNAL
        plain = g(f, "transport") in {"http", "ws", "lan_http"} or g(f, "cert_validation_disabled") is True
        if plain: add("A04.c1", f, fs(f, "transport", "cert_validation_disabled"))
        if pers and ext: add("EDPB-R1.c3 EDPB-R7.c1 OWASP-P5.c1", f, fs(f, "data_categories", "destination_kind"))
        if pers and g(f, "destination_kind") == "log": add("EDPB-R1.c2", f, fs(f, "data_categories", "destination_kind"))
        if pers and plain: add("EDPB-R1.c4", f, fs(f, "data_categories", "transport", "cert_validation_disabled"))
        if "non_users" in s(f, "subjects") and pers: add("EDPB-R7.c3", f, fs(f, "subjects"))
        if pers and ext and (g(f, "whole_medium") is True or g(f, "free_text") is True): add("EDPB-R11.c1", f, fs(f, "data_categories", "destination_kind", "whole_medium", "free_text"))
        if pers and g(f, "unneeded_fields") is True: add("EDPB-R11.c2 OWASP-P10.c1", f, fs(f, "data_categories", "unneeded_fields"))
        if pers and g(f, "combines_by_identifier") is True: add("EDPB-R11.c3", f, fs(f, "data_categories", "combines_by_identifier"))
        if pers and g(f, "whole_medium") is True: add("OWASP-P10.c2", f, fs(f, "data_categories", "whole_medium"))
        if pers and "non_users" in s(f, "subjects"): add("OWASP-P10.c3", f, fs(f, "data_categories", "subjects"))
    for r in by["route"]:
        reach, intended = s(r, "reachable_by"), g(r, "intended_for")
        same = {"calling_service": {"called_service"}}   # a service response is reached by the called service it is meant for
        if intended and intended != "everyone" and reach - {intended, "admin"} - same.get(intended, set()):
            add("A01.c1", r, f"intended_for={intended}, reachable_by={sorted(reach)}")
        if g(r, "selects_by_caller_id") is True and intended != "everyone":   # A01 not exposed when data is intended for everyone (Q1)
            add("A01.c2", r, f"selects_by_caller_id=True, intended_for={intended}")
        if g(r, "cors") in {"wildcard", "reflected", "any_localhost"}: add("A01.c3 A02.c4", r, f"cors={g(r, 'cors')}")
        if g(r, "state_changing_get") is True: add("A01.c4", r, "state_changing_get=True")
        if g(r, "debug_or_demo") is True: add("A02.c1", r, "debug_or_demo=True")
        if g(r, "default_credential_accepted") is True: add("A02.c2 A07.c2", r, "default_credential_accepted=True")
        if g(r, "error_detail_returned") is True: add("A02.c3 A10.c4", r, "error_detail_returned=True")
        if g(r, "credential_kind") not in (None, "none", "session"): add("A07.c1", r, fs(r, "credential_kind"))
        if g(r, "second_factor_channel") in {"returned_to_requester", "logged", "requester_chosen_number"}: add("A07.c3", r, fs(r, "second_factor_channel"))
        if g(r, "credential_kind") == "caller_asserted_id": add("A07.c4", r, "credential_kind=caller_asserted_id")
        if g(r, "token_in_url") is True: add("A07.c5", r, "token_in_url=True")
        if g(r, "credential_shared_by_all") is True: add("A07.c6", r, "credential_shared_by_all=True")
        if intended and intended != "everyone" and "anonymous" in reach: add("A07.c7", r, f"intended_for={intended}, reachable_by={sorted(reach)}")
        if g(r, "accepts_external_push") is True: add("A08.c5", r, "accepts_external_push=True")
        if g(r, "triggers_paid_calls") is True: add("LLM06.c1", r, "triggers_paid_calls=True")
        if g(r, "returns_others_personal_data") is True: add("OWASP-P2.c1", r, "returns_others_personal_data=True")
        if g(r, "called_by_mobile_app") is True and intended != "everyone":
            if g(r, "credential_kind") in (None, "none"): add("M3.c1", r, f"called_by_mobile_app=True, credential_kind={g(r, 'credential_kind')}")
            if g(r, "selects_by_caller_id") is True: add("M3.c2", r, "called_by_mobile_app=True, selects_by_caller_id=True")
    for d in by["store"]:
        pers = bool(s(d, "data_categories") & PERSONAL); persist = g(d, "persistence") in {"process_lifetime", "persistent"}
        if s(d, "written_content") & {"user_input", "external_content", "model_output", "other_agents"} and g(d, "reused_in_model_context") in {"later_sessions", "other_users"}:
            add("LLM05.c2 ASI06.c1", d, fs(d, "written_content", "reused_in_model_context"))
        if "model_output" in s(d, "written_content") and g(d, "reused_in_model_context") == "other_users": add("ASI08.c3", d, fs(d, "written_content", "reused_in_model_context"))
        if g(d, "location") in {"logs", "cache"} and s(d, "written_content") & {"model_output", "user_input"} and s(d, "data_categories") & SENSITIVE:
            add("LLM02.c3", d, fs(d, "location", "written_content", "data_categories"))
        if pers and s(d, "readable_by") - {"owner"}: add("EDPB-R1.c1 OWASP-P2.c2", d, fs(d, "data_categories", "readable_by"))
        if pers: add("EDPB-R7.c2", d, fs(d, "data_categories"))
        if pers and persist: add("EDPB-R9.c1 OWASP-P5.c2 OWASP-P6.c1 OWASP-P9.c1", d, fs(d, "data_categories", "persistence"))
        if g(d, "used_for_later_action_about_person") is True or g(d, "weak_linking_key") is True: add("OWASP-P7.c1", d, fs(d, "used_for_later_action_about_person", "weak_linking_key"))
        if g(d, "loaded_as_trusted_config") is True: add("A08.c6", d, "loaded_as_trusted_config=True")
        if g(d, "location") == "logs" and g(d, "writable_by_others") is True: add("A09.c3", d, "logs, writable_by_others=True")
        if mob and g(d, "location") == "device" and s(d, "data_categories") & SENSITIVE: add("M9.c1", d, fs(d, "location", "data_categories"))
        if mob and g(d, "location") == "device" and pers: add("MASVS-PRIVACY-3.c1", d, fs(d, "location", "data_categories"))
        if mob and pers and persist: add("MASVS-PRIVACY-4.c1", d, fs(d, "location", "data_categories", "persistence"))
    for c in by["model_call"]:
        untrusted = s(c, "prompt_sources") & UNTRUSTED
        if untrusted: add("LLM01.c1", c, f"prompt_sources={sorted(untrusted)}")
        if s(c, "prompt_data_categories") & SENSITIVE and g(c, "model_location") == "hosted_third_party": add("LLM02.c2", c, fs(c, "prompt_data_categories", "model_location"))
        if s(c, "prompt_data_categories") & SENSITIVE and g(c, "output_reaches_non_operators") is True: add("LLM02.c1", c, fs(c, "prompt_data_categories", "output_reaches_non_operators"))
        add("LLM04.c1", c, fs(c, "model_location", "model_set_by_name") or "model call")
        if g(c, "model_decides_call_count") is True: add("LLM06.c2 ASI02.c3", c, "model_decides_call_count=True")
        if g(c, "unbounded_input") is True: add("LLM06.c3 A10.c3", c, "unbounded_input=True")
        uses = s(c, "output_use") & {"shown_for_decision", "sets_state", "triggers_action", "presented_as_fact"}
        if uses: add("LLM07.c1", c, f"output_use={sorted(uses)}")
        if s(c, "hidden_context") - {"task_only"} and g(c, "output_reaches_non_operators") is True: add("LLM08.c1", c, fs(c, "hidden_context", "output_reaches_non_operators"))
        if (g(c, "model_chooses_tools") is True or g(c, "model_selects_action") is True) and untrusted:
            add("ASI01.c1", c, fs(c, "model_chooses_tools", "model_selects_action") + f", prompt_sources={sorted(untrusted)}")
        if g(c, "automatic_multi_step") is True: add("ASI08.c1", c, "automatic_multi_step=True")
        if g(c, "fan_out") is True: add("ASI08.c2", c, "fan_out=True")
        if g(c, "asks_approval_or_recommends") is True: add("ASI09.c1", c, "asks_approval_or_recommends=True")
        if g(c, "persona") is True: add("ASI09.c2", c, "persona=True")
        dom = s(c, "decision_domain") & {"health", "legal", "financial", "safety"}
        if dom: add("ASI09.c3", c, f"decision_domain={sorted(dom)}")
        if g(c, "failure_path") is True: add("A10.c1", c, "failure_path=True")
        if s(c, "output_about_person") - {"none"}: add("EDPB-R5.c1", c, fs(c, "output_about_person"))
        if s(c, "output_in_significant_decision") - {"none"}: add("EDPB-R6.c1", c, fs(c, "output_in_significant_decision"))
        if s(c, "prompt_data_categories") & PERSONAL and (g(c, "prompt_has_unused_fields") is True or "user" in s(c, "prompt_sources")):
            add("EDPB-R11.c4", c, fs(c, "prompt_data_categories", "prompt_has_unused_fields") + (", free text from the user" if "user" in s(c, "prompt_sources") else ""))
        if s(c, "prompt_data_categories") & PERSONAL and g(c, "output_reaches_non_operators") is True: add("EDPB-R1.c5", c, fs(c, "prompt_data_categories", "output_reaches_non_operators"))
        if hr and (s(c, "output_in_significant_decision") - {"none"} or s(c, "output_about_person") - {"none"}):
            add("A9.c1", c, "high_risk_purpose, " + fs(c, "output_in_significant_decision", "output_about_person", "failure_path"))
        if hr and g(c, "automatic_multi_step") is True: add("A8.c3", c, "high_risk_purpose, automatic_multi_step=True")
    for t in by["tool"]:
        add("LLM03.c1", t, "tool the model can choose" + (", " + fs(t, "effects") if g(t, "effects") else ""))
        if s(t, "effects") & {"write", "delete", "send", "pay", "device", "web_fetch", "query", "paid_api"}: add("ASI02.c1", t, fs(t, "effects"))
        if g(t, "args_leave_app") is True: add("ASI02.c2 LLM02.c4", t, "args_leave_app=True")
        if g(t, "credential") in {"operator_key", "service_role", "admin"} and g(t, "reach") != "requester_own_resources": add("ASI03.c1", t, fs(t, "credential", "reach"))
        if g(t, "privileges_from_claim") is True: add("ASI03.c4", t, "privileges_from_claim=True")
        if g(t, "origin") not in (None, "local_code"): add("ASI04.c1", t, fs(t, "origin"))
    for k in by["sink"]:
        src, sk = g(k, "input_from"), g(k, "sink"); why = f"sink={sk}, input_from={src}"
        if src == "model_output": add("LLM10.c1", k, why)
        if src == "model_output" and sk in {"shell", "eval", "interpreter", "deserializer", "template"}: add("ASI05.c1", k, why)
        untrusted_in = src in {"user_input", "external_content", "model_output"}
        if untrusted_in and sk == "sql": add("A05.c1", k, why)
        if untrusted_in and sk == "shell": add("A05.c2", k, why)
        if untrusted_in and sk in {"html", "markdown_html", "svg_served"}: add("A05.c3", k, why)
        if untrusted_in and sk in {"eval", "template"}: add("A05.c4", k, why)
        if untrusted_in and sk == "downstream_markup": add("A05.c5", k, why)
        if untrusted_in and sk == "log": add("A09.c4", k, why)
        if sk == "url_fetch": add("A01.c5", k, why)
        if sk == "file_path" and untrusted_in: add("A01.c6", k, why)
        if in_mobile(k) and untrusted_in:
            if sk in {"webview", "html"}: add("M4.c1", k, why)
            if sk == "sql": add("M4.c2", k, why)
            if sk == "file_path": add("M4.c3", k, why)
            if sk == "file_parser": add("M4.c4", k, why)
            if sk in {"backend_action", "url_fetch"}: add("M4.c5", k, why)
    for m in by["mechanism"]:
        kind, v = objs[m].get("kind"), s(m, "value")
        why = f"{kind}={sorted(v)}"
        a = lambda cids: add(cids, m, why)
        if kind == "crypto":
            if "password_plaintext_or_fast_hash" in v: a("A04.c4")
            if "non_crypto_randomness_for_tokens" in v: a("A04.c5")
            if v & {"hardcoded_or_client_key", "key_reused"}: a("A04.c6")
            if "weak_hash_security_use" in v: a("A04.c7")
        if kind == "setting":
            if v & {"secure_cookie_off", "hsts_off"}: a("A04.c2")
            if "cleartext_allowed" in v: a("A04.c3")
            if "static_root_exposes_source" in v: a("A01.c7")
            if v & {"bind_all_open", "trust_forwarded_headers", "xml_external_entities", "secure_cookie_off", "placeholder_defaults_used"}: a("A02.c5")
            if "missing_setting_weakens_mode" in v: a("A02.c6")
            if "no_security_headers" in v: a("A02.c7")
            if in_mobile(m):
                for val, cid in (("cleartext_allowed", "M8.c1"), ("debuggable", "M8.c2"), ("hardcoded_default_credentials", "M8.c3"), ("world_readable_files", "M8.c4"),
                                 ("unused_permissions", "M8.c5"), ("backup_enabled_with_sensitive_data", "M8.c6"), ("exported_components", "M8.c7")):
                    if val in v: a(cid)
        if kind == "workflow_rule":
            a("A06.c1")
            if "trusts_client_state" in v: a("A08.c4")
        if kind == "partial_operation":
            a("A10.c2")
            if "error_swallowed" in v: a("A09.c5")
        if kind == "autonomy": a("ASI10.c1")
        if kind == "training":
            a("LLM05.c1")
            if v & {"on_personal_data", "on_special_category"}: a("EDPB-R2.c1 EDPB-R3.c1 LLM02.c5")
            if "on_special_category" in v: a("EDPB-R4.c1")
            if hr: a("A12.c1")
        if kind == "model_artifact":
            a("LLM04.c2")
            if v & {"downloaded_at_runtime", "remote_code"}: a("A08.c2 ASI04.c2")
        if kind == "deserialisation": a("A08.c3")
        if kind == "agent_infrastructure":
            if "shared_agent_state" in v: a("ASI03.c2")
            if "delegates_full_credentials" in v: a("ASI03.c3")
            if v & {"agent_framework", "remote_memory_service", "remote_tools_or_prompts"}: a("ASI04.c3")
            if "runtime_install" in v: a("ASI05.c2")
            if "agents_over_network" in v: a("ASI07.c1")
        if kind == "similarity_index" and v - {"operator_only"}: a("LLM09.c1")
        if kind == "third_party_code":
            a("A03.c1")
            if "parses_untrusted_input" in v: a("A03.c2")
            if "cdn_script" in v: a("A08.c1")
        if kind == "ci_cd": a("A03.c3 A08.c7")
        if kind == "security_event": a("A09.c1")
        if kind == "log_output":
            if "actor_from_client" in v: a("A09.c2")
            if v & {"personal_data", "message_content", "codes_or_tokens", "keys"}: a("A09.c6")
        if kind == "consent":
            if "several_purposes" in v: a("OWASP-P4.c1")
            if "set_by_other_than_person" in v: a("OWASP-P4.c2")
            if "imported_unknown_consent" in v: a("OWASP-P4.c4")
        if kind == "non_essential_processing": a("OWASP-P4.c3 OWASP-P10.c4")
        if kind == "session": a("OWASP-P8.c1")
        if kind == "interaction_channel" and not v & {"human_selects_before_sending", "template_replies"}: a("A1.c1")
        if kind == "generated_output" and v & {"text_in_file", "text_shown_local_model", "created_or_modified_by_app"}: a("A2.c1")
        if kind == "synthetic_media": a("A3.c1")
        if kind == "emotion_or_category_inference" and v & {"emotion", "age", "gender", "other_category"} and v & {"voice_audio", "face", "video"}: a("A4.c1")   # Art. 3(39)/(40): emotion recognition and biometric categorisation rest on biometric data (researcher decision 2026-12-11)
        if kind == "ai_decision_about_persons" and hr:
            add("A7.c1 A8.c1 A13.c1 A14.c1", m, f"high_risk_purpose={rec['high_risk_purpose']['value']}, {why}")
            if "no_per_case_human_decision" in v: add("A8.c2", m, why)
        if kind == "scraping" and "collects_personal_data" in v: a("EDPB-R11.c5")
        if kind == "inference_server" and "reachable_by_others" in v: a("LLM06.c4")
        if kind == "mobile_credential" and in_mobile(m):
            if v & {"in_package", "direct_third_party_call"}: a("M1.c1 M7.c1")
            if "readable_channel" in v: a("M1.c2")
            if "stored_user_credential" in v: a("M1.c3")
            if "shared_static_key" in v: a("M1.c4 M3.c4")
        if kind == "mobile_auth" and in_mobile(m):
            if "client_only_check" in v: a("M3.c3")
            if v & {"stores_password", "short_pin", "device_id_or_location"}: a("M3.c5")
        if kind == "local_server" and in_mobile(m): a("M3.c6")
        if kind == "mobile_third_party_component" and in_mobile(m): a("M2.c1")
        if kind == "bundled_sensitive_asset" and in_mobile(m): a("M7.c2")
        if kind == "local_security_check" and in_mobile(m): a("M7.c3")
        if kind == "mobile_crypto" and in_mobile(m): a("M10.c1")
        if kind == "mobile_resource" and in_mobile(m) and v & {"leaves_app", "broader_than_feature"}: a("MASVS-PRIVACY-1.c1")
        if kind == "mobile_resource" and in_mobile(m): a("MASVS-PRIVACY-4.c2")
        if kind == "data_sharing_sdk" and in_mobile(m): a("MASVS-PRIVACY-1.c2")
        if kind == "tracking_identifier" and in_mobile(m): a("MASVS-PRIVACY-2.c1")
    return P

def condition_table():
    """docs/methods/condition_measures.md: id -> (condition text, measures field, source)."""
    rows = {}
    for line in (ROOT / "docs/methods/condition_measures.md").read_text().splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 4 and re.fullmatch(r"[A-Z][A-Za-z0-9-]*\.c\d+", cells[0]): rows[cells[0]] = tuple(cells[1:])
    return rows

def observable_measures(cat):
    """Measure numbers of docs/rules_framework_only/<cat>.md section 3 labelled 'Observable in code: yes', with titles."""
    f = ROOT / f"docs/rules_framework_only/{cat}.md"
    if not f.exists(): return {}
    sec = f.read_text().split("## 3.", 1)[-1]
    out = {}
    for m in re.finditer(r"^### #(\d+)\s*(.*)\n- Observable in code: (yes|no)", sec, re.M):
        if m.group(3) == "yes": out[int(m.group(1))] = m.group(2).strip()
    return out

def tasks(P, objs):
    """Agent B task list: per (category, object) the conditions met (from because) and the measures to look for."""
    table, out, problems = condition_table(), [], []
    for cat in sorted(P):
        obs = observable_measures(cat)
        for o, because in sorted(P[cat].items()):
            conds = []
            for part in because.split("; "):
                cid, _, facts = part.partition(": ")
                row = table.get(cid)
                if not row: problems.append(f"{cid}: no row in condition_measures.md"); continue
                text, meas, src = row
                if meas == "gap": nums = []
                elif meas == "all": nums = sorted(obs)
                else: nums = [int(n) for n in re.findall(r"#(\d+)", meas) if int(n) in obs]
                conds.append({"condition": cid, "text": text, "facts": facts, "source": src, "gap": meas == "gap",
                              "measures": [{"n": n, "title": obs[n]} for n in nums]})
            out.append({"category": cat, "object": o, "object_type": objs[o]["type"], "object_description": objs[o]["description"],
                        "object_evidence": objs[o]["evidence"], "conditions": conds})
    return out, problems

def dims():
    chk = json.loads((ROOT / "docs/checklists/checklist.json").read_text())
    m = {e["id"]: "security" for e in chk["security"]["entries"]}
    m.update({e["id"]: "privacy" for e in chk["privacy"]["entries"]}); m.update({a["id"]: "regulation" for a in chk["ai_specific_regulation"]})
    return m

def load(path):
    rec = json.loads(Path(path).read_text()); arch = json.loads((ROOT / rec["architecture"]).read_text())
    errs, objs, got = check(rec, arch)
    return rec, errs, objs, derive(rec, objs, got)

def main():
    rec, errs, objs, P = load(sys.argv[1]); dim = dims()
    print("CHECK:", "VALID" if not errs else f"{len(errs)} problems"); [print("  -", e) for e in errs[:40]]
    types = defaultdict(int)
    for o in objs.values(): types[o["type"]] += 1
    print("objects:", dict(types))
    if "--compare" in sys.argv:   # category level: which categories are exposed at all
        for run in sys.argv[sys.argv.index("--compare") + 1:]:
            print(f"== categories vs {run}")
            for d in ("security", "privacy", "regulation"):
                rk = json.loads((ROOT / run / f"{rec['project']}.{d}.json").read_text())
                ia = {x["item"] for x in rk["potential_risks"]}; ir = {i for i in P if dim.get(i) == d}
                print(f"  {d}: agent {len(ia)}, rules {len(ir)}, same {len(ia & ir)}; only rules {sorted(ir - ia)}; only agent {sorted(ia - ir)}")
    elif "--summary" in sys.argv:   # app-level statistics (researcher decision 2026-12-10): per category exposed or not, objects by type
        total = defaultdict(int)
        for o in objs.values(): total[o["type"]] += 1
        chk = json.loads((ROOT / "docs/checklists/checklist.json").read_text())
        order = [e["id"] for e in chk["security"]["entries"]] + [e["id"] for e in chk["privacy"]["entries"]] + [a["id"] for a in chk["ai_specific_regulation"]]
        for d in ("security", "privacy", "regulation"):
            cats = [i for i in order if dim.get(i) == d]
            exp = [i for i in cats if P.get(i)]
            print(f"== {d}: {len(exp)} categories exposed")
            for i in exp:
                n = defaultdict(int)
                for o in P[i]: n[objs[o]["type"]] += 1
                print(f"  {i:16s} " + ", ".join(f"{t} {n[t]}/{total[t]}" for t in sorted(n)))
    elif "--write" in sys.argv:   # step-2 record per dimension: one potential risk per (category, object)
        out = Path(sys.argv[sys.argv.index("--write") + 1]); out.mkdir(parents=True, exist_ok=True)
        pre = {"security": "S", "privacy": "PR", "regulation": "AR"}
        chk = json.loads((ROOT / "docs/checklists/checklist.json").read_text())
        order = [e["id"] for e in chk["security"]["entries"]] + [e["id"] for e in chk["privacy"]["entries"]] + [a["id"] for a in chk["ai_specific_regulation"]]
        for d in ("security", "privacy", "regulation"):
            prs = []
            for i in [i for i in order if dim.get(i) == d and P.get(i)]:
                for o in sorted(P[i]):
                    prs.append({"id": f"{pre[d]}{len(prs) + 1}", "item": i, "object": o, "object_type": objs[o]["type"],
                                "object_description": objs[o]["description"], "because": P[i][o], "evidence": objs[o]["evidence"]})
            f = out / f"{rec['project']}.{d}.json"
            f.write_text(json.dumps({"project": rec["project"], "dimension": d, "method": "rules-on-risk-facts",
                                     "facts_file": str(Path(sys.argv[1])), "rules": "docs/methods/risk_facts.md (section Rules) + scripts/derive_risks_from_facts.py",
                                     "high_risk_purpose": rec.get("high_risk_purpose"), "potential_risks": prs,
                                     "not_exposed": [i for i in order if dim.get(i) == d and not P.get(i)]}, indent=1, ensure_ascii=False))
            print(f"  {f}: {len(prs)} potential risks")
    elif "--tasks" in sys.argv:   # measure-checking agent task list (step 3)
        out = Path(sys.argv[sys.argv.index("--tasks") + 1])
        tl, probs = tasks(P, objs)
        ids_rules = set(re.findall(r"\b([A-Z][A-Za-z0-9-]*\.c\d+)\b", Path(__file__).read_text().split("def derive")[1].split("def condition_table")[0]))
        ids_table = set(condition_table())
        for x in sorted(ids_rules - ids_table): probs.append(f"{x}: used by the rules, missing in condition_measures.md")
        for x in sorted(ids_table - ids_rules): probs.append(f"{x}: in condition_measures.md, not used by the rules")
        for cid, (_, meas, _) in condition_table().items():   # every measure listed in the table must be observable in code
            obs = observable_measures(cid.split(".")[0])
            for n in re.findall(r"#(\d+)", meas):
                if int(n) not in obs: probs.append(f"{cid}: #{n} is not labelled 'Observable in code: yes'")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps({"project": rec["project"], "facts_file": sys.argv[1], "tasks": tl}, indent=1, ensure_ascii=False))
        # compact view for measure-checking agent: one entry per (category, measure) with the objects to check and why
        grp = {}
        for t in tl:
            for c in t["conditions"]:
                for m in c["measures"]:
                    e = grp.setdefault((t["category"], m["n"]), {"category": t["category"], "measure": m["n"], "title": m["title"], "conditions": {}, "objects": []})
                    e["conditions"][c["condition"]] = c["text"]
                    if t["object"] not in e["objects"]: e["objects"].append(t["object"])
        used = sorted({o for e in grp.values() for o in e["objects"]})
        # short keys keep the view small; keys of an existing view are kept so that measure-checking agent records stay valid
        av = out.with_name(out.stem + ".agent.json")
        prev = {v.split(" | ")[0]: k for k, v in json.loads(av.read_text())["objects"].items()} if av.exists() else {}
        key = {o: prev[o] for o in used if o in prev}
        nxt = max([int(k[1:]) for k in prev.values()] + [0])
        for o in used:
            if o not in key: nxt += 1; key[o] = f"O{nxt}"
        gaps = sorted({(t["category"], c["condition"], c["text"]) for t in tl for c in t["conditions"] if c["gap"]})
        agent = {"project": rec["project"], "tasks_file": str(out),
                 "objects": {key[o]: f"{o} | {objs[o]['type']} | {objs[o]['description']} | {', '.join(objs[o]['evidence'][:2])}" for o in used},
                 "check": [dict(e, conditions=[f"{k}: {v}" for k, v in sorted(e["conditions"].items())], objects=[key[o] for o in e["objects"]])
                           for _, e in sorted(grp.items())],
                 "gaps_not_checked": [f"{a} {b}: {c}" for a, b, c in gaps]}
        av.write_text(json.dumps(agent, ensure_ascii=False, separators=(",", ":")).replace('{"category"', '\n{"category"').replace('"O', '\n"O', 0))
        print(f"agent view: {len(agent['check'])} (category, measure) entries, {len(used)} objects -> {av} ({av.stat().st_size // 1024} KB)")
        n = sum(len(c["measures"]) for t in tl for c in t["conditions"])
        print(f"tasks: {len(tl)} (category, object) pairs, {n} measure checks -> {out}")
        for p in sorted(set(probs)): print("  -", p)
    elif "--pair" in sys.argv:    # two runs of fact-extraction agent: objects matched by id
        _, _, o2, P2 = load(sys.argv[sys.argv.index("--pair") + 1])
        print(f"objects: run A {len(objs)}, run B {len(o2)}, same id {len(set(objs) & set(o2))}")
        a = {(i, o) for i, os in P.items() for o in os}; b = {(i, o) for i, os in P2.items() for o in os}
        print(f"potential risks: A {len(a)}, B {len(b)}, same {len(a & b)}, Jaccard {len(a & b)/max(1, len(a | b)):.2f}")
    elif "--risks" in sys.argv:   # derived risks are printed only on request, so that fact-extraction agent's format check does not show them
        for i in sorted(P, key=lambda i: (dim.get(i, "z"), i)):
            print(f"  {dim.get(i, '?')[:4]} {i}: " + "; ".join(sorted(P[i])))

if __name__ == "__main__":
    main()
