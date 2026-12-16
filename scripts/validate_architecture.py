"""Validate one decomposition record (data/architecture/<project>.json). Read-only.
Usage: python3 -I scripts/validate_architecture.py data/architecture/P076.json
"""
import json, pathlib, re, sys

SECTIONS = {"use_cases": "UC", "components": "C", "external_dependencies": "ED", "entry_points": "EP", "exit_points": "XP",
            "assets": "AS", "data_stores": "DS", "trust_levels": "TL", "data_flows": "F", "trust_boundaries": "TB"}
ENUMS = {
    ("components", "kind"): {"web frontend", "backend API", "mobile app", "CLI", "MCP server", "worker", "other"},
    ("external_dependencies", "kind"): {"LLM provider", "local model server", "third-party API", "database service", "auth provider",
                                        "analytics/tracker", "agent framework/SDK", "MCP server", "platform API", "other"},
    ("external_dependencies", "location"): {"internet", "same machine", "device", "unknown"},
    ("assets", "category"): {"personal data", "special category personal data", "credential", "user content", "model",
                             "system prompt", "capability", "availability", "other"},
    ("data_stores", "kind"): {"database", "file", "log", "cache", "vector store", "agent memory", "browser storage", "device storage", "other"},
    ("data_flows", "untrusted_source"): {"user", "third party", "other website", "local process", "llm output", "none"},
}
PROC_KINDS = {"llm call", "tool execution", "output rendering", "storage write", "outbound send", "input capture"}
NO_EVIDENCE = {"trust_boundaries"}

OBJ_TYPES = {"route", "model_call", "tool", "sink"}

def check_inventory(r, ids):
    errs, seen, routed = [], set(), set()
    eps = {e["id"] for e in r["entry_points"]}
    comps = {c["id"] for c in r["components"]}
    for o in r["object_inventory"]:
        i, t = o.get("id", ""), o.get("type")
        if t not in OBJ_TYPES: errs.append(f"inventory {i!r}: invalid type {t!r}"); continue
        if i in seen: errs.append(f"inventory: duplicate object {i!r}")
        seen.add(i)
        head, _, rest = i.partition(":")
        if t == "route":
            if head not in eps or not rest: errs.append(f"inventory {i!r}: route id must be '<EP id>:<METHOD> <path>' or '<EP id>:*'")
            routed.add(head)
        elif head not in comps or not re.fullmatch({"model_call": r"call:[\w.\-]+", "tool": r"tool:[\w.\-]+", "sink": r"sink:[\w.\-]+"}[t], rest):
            errs.append(f"inventory {i!r}: expected '<component id>:{ {'model_call': 'call', 'tool': 'tool', 'sink': 'sink'}[t] }:<name>'")
        if not o.get("description"): errs.append(f"inventory {i!r}: no description")
        if not o.get("evidence"): errs.append(f"inventory {i!r}: no evidence")
    for e in eps - routed: errs.append(f"{e}: entry point has no route in object_inventory")
    return errs

def main(path):
    errs = []
    try:
        r = json.loads(pathlib.Path(path).read_text())
    except Exception as ex:
        return [f"invalid JSON: {ex}"]
    for k in ["project", "repo", "commit", "method", "summary", "deployment", "out_of_scope", "notes", *SECTIONS]:
        if k not in r: errs.append(f"missing top-level key: {k}")
    if errs: return errs
    if r["deployment"] not in {"local-only", "deployed", "deployable", "unknown"}:
        errs.append(f"invalid deployment {r['deployment']!r}")
    ids = {}
    for sec, pre in SECTIONS.items():
        for el in r[sec]:
            i = el.get("id", "")
            if not re.fullmatch(pre + r"\d+", i): errs.append(f"{sec}: bad id {i!r} (expected {pre}<n>)")
            if i in ids: errs.append(f"duplicate id {i}")
            ids[i] = sec
            if sec not in NO_EVIDENCE and not el.get("evidence"): errs.append(f"{i}: no evidence")
            for (s, f), allowed in ENUMS.items():
                if s == sec and el.get(f) not in allowed: errs.append(f"{i}: invalid {f} {el.get(f)!r}")
        if sec in ("components", "trust_levels", "use_cases") and not r[sec]:
            errs.append(f"{sec}: empty")
    for c in r["components"]:
        for p in c.get("key_processes", []):
            if not re.fullmatch(re.escape(c["id"]) + r"\.\d+", p.get("id", "")): errs.append(f"{c['id']}: bad process id {p.get('id')!r}")
            if p.get("kind") not in PROC_KINDS: errs.append(f"{p.get('id')}: invalid kind {p.get('kind')!r}")
            if not p.get("evidence"): errs.append(f"{p.get('id')}: no evidence")
            ids[p.get("id")] = "process"
    comp_of = {x["id"]: x.get("component") for x in r["entry_points"] + r["exit_points"]}
    nodes = {i for i, s in ids.items() if s in ("trust_levels", "external_dependencies", "components", "data_stores", "process")}
    for f in r["data_flows"]:
        for end in ("from", "to"):
            if f.get(end) not in nodes: errs.append(f"{f['id']}: {end} {f.get(end)!r} is not a TL/ED/C/DS id")
        for v in f.get("via", []):
            kind = ids.get(v)
            if kind not in ("entry_points", "exit_points"):
                errs.append(f"{f['id']}: via {v!r} is not an EP/XP id"); continue
            comp = comp_of.get(v)
            if kind == "entry_points" and f.get("to", "").split(".")[0] != comp:
                errs.append(f"{f['id']}: via {v} is an entry point of {comp}, but the flow goes to {f.get('to')}")
            if kind == "exit_points" and f.get("from", "").split(".")[0] != comp:
                errs.append(f"{f['id']}: via {v} is an exit point of {comp}, but the flow comes from {f.get('from')}")
        for k in ("personal_data", "llm_output"):
            if not isinstance(f.get(k), bool): errs.append(f"{f['id']}: {k} must be true/false")
    for ep in r["entry_points"]:
        if ids.get(ep.get("component")) != "components": errs.append(f"{ep['id']}: component {ep.get('component')!r} unknown")
        for t in ep.get("reachable_by", []):
            if ids.get(t) != "trust_levels": errs.append(f"{ep['id']}: reachable_by {t!r} is not a TL id")
    for xp in r["exit_points"]:
        if ids.get(xp.get("component")) != "components": errs.append(f"{xp['id']}: component {xp.get('component')!r} unknown")
    for a in r["assets"]:
        for w in a.get("where", []):
            if w not in ids: errs.append(f"{a['id']}: where {w!r} unknown")
    for tb in r["trust_boundaries"]:
        if not tb.get("crossed_by"): errs.append(f"{tb['id']}: crossed_by empty")
        for f in tb.get("crossed_by", []):
            if ids.get(f) != "data_flows": errs.append(f"{tb['id']}: crossed_by {f!r} is not a flow id")
    for uc in r["use_cases"]:
        if ids.get(uc.get("actor")) != "trust_levels": errs.append(f"{uc['id']}: actor {uc.get('actor')!r} is not a TL id")
    if "object_inventory" in r: errs += check_inventory(r, ids)
    used = {f[e] for f in r["data_flows"] for e in ("from", "to")}
    for i, s in ids.items():
        if s in ("components", "external_dependencies", "data_stores") and i not in used:
            errs.append(f"{i}: not connected by any data flow")
    return errs

if __name__ == "__main__":
    p = main(sys.argv[1])
    if p:
        print("INVALID"); print("\n".join("- " + x for x in p)); sys.exit(1)
    print("VALID")
