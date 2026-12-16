"""Step 3, after the measure-checking agent. Read-only on inputs.
Expands measure-checking agent's measure records (one record per implementation, with the objects it acts on) into a result per
(category, object): for each exposure condition, the recommended measures found on the object; label
"recommended measure observed" / "no recommended measure observed" / "no code measure recommended by the source".
Also checks the records (measure in the task list, objects in the task list, both evidence points present).
  python3 -I scripts/expand_measures.py <tasks.json> <measures.json> [--out results.json] [--corrections corrections.json]

measures.json (written by measure-checking agent):
  {"project": "P002", "tasks_file": "...", "measures": [
     {"id": "M1", "category": "A01", "measure": 1, "description": "protect() checks the session before each workbench handler",
      "objects": ["EP3:GET /api/people", "..."], "where": ["path:line"], "applied": ["path:line"],
      "scope": "full" | "partial", "not_covered": "required when partial", "active_by_default": true | false, "reasoning": "optional"}]}
"""
import json, sys
from collections import defaultdict
from pathlib import Path

tasks = json.loads(Path(sys.argv[1]).read_text())["tasks"]
view = Path(sys.argv[1]).with_name(Path(sys.argv[1]).stem + ".agent.json")   # short object keys (O1, O2, ...) used in the agent view
short = {k: v.split(" | ")[0] for k, v in json.loads(view.read_text())["objects"].items()} if view.exists() else {}
rec = json.loads(Path(sys.argv[2]).read_text())
out_path = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else None
drop = {}   # --corrections <file>: records not counted after a later researcher decision ({project: [{"id", "reason"}]})
if "--corrections" in sys.argv:
    corr = json.loads(Path(sys.argv[sys.argv.index("--corrections") + 1]).read_text())
    drop = {c["id"]: c["reason"] for c in corr.get(rec.get("project"), []) if "id" in c}
    drop_pair = {(c["drop_pair"]["category"], c["drop_pair"]["object"]): c["reason"]
                 for c in corr.get(rec.get("project"), []) if "drop_pair" in c}   # potential risks removed after a researcher decision on step-2 facts
    for t in tasks:
        if (t["category"], t["object"]) in drop_pair: print(f"  dropped {t['category']} @ {t['object']}: {drop_pair[(t['category'], t['object'])]}")
    tasks = [t for t in tasks if (t["category"], t["object"]) not in drop_pair]
    for c in corr.get(rec.get("project"), []):   # records added after a researcher decision on an agent's 'undecided' item
        if "add" in c: print(f"  added {c['add']['id']}: {c['reason']}"); rec.setdefault("measures", []).append(c["add"])

# 1. what each (category, object) must be checked for
wanted = defaultdict(set)                       # (category, object) -> measure numbers listed in the task
for t in tasks:
    for c in t["conditions"]:
        for m in c["measures"]: wanted[(t["category"], t["object"])].add(m["n"])

# 2. turn the records around: (category, object) -> {measure number: [record ids]}
found, problems, scope, inactive = defaultdict(lambda: defaultdict(list)), [], {}, 0
for r in rec.get("measures", []):
    rid, cat, n = r.get("id"), r.get("category"), r.get("measure")
    if rid in drop: print(f"  skipped {rid}: {drop[rid]}"); continue
    if r.get("active_by_default") is False: inactive += 1; continue   # inactive in the default configuration: not counted (researcher decision 2026-12-10)
    if r.get("active_by_default") is not True: problems.append(f"{rid}: active_by_default must be true or false")
    if not r.get("where") or not r.get("applied"): problems.append(f"{rid}: needs both evidence points (where, applied)")
    if not r.get("description"): problems.append(f"{rid}: no description")
    if r.get("scope") not in ("full", "partial"): problems.append(f"{rid}: scope must be full or partial (researcher decision 2026-12-10)")
    if r.get("scope") == "partial" and not r.get("not_covered"): problems.append(f"{rid}: scope partial needs not_covered")
    scope[rid] = r.get("scope")
    for o in (short.get(x, x) for x in r.get("objects", [])):
        if n not in wanted.get((cat, o), set()): problems.append(f"{rid}: {cat}#{n} is not a measure to check on {o}"); continue
        found[(cat, o)][n].append(rid)

# 3. per (category, object) and condition: the intersection of 'to look for' and 'found'
results = []
for t in tasks:
    key = (t["category"], t["object"]); conds = []
    for c in t["conditions"]:
        look = [m["n"] for m in c["measures"]]
        hit = {n: found[key][n] for n in look if found[key].get(n)}
        conds.append({"condition": c["condition"], "text": c["text"], "gap": c["gap"], "looked_for": look,
                      "found": {f"#{n}": ids for n, ids in hit.items()}, "missing": [f"#{n}" for n in look if n not in hit],
                      "partial_only": [f"#{n}" for n, ids in hit.items() if all(scope.get(i) == "partial" for i in ids)]})
    rated = [c for c in conds if not c["gap"]]
    label = ("no code measure recommended by the source" if not rated else
             "recommended measure observed" if any(c["found"] for c in rated) else "no recommended measure observed")
    partial = label == "recommended measure observed" and all(not c["found"] or c["partial_only"] == list(c["found"]) for c in rated)
    results.append({"category": t["category"], "object": t["object"], "label": label, "only_partial_coverage": partial, "conditions": conds})

print(f"{len(results)} (category, object) pairs (of the observed: {sum(r['only_partial_coverage'] for r in results)} only with partial coverage): " + ", ".join(f"{l} {sum(r['label'] == l for r in results)}" for l in
      ("recommended measure observed", "no recommended measure observed", "no code measure recommended by the source")))
if inactive: print(f"  {inactive} records inactive in the default configuration, not counted")
for p in sorted(set(problems)): print("  -", p)
if out_path: out_path.write_text(json.dumps({"project": rec.get("project"), "results": results}, indent=1, ensure_ascii=False))
