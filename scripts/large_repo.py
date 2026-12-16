#!/usr/bin/env python3
"""Support for large repositories: sharding the work of the fact-extraction and
measure-checking agents, merging the shard outputs, and checking read coverage.

  inventory      <architecture.json> <out inventory.json>
                 object list for plan-objects: the architecture's object_inventory (routes, model calls, tools, sinks)
                 plus its data flows and data stores
  map-plan       <repo> <outdir> [--max-lines N]
                 step 1 for large repositories: split the code files into parts (directories, at most N lines each)
                 for the part-mode mapping agents; lists the layout files (compose, manifests) for the merge agent
  part-coverage  <map_plan.json> <readlog.json> <part id>
                 items of the part that the read log does not show as read (for the one follow-up pass)
  merge-parts    <parts dir> <out draft.json> <project> <repo> <commit>
                 mechanical merge of the part records (namespaced ids, joins by name); the merge agent adds the rest
  route-compare  <repo> <architecture.json> <out diff.json>\n                 routes of the inventory vs routes found by the script; script-only and agent-only entries (with code\n                 context) go to the check agent; both = accepted\n  route-apply    <architecture.json> <route_diff.json> <route_decisions.json> <out architecture.json>\n                 apply the check agent's decisions to the object inventory\n  inventory-check <repo> <architecture.json>\n                 independent grep count of route registrations / tool declarations / model calls per file against\n                 the object inventory; lists files where grep finds more than the inventory has\n  map-check      <final architecture.json> <parts dir>
                 every object of every part record is in the final object_inventory (by type and name)
  plan-objects   <inventory.json> <outdir> [--max-objects N]
                 split the objects of an inventory into groups for the fact-extraction agent (object groups:
                 each agent owns its objects and may read any file to trace them). Inventory format:
                 {"project": "P122", "objects": [{"id", "type", "description", "evidence": ["path:line"]}]}
  plan-facts     (superseded: split by files; kept only for the coverage heuristics)
                 <repo> <architecture.json> <outdir> [--max-lines N]
  merge-facts    <out.facts.json> <shard facts.json> ...
  plan-measures  <tasks.agent.json> <outdir> [--max-checks N]
                 split the task view's `check` entries (grouped by category) into shards
  merge-measures <out.measures.json> <shard measures.json> ...
  coverage       <repo> <architecture.json> <readlog.json> [--min 0.9]
                 compare what an agent says it read (readlog) with the relevant files

Readlog format (written by the agent): {"files": [{"path": "src/a.py", "ranges": "1-200,310-400" | "all", "how": "read" | "grep"}]}
Relevant files = code files named in the architecture's evidence or matching a security-relevant pattern
(routes, model calls, data access, authentication, execution/HTML sinks, outbound requests).
Only 'read' counts as read; 'grep' is reported separately. Read-only on the repository.
"""
import json, os, re, subprocess, sys, collections, glob

EXT = {'.py','.js','.jsx','.ts','.tsx','.mjs','.cjs','.go','.rs','.java','.kt','.swift','.rb','.php','.sql','.sh','.vue','.svelte','.dart','.cs'}
SKIP = re.compile(r'(node_modules|/vendor/|/dist/|/build/|\.min\.|package-lock|/\.next/|/Pods/|\.xcassets|/assets/|/public/|/static/|(^|/)tests?/|\.test\.|\.spec\.)')
PATTERN = (r'(app|router|server)\.(get|post|put|delete|patch|use|route)\(|@(app|router|bp)\.|APIRouter|FastAPI\(|Blueprint\(|'
           r'export (async )?function (GET|POST|PUT|DELETE|PATCH)\b|createRoute|'
           r'openai|anthropic|gemini|genai|generateContent|chat\.completions|ollama|langchain|'
           r'SELECT |INSERT |UPDATE |\.execute\(|\.query\(|supabase|prisma|sqlalchemy|sqlite|mongo|'
           r'jwt|oauth|api[_-]?key|authorization|'
           r'subprocess|child_process|\beval\(|\bexec\(|innerHTML|dangerouslySetInnerHTML|'
           r'requests\.(get|post)|httpx|axios\.')

def git(rd, *a):
    return subprocess.run(['git','-C',rd]+list(a), capture_output=True, text=True).stdout

def code_files(rd):
    res = {}
    for f in git(rd,'ls-files').split('\n'):
        if not f or SKIP.search('/'+f): continue
        if os.path.splitext(f)[1].lower() not in EXT and os.path.basename(f) != 'Dockerfile': continue
        try: res[f] = sum(1 for _ in open(os.path.join(rd,f),'rb'))
        except Exception: pass
    return res

def relevant_files(rd, arch):
    files = code_files(rd)
    rel = set()
    for m in re.finditer(r'([\w@./\[\]\-]+\.\w+):\d+', json.dumps(json.load(open(arch)))):
        p = m.group(1)
        if p in files: rel.add(p)
    hits = git(rd,'grep','-l','-i','-E',PATTERN).split('\n')
    rel |= {h for h in hits if h in files}
    return {f: files[f] for f in sorted(rel)}

def plan_facts(rd, arch, outdir, max_lines=5000):
    rel = relevant_files(rd, arch)
    shards, cur, n = [], [], 0
    for f in sorted(rel, key=lambda x: (os.path.dirname(x), x)):
        if cur and n + rel[f] > max_lines:
            shards.append(cur); cur, n = [], 0
        cur.append(f); n += rel[f]
    if cur: shards.append(cur)
    os.makedirs(outdir, exist_ok=True)
    plan = {'repo': rd, 'architecture': arch, 'relevant_files': len(rel), 'relevant_lines': sum(rel.values()),
            'shards': [{'id': 'G', 'role': 'architecture objects: flows, data stores, entry points, high_risk_purpose, '
                        'mechanisms of the whole application; reads only the architecture evidence lines', 'files': []}]}
    for i, s in enumerate(shards, 1):
        plan['shards'].append({'id': f'S{i}', 'role': 'objects whose declaration, handler or call is in these files: routes, '
                               'model calls, tools, sinks, mechanisms (read other files only as needed to answer a fact)',
                               'files': s, 'lines': sum(rel[f] for f in s)})
    json.dump(plan, open(os.path.join(outdir,'shard_plan.json'),'w'), indent=1)
    return plan

LAYOUT = re.compile(r'(^|/)(Dockerfile[^/]*|docker-compose[^/]*\.ya?ml|package\.json|pyproject\.toml|requirements[^/]*\.txt|go\.mod|Cargo\.toml|pom\.xml|build\.gradle[^/]*|render\.yaml|vercel\.json|netlify\.toml|fly\.toml|Procfile|README[^/]*)$', re.I)

def slice_file(path, name, n, max_file, overlap=100):
    """Cut a long file into slices of about max_file lines at top-level boundaries (a blank line or closing brace line
    followed by a line without indentation), not inside a function; each slice also contains the first `overlap`
    lines of the next one, so that a definition at a boundary is whole in at least one slice."""
    try: lines = open(path, 'rb').read().decode('utf-8', 'replace').split('\n')
    except Exception: lines = []
    k = -(-n // max_file); target = -(-n // k)
    def boundary(i):    # a slice may start at line i (1-based)
        if i < 2 or i > len(lines): return False
        cur, prev = lines[i-1], lines[i-2].strip()
        return bool(cur) and not cur[0].isspace() and cur.strip()[0] not in '})]' and (prev == '' or prev in ('}', '};', ')', '});'))
    cuts = [1]
    for j in range(1, k):
        t0 = j * target; best = None
        for d in range(0, 400):
            for i in (t0 + d, t0 - d):
                if boundary(i) and i > cuts[-1] + 200: best = i; break
            if best: break
        cuts.append(best or t0)
    cuts.append(n + 1)
    out = []
    for a, b in zip(cuts, cuts[1:]):
        e = min(n, b - 1 + (overlap if b <= n else 0)); out.append((f'{name}:{a}-{e}', e - a + 1))
    return out

def map_plan(rd, outdir, max_lines=5000, max_file=2500, overlap=100):
    """Split the code files into parts of at most max_lines lines (directory by directory); a file longer than
    max_file lines is cut into slices 'path:start-end'."""
    files = code_files(rd)
    layout = [f for f in git(rd, 'ls-files').split('\n') if f and LAYOUT.search(f)]
    items = {}                       # item -> lines, item = path or path:start-end
    owner = {}                       # item -> path
    for f, n in files.items():
        if n <= max_file: items[f] = n; owner[f] = f
        else:
            for key, ln in slice_file(os.path.join(rd, f), f, n, max_file, overlap):
                items[key] = ln; owner[key] = f
    def split(prefix, its):
        if sum(its.values()) <= max_lines: return [sorted(its)]
        depth = prefix.count('/') + 1 if prefix else 0
        kids = collections.defaultdict(dict); own = {}
        for it, n in its.items():
            parts = owner[it].split('/')
            if len(parts) - 1 > depth: kids['/'.join(parts[:depth+1])][it] = n
            else: own[it] = n
        out = []
        for k in sorted(kids): out += split(k, kids[k])
        if own:
            cur, n = [], 0
            for it in sorted(own, key=lambda x: (owner[x], x)):
                if cur and n + own[it] > max_lines: out.append(cur); cur, n = [], 0
                cur.append(it); n += own[it]
            if cur: out.append(cur)
        return out
    bundles = split('', items)
    parts, cur, n = [], [], 0
    for b in bundles:
        bl = sum(items[i] for i in b)
        if cur and n + bl > max_lines: parts.append(cur); cur, n = [], 0
        cur += b; n += bl
    if cur: parts.append(cur)
    os.makedirs(outdir, exist_ok=True)
    plan = {'repo': rd, 'code_files': len(files), 'code_lines': sum(files.values()), 'max_lines': max_lines, 'max_file': max_file, 'overlap': overlap,
            'split': len(parts) > 1, 'layout_files': layout,
            'parts': [{'id': f'part{i}', 'files': p, 'lines': sum(items[x] for x in p)} for i, p in enumerate(parts, 1)]}
    json.dump(plan, open(os.path.join(outdir, 'map_plan.json'), 'w'), indent=1)
    return plan

def part_coverage(plan_file, readlog, part_id, minimum=0.9):
    """Items of a part that the agent's read log does not show as read (>= minimum of their lines)."""
    plan = json.load(open(plan_file)); part = [x for x in plan['parts'] if x['id'] == part_id][0]
    log = json.load(open(readlog))['files']; rd = plan['repo']; read = collections.defaultdict(list)
    for e in log:
        if e.get('how') == 'grep': continue
        read[e['path']] += parse_ranges(e.get('ranges'), 10**9)
    missing = []
    for it in part['files']:
        path, _, rng = it.partition(':')
        s, e = (int(x) for x in rng.split('-')) if rng else (1, sum(1 for _ in open(os.path.join(rd, path), 'rb')))
        got = 0
        for a, b in merge_iv(read.get(path, [])): got += max(0, min(b, e) - max(a, s) + 1)
        if got < minimum * (e - s + 1): missing.append(it)
    return missing

def merge_iv(iv):
    out = []
    for a, b in sorted(iv):
        if out and a <= out[-1][1] + 1: out[-1][1] = max(out[-1][1], b)
        else: out.append([a, b])
    return out

ROUTE_PATTERNS = [   # (framework, regex): one match = one route registration
    ('fastapi/flask', r'^\s*@\w+\.(get|post|put|patch|delete|websocket|route)\('),
    ('fastapi add_api_route', r'\.add_api_route\('),
    ('express/koa/hono', r'^\s*(app|router|api|server)\.(get|post|put|patch|delete|all)\(\s*[\'"`/]'),
    ('next route handler', r'^export\s+(async\s+)?function\s+(GET|POST|PUT|PATCH|DELETE)\b|^export\s+const\s+(GET|POST|PUT|PATCH|DELETE)\b'),
    ('django', r'^\s*(path|re_path|url)\('),
    ('spring', r'^\s*@(Get|Post|Put|Patch|Delete|Request)Mapping'),
    ('go', r'\.(HandleFunc|Handle|GET|POST|PUT|DELETE)\('),
]
TOOL_PATTERNS = [('tool decorators', r'^\s*@(\w+\.)?(tool|function_tool|mcp\.tool)\b'), ('tool schema', r'"?(function_declarations|tools)"?\s*[:=]\s*\[')]
CALL_PATTERNS = [('model sdk', r'(generate_content|generateContent|chat\.completions\.create|messages\.create|responses\.create|ollama\.(chat|generate)|\.invoke\()')]

def inventory_check(rd, arch):
    """Independent count of route registrations, tool declarations and model calls by grep, per file, against the
    object inventory of the architecture (objects whose evidence is in that file). Lists files where the grep finds more
    than the inventory has."""
    inv = json.load(open(arch)).get('object_inventory', [])
    have = collections.defaultdict(collections.Counter)
    for o in inv:
        for e in o.get('evidence', []):
            have[e.split(':')[0]][o['type']] += 1; break
    res = []; tot = collections.Counter(); got = collections.Counter()
    for typ, pats in (('route', ROUTE_PATTERNS), ('tool', TOOL_PATTERNS), ('model_call', CALL_PATTERNS)):
        for fw, rx in pats:
            out = subprocess.run(['git', '-C', rd, 'grep', '-cE', rx, '--', '*.py', '*.ts', '*.tsx', '*.js', '*.mjs', '*.go', '*.java', '*.kt'], capture_output=True, text=True).stdout
            for line in out.splitlines():
                f, _, c = line.rpartition(':')
                if SKIP.search('/' + f) or not c.isdigit(): continue
                c = int(c); tot[typ] += c; g = have[f][typ]; got[typ] += min(c, g)
                if g < c: res.append((typ, f, c, g, fw))
    return tot, got, sorted(res, key=lambda r: r[2] - r[3], reverse=True)

_DECOR = re.compile(r'^\s*@\w+\.(get|post|put|patch|delete|websocket|route)\(\s*f?[\'"]([^\'"]*)[\'"]')
_EXPR = re.compile(r'^\s*(?:app|router|api|server)\.(get|post|put|patch|delete|all)\(\s*[\'"`]([^\'"`]*)[\'"`]')
_NEXT = re.compile(r'^export\s+(?:async\s+)?(?:function|const)\s+(GET|POST|PUT|PATCH|DELETE)\b')

def script_routes(rd):
    """Route registrations found by grep: [{file, line, method, path, framework}]. Path is as written at the registration
    (a router prefix declared elsewhere is not added); Next.js route handlers take the path from the file name."""
    out = []
    for f in git(rd, 'ls-files').split('\n'):
        if not f or SKIP.search('/' + f) or os.path.splitext(f)[1] not in ('.py', '.ts', '.tsx', '.js', '.mjs'): continue
        try: lines = open(os.path.join(rd, f), 'rb').read().decode('utf-8', 'replace').split('\n')
        except Exception: continue
        for i, ln in enumerate(lines, 1):
            m = _DECOR.match(ln)
            if m: out.append({'file': f, 'line': i, 'method': m.group(1).upper(), 'path': m.group(2), 'framework': 'decorator'}); continue
            m = _EXPR.match(ln)
            if m: out.append({'file': f, 'line': i, 'method': m.group(1).upper(), 'path': m.group(2), 'framework': 'express-style'}); continue
            m = _NEXT.match(ln)
            if m and re.search(r'(^|/)route\.(ts|js)$', f):
                pth = '/' + re.sub(r'(^|.*/)app/', '', os.path.dirname(f)); out.append({'file': f, 'line': i, 'method': m.group(1), 'path': pth, 'framework': 'next-route-handler'})
    return out

def route_compare(rd, arch, out, window=6, ctx=6):
    """Compare the route list of the architecture's object inventory with the script's: both -> accepted; script only /
    agent only -> entries for the check agent (with code context). Match = same file and registration line within `window`."""
    inv = json.load(open(arch)).get('object_inventory', [])
    agent = [o for o in inv if o['type'] == 'route' and not o['id'].split(':', 1)[1].startswith('*')]
    ag_at = collections.defaultdict(list)
    for o in agent:
        for e in o.get('evidence', [])[:1]:
            f, _, ln = e.partition(':'); ag_at[f].append((int(ln.split('-')[0]) if ln.split('-')[0].isdigit() else 0, o))
    sc = script_routes(rd); sc_at = collections.defaultdict(list)
    for r in sc: sc_at[r['file']].append(r)
    def snippet(f, line):
        try: ls = open(os.path.join(rd, f), 'rb').read().decode('utf-8', 'replace').split('\n')
        except Exception: return ''
        return '\n'.join(f'{i}: {ls[i-1][:140]}' for i in range(max(1, line - ctx), min(len(ls), line + ctx) + 1))
    both, only_script, only_agent = 0, [], []
    for r in sc:
        near = [o for ln, o in ag_at.get(r['file'], []) if abs(ln - r['line']) <= window]
        if near: both += 1
        else: only_script.append({'source': 'script', **r, 'context': snippet(r['file'], r['line'])})
    for o in agent:
        e = (o.get('evidence') or [''])[0]; f, _, ln = e.partition(':'); l0 = int(ln.split('-')[0]) if ln.split('-')[0].isdigit() else 0
        if not any(abs(r['line'] - l0) <= window for r in sc_at.get(f, [])):
            only_agent.append({'source': 'agent', 'object': o['id'], 'description': o.get('description', ''), 'file': f, 'line': l0, 'context': snippet(f, l0) if l0 else ''})
    res = {'script_routes': len(sc), 'agent_routes': len(agent), 'both': both, 'script_only': only_script, 'agent_only': only_agent}
    json.dump(res, open(out, 'w'), indent=1)
    return res

def route_apply(arch, diff, decisions, out):
    """Apply the check agent's decisions: confirmed script-only routes are added to the object inventory (entry point = that of an
    agent route in the same file), rejected agent-only routes are removed, fixed ones are rewritten. Writes the architecture to out."""
    r = json.load(open(arch)); d = json.load(open(diff)); dec = {x['key']: x for x in json.load(open(decisions))['decisions']}
    inv = r['object_inventory']; by_file = {}
    for o in inv:
        if o['type'] == 'route' and o.get('evidence'): by_file.setdefault(o['evidence'][0].split(':')[0], o['id'].split(':')[0])
    added = removed = fixed = skipped = 0
    for e in d['script_only']:
        x = dec.get(f"script:{e['file']}:{e['line']}")
        if not x or x['verdict'] != 'confirm': skipped += 1; continue
        ep = by_file.get(e['file']) or x.get('entry_point')
        if not ep: skipped += 1; continue
        inv.append({'id': f"{ep}:{x.get('method') or e['method']} {x.get('path') or e['path']}", 'type': 'route', 'description': x.get('description', ''),
                    'evidence': [f"{e['file']}:{e['line']}"], 'source': 'script, confirmed by check agent'}); added += 1
    for e in d['agent_only']:
        x = dec.get(f"agent:{e['object']}")
        if not x: continue
        for i, o in enumerate(inv):
            if o['id'] == e['object']:
                if x['verdict'] == 'reject': inv.pop(i); removed += 1
                elif x['verdict'] == 'fix':
                    head = o['id'].split(':')[0]; o['id'] = f"{head}:{x.get('method', '')} {x.get('path', '')}".strip(); o['description'] = x.get('description', o['description']); fixed += 1
                break
    json.dump(r, open(out, 'w'), indent=1)
    return added, removed, fixed, skipped

def _nk(s): return re.sub(r'[^a-z0-9]+', '', (s or '').lower())

def merge_parts(partsdir, out, project, repo_name, commit, decisions=None, digest=None):
    """Mechanical merge of the part records into one architecture. Ids are namespaced per part and renumbered;
    components / external dependencies / data stores / trust levels are joined by normalised name; entry points,
    exit points and flows are kept; object ids follow the renumbering; objects are deduplicated by (type, name);
    trust boundaries are generated from the kinds of the flow ends. What needs judgement is taken from a decisions
    file written by the merge agent ({"components": {name: canonical name}, "trust_levels": {"<part>:<ref>": entity},
    "global": {summary, deployment, use_cases, assets, app_types, app_types_basis, notes, out_of_scope}}); without it
    the unresolved references are written to the digest for the merge agent."""
    dec = decisions or {}
    cmap = {_nk(k): v for k, v in dec.get('components', {}).items()}
    tmap = dec.get('trust_levels', {})
    files = sorted(glob.glob(os.path.join(partsdir, f'{project}.part*.json')), key=lambda f: int(re.search(r'part(\d+)', f).group(1)))
    files += sorted(glob.glob(os.path.join(partsdir, f'{project}.fix*.json')))
    files = [f for f in files if 'readlog' not in f]
    G = {k: [] for k in ('components', 'external_dependencies', 'entry_points', 'exit_points', 'data_stores', 'trust_levels', 'data_flows')}
    reg = {k: {} for k in ('C', 'ED', 'DS', 'TL')}; counters = collections.Counter(); inv = []; seen = set(); warn = []
    pend = collections.defaultdict(list)
    def new(prefix): counters[prefix] += 1; return f'{prefix}{counters[prefix]}'
    def join(kind, section, key, mk):
        if key in reg[kind]: return reg[kind][key], False
        el = mk(new(kind)); reg[kind][key] = el['id']; G[section].append(el); return el['id'], True
    for f in files:
        d = json.load(open(f)); pid = os.path.basename(f).split('.')[1]; m = {}
        for c in d.get('components', []):
            canon = cmap.get(_nk(c.get('name')), c.get('name'))
            fid, isnew = join('C', 'components', _nk(canon), lambda i, c=c, canon=canon: {**{k: v for k, v in c.items() if k != 'key_processes'}, 'id': i, 'name': canon, 'key_processes': []})
            m[c['id']] = fid
            comp = next(x for x in G['components'] if x['id'] == fid)
            for kp in c.get('key_processes', []):
                n = len(comp['key_processes']) + 1; nid = f'{fid}.{n}'; m[kp['id']] = nid
                comp['key_processes'].append({**kp, 'id': nid})
        for e in d.get('external_dependencies', []):
            fid, _ = join('ED', 'external_dependencies', _nk(e.get('name')) + _nk(e.get('kind')), lambda i, e=e: {**e, 'id': i}); m[e['id']] = fid
        for s in d.get('data_stores', []):
            fid, _ = join('DS', 'data_stores', _nk(s.get('name')), lambda i, s=s: {**s, 'id': i}); m[s['id']] = fid
        for tl in d.get('trust_levels', []):
            ent = tmap.get(f"{pid}:{tl['id']}", tl.get('entity'))
            fid, _ = join('TL', 'trust_levels', _nk(ent), lambda i, tl=tl, ent=ent: {**tl, 'id': i, 'entity': ent}); m[tl['id']] = fid
        def mp(x, sample=''):
            if x in m: return m[x]
            key = f'{pid}:{x}'
            idm = dec.get('ids', {})
            if key in idm:
                fid = reg['C'].get(_nk(cmap.get(_nk(idm[key]), idm[key])))
                if fid: m[x] = fid; return fid
            if key in tmap:
                fid, _ = join('TL', 'trust_levels', _nk(tmap[key]), lambda i: {'id': i, 'entity': tmap[key], 'access': '', 'evidence': ['(from merge decisions)']})
                m[x] = fid; return fid
            if re.fullmatch(r'(C|ED|DS|XP|EP)\d+(\.\d+)?', x or ''): warn.append((pid, 'unmapped id', x)); return x
            pend[key].append(sample); warn.append((pid, 'unresolved actor', x)); return x
        for e in d.get('entry_points', []):
            nid = new('EP'); m[e['id']] = nid
            G['entry_points'].append({**e, 'id': nid, 'component': mp(e.get('component')), 'reachable_by': [mp(x, e.get('interface', '')) for x in e.get('reachable_by', [])]})
        for e in d.get('exit_points', []):
            nid = new('XP'); m[e['id']] = nid
            G['exit_points'].append({**e, 'id': nid, 'component': mp(e.get('component'))})
        for fl in d.get('data_flows', []):
            nid = new('F'); smp = fl.get('data', '')
            G['data_flows'].append({**fl, 'id': nid, 'from': mp(fl.get('from'), smp), 'to': mp(fl.get('to'), smp), 'via': [mp(x) for x in fl.get('via', [])]})
        for o in d.get('object_inventory', []):
            head, _, rest = o['id'].partition(':'); h2 = m.get(head, head)
            rest = re.sub(r'^(model_call|llm_call|model-call):', 'call:', rest)
            if head not in m: warn.append((pid, 'object head', o['id']))
            key = _okey({**o, 'id': f'{h2}:{rest}'})
            if (o['type'], key) in seen: continue
            seen.add((o['type'], key)); inv.append({**o, 'id': f'{h2}:{rest}'})
    # every entry point has a route object: add '<EP>:*' where the parts listed none
    routed = {o['id'].split(':')[0] for o in inv if o['type'] == 'route'}
    for e in G['entry_points']:
        if e['id'] not in routed: inv.append({'id': f"{e['id']}:*", 'type': 'route', 'description': e.get('interface', ''), 'evidence': e.get('evidence', [])})
    # the validator wants every dependency and data store connected by a flow: drop unconnected ones (counted in notes)
    used = {fl[x] for fl in G['data_flows'] for x in ('from', 'to')}
    dropped = [x['name'] for k in ('external_dependencies', 'data_stores') for x in G[k] if x['id'] not in used]
    for k in ('external_dependencies', 'data_stores'): G[k] = [x for x in G[k] if x['id'] in used]
    # trust boundaries from the kinds of the flow ends
    kind_of = {c['id']: c.get('kind') for c in G['components']}
    def ztype(x):
        if x.startswith('TL'): return 'TL'
        if x.startswith('ED'): return 'ED'
        if x.startswith('DS'): return 'DS'
        if x.startswith('C'): return 'C:' + str(kind_of.get(x.split('.')[0], ''))
        return '?'
    TB = {}
    for fl in G['data_flows']:
        a, b = ztype(fl['from']), ztype(fl['to'])
        if a == 'TL' and b.startswith('C') or b == 'TL' and a.startswith('C'): name = 'external entity <-> app'
        elif 'ED' in (a, b) and (a.startswith('C') or b.startswith('C')): name = 'app <-> third party / model provider'
        elif a.startswith('C:') and b.startswith('C:') and a != b: name = 'browser <-> server (different component kinds)'
        else: continue
        TB.setdefault(name, []).append(fl['id'])
    rec = {'project': project, 'repo': repo_name, 'commit': commit,
           'method': 'OWASP Code Review Guide v2.0 §6.9 Step 1 Decompose the Application (large repository: parts merged by script)',
           'summary': '', 'deployment': 'unknown', 'use_cases': [], **G, 'assets': [],
           'trust_boundaries': [{'id': f'TB{i}', 'name': n, 'crossed_by': v} for i, (n, v) in enumerate(TB.items(), 1)],
           'object_inventory': inv, 'out_of_scope': [], 'notes': [], 'app_types': [], 'app_types_basis': ''}
    g = dec.get('global', {})
    if dropped: rec['notes'].append(f'{len(dropped)} external dependencies / data stores named in the parts are not connected by any recorded data flow and are not listed: ' + '; '.join(dropped[:40]))
    for k in ('summary', 'deployment', 'out_of_scope', 'notes', 'app_types', 'app_types_basis', 'assets'):
        if k in g: rec[k] = g[k]
    ents = {x['entity']: x['id'] for x in rec['trust_levels']}
    for i, uc in enumerate(g.get('use_cases', []), 1):
        actor = ents.get(uc.get('actor'), uc.get('actor'))
        rec['use_cases'].append({**uc, 'id': f'UC{i}', 'actor': actor})
    json.dump(rec, open(out, 'w'), indent=1)
    if digest:
        dg = {'components': [{'name': c['name'], 'kind': c.get('kind'), 'tech': c.get('tech'), 'runs_at': c.get('runs_at')} for c in rec['components']],
              'entry_points_by_component': dict(collections.Counter(e['component'] for e in rec['entry_points'])),
              'external_dependencies': [e['name'] for e in rec['external_dependencies']],
              'data_stores': [s['name'] for s in rec['data_stores']],
              'trust_levels_defined': [x['entity'] for x in rec['trust_levels']],
              'unresolved_actors': {k: sorted(set(x for x in v if x))[:3] for k, v in pend.items()},
              'part_summaries': {os.path.basename(f).split('.')[1]: json.load(open(f)).get('summary', '')[:300] for f in files}}
        json.dump(dg, open(digest, 'w'), indent=1)
    return rec, warn, len(files)

def _okey(o):
    i = o['id']; h, _, rest = i.partition(':')
    if o['type'] == 'route' and rest.startswith('*'): return ('route', '*' + _nk(o.get('description', '')))
    if o['type'] == 'route':
        m = re.match(r'(\w+)\s+(\S+)', rest.strip())
        if m:
            p = re.sub(r'^/api/v\d+', '', m.group(2).lower().rstrip('/')); p = re.sub(r'\{[^}]+\}|:\w+', '{}', p)
            return ('route', m.group(1).lower().replace('websocket', 'ws') + ' ' + p)
        return ('route', rest.strip().lower())
    return (o['type'], rest.split(':', 1)[-1].lower().replace('copilot-', ''))

def map_check(final, partsdir):
    fin = json.load(open(final)).get('object_inventory', [])
    have = collections.Counter(_okey(o) for o in fin)
    missing = []
    for pf in sorted(glob.glob(os.path.join(partsdir, '*.part*.json'))):
        if pf.endswith('readlog.json'): continue
        for o in json.load(open(pf)).get('object_inventory', []):
            if _okey(o) not in have: missing.append((os.path.basename(pf), o['id']))
    return len(fin), missing

def inventory_from_architecture(arch, out):
    r = json.load(open(arch))
    objs = list(r['object_inventory'])
    objs += [{'id': f['id'], 'type': 'flow', 'description': f.get('data', ''), 'evidence': f.get('evidence', [])} for f in r['data_flows']]
    objs += [{'id': d['id'], 'type': 'store', 'description': d.get('name', ''), 'evidence': d.get('evidence', [])} for d in r['data_stores']]
    json.dump({'project': r['project'], 'objects': objs}, open(out, 'w'), indent=1)
    return objs

def plan_objects(inv, outdir, max_objects=25):
    d = json.load(open(inv)); objs = d['objects']
    def key(o):
        ev = (o.get('evidence') or [''])[0].split(':')[0]
        return (o['type'], os.path.dirname(ev), ev, o['id'])
    objs = sorted(objs, key=key)
    groups = [objs[i:i+max_objects] for i in range(0, len(objs), max_objects)]
    os.makedirs(outdir, exist_ok=True)
    plan = {'project': d.get('project'), 'groups': [], 'group_O1_also': 'list the mechanisms of the whole application (kinds in risk_facts.md) and record high_risk_purpose'}
    for i, g in enumerate(groups, 1):
        plan['groups'].append({'id': f'O{i}', 'objects': [{'id': o['id'], 'type': o['type'], 'description': o.get('description',''),
                               'evidence': o.get('evidence', []), **({'kind': o['kind']} if 'kind' in o else {})} for o in g]})
    json.dump(plan, open(os.path.join(outdir, 'object_groups.json'), 'w'), indent=1)
    return plan

def merge_facts(out, parts):
    recs = [json.load(open(p)) for p in parts]
    m = {'project': recs[0]['project'], 'architecture': recs[0]['architecture'], 'method': recs[0].get('method'),
         'high_risk_purpose': None, 'objects': [], 'facts': [], 'unknown': []}
    oid, conflicts, seen = {}, [], {}
    for r in recs:
        if m['high_risk_purpose'] is None and r.get('high_risk_purpose'): m['high_risk_purpose'] = r['high_risk_purpose']
        for o in r['objects']:
            if o['id'] in oid:
                if oid[o['id']]['type'] != o['type']: conflicts.append(('object type', o['id']))
                continue
            oid[o['id']] = o; m['objects'].append(o)
        for f in r['facts']:
            for ob in f['objects']:
                k = (ob, f['fact'])
                if k in seen:
                    if seen[k] != json.dumps(f['value'], sort_keys=True): conflicts.append(('fact value', ob, f['fact']))
                    continue
                seen[k] = json.dumps(f['value'], sort_keys=True)
                m['facts'].append({'objects': [ob], 'fact': f['fact'], 'value': f['value'], 'evidence': f['evidence']})
    # unknowns only where no shard answered the fact
    for r in recs:
        for u in r.get('unknown', []):
            for ob in u['objects']:
                if (ob, u['fact']) not in seen:
                    seen[(ob, u['fact'])] = 'unknown'
                    m['unknown'].append({'objects': [ob], 'fact': u['fact'], 'reason': u['reason']})
    json.dump(m, open(out,'w'), indent=1)
    return m, conflicts

def plan_measures(tasks, outdir, max_checks=400):
    t = json.load(open(tasks))
    by_cat = collections.OrderedDict()
    for c in t['check']: by_cat.setdefault(c['category'], []).append(c)
    shards, cur, n = [], [], 0
    for cat, cs in by_cat.items():
        w = sum(len(c['objects']) for c in cs)
        if cur and n + w > max_checks: shards.append(cur); cur, n = [], 0
        cur += cs; n += w
    if cur: shards.append(cur)
    os.makedirs(outdir, exist_ok=True)
    stem = os.path.basename(tasks).replace('.agent.json','')
    out = []
    for i, s in enumerate(shards, 1):
        d = dict(t); d['check'] = s
        p = os.path.join(outdir, f'{stem}.shard{i}.agent.json'); json.dump(d, open(p,'w'), indent=1)
        out.append((p, len(s), sum(len(c['objects']) for c in s)))
    return out

def merge_measures(out, parts):
    recs = [json.load(open(p)) for p in parts]
    m = {'project': recs[0]['project'], 'tasks_file': recs[0]['tasks_file'], 'measures': [], 'undecided': []}
    for k, r in enumerate(recs, 1):
        for x in r.get('measures', []):
            x = dict(x); x['id'] = f'S{k}-{x["id"]}'; m['measures'].append(x)
        m['undecided'] += r.get('undecided', [])
    json.dump(m, open(out,'w'), indent=1)
    return m

def parse_ranges(s, n):
    if s in ('all', 'full', None): return [[1, n]]
    out = []
    for part in s.split(','):
        a, _, b = part.strip().partition('-')
        if a.isdigit(): out.append([int(a), int(b or a)])
    return out

def coverage(rd, arch, readlog, minimum=0.9):
    rel = relevant_files(rd, arch)
    log = json.load(open(readlog))['files']
    read, grepped = collections.defaultdict(list), set()
    for e in log:
        p = e['path']
        if p not in rel: continue
        if e.get('how') == 'grep': grepped.add(p)
        else: read[p] += parse_ranges(e.get('ranges'), rel[p])
    rows, tot, got = [], sum(rel.values()), 0
    for p, n in rel.items():
        iv = sorted(read.get(p, [])); merged = []
        for a, b in iv:
            if merged and a <= merged[-1][1] + 1: merged[-1][1] = max(merged[-1][1], b)
            else: merged.append([a, b])
        l = sum(min(b, n) - a + 1 for a, b in merged if a <= n)
        got += l
        rows.append({'path': p, 'lines': n, 'read': l, 'cov': round(l / n, 2) if n else 1, 'grep_only': p in grepped and l == 0})
    short = [r for r in rows if r['cov'] < 0.5]
    res = {'relevant_files': len(rel), 'relevant_lines': tot, 'lines_read': got,
           'line_coverage': round(got / tot, 3) if tot else None,
           'need_more': (got / tot < minimum) if tot else False,
           'unread_or_short': sorted(short, key=lambda r: -r['lines'])}
    return res

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(1)
    cmd = a[0]
    opt = lambda name, d: type(d)(a[a.index(name)+1]) if name in a else d
    if cmd == 'map-plan':
        p = map_plan(a[1], a[2], opt('--max-lines', 5000), opt('--max-file', 2500))
        print(f"code files {p['code_files']}, lines {p['code_lines']}, split {p['split']}, parts {len(p['parts'])}, layout files {len(p['layout_files'])}")
        for x in p['parts']: print(' ', x['id'], len(x['files']), 'files', x['lines'], 'lines')
    elif cmd == 'part-coverage':
        m = part_coverage(a[1], a[2], a[3]); print(len(m), 'items not read'); print('\n'.join(m))
    elif cmd == 'merge-parts':
        dec = json.load(open(a[a.index('--decisions') + 1])) if '--decisions' in a else None
        dgp = a[a.index('--digest') + 1] if '--digest' in a else None
        rec, warn, nf = merge_parts(a[1], a[2], a[3], a[4], a[5], dec, dgp)
        print(nf, 'part records ->', {k: len(v) for k, v in rec.items() if isinstance(v, list)}, 'warnings', len(warn))
        for w in warn[:15]: print('  ', w)
    elif cmd == 'route-compare':
        r = route_compare(a[1], a[2], a[3])
        print(f"script {r['script_routes']}, agent {r['agent_routes']} (without '*'), both {r['both']}, script only {len(r['script_only'])}, agent only {len(r['agent_only'])}")
    elif cmd == 'route-apply':
        print('added %d, removed %d, fixed %d, skipped %d' % route_apply(a[1], a[2], a[3], a[4]))
    elif cmd == 'inventory-check':
        tot, got, res = inventory_check(a[1], a[2]); gap = sum(r[2] - r[3] for r in res)
        print('grep finds', dict(tot), '| inventory has evidence in those files for', dict(got), '| files with a gap:', len(res), 'missing registrations:', gap)
        for r in res[:20]: print('  ', r)
    elif cmd == 'map-check':
        n, miss = map_check(a[1], a[2]); print('final inventory', n, 'objects; missing from part records:', len(miss))
        for x in miss[:20]: print('  ', x)
    elif cmd == 'inventory':
        print(len(inventory_from_architecture(a[1], a[2])), 'objects')
    elif cmd == 'plan-objects':
        p = plan_objects(a[1], a[2], opt('--max-objects', 25))
        print(len(p['groups']), 'groups')
        for g in p['groups']:
            c = collections.Counter(o['type'] for o in g['objects'])
            print(' ', g['id'], len(g['objects']), dict(c))
    elif cmd == 'plan-facts':
        p = plan_facts(a[1], a[2], a[3], opt('--max-lines', 5000))
        print(f"relevant files {p['relevant_files']}, lines {p['relevant_lines']}, shards {len(p['shards'])-1} + G")
        for s in p['shards']: print(' ', s['id'], len(s['files']), 'files', s.get('lines', ''), 'lines')
    elif cmd == 'merge-facts':
        m, c = merge_facts(a[1], a[2:])
        print(f"objects {len(m['objects'])}, facts {len(m['facts'])}, unknown {len(m['unknown'])}, conflicts {len(c)}")
        for x in c[:20]: print('  conflict', x)
        print('next: python3 -I scripts/derive_risks_from_facts.py', a[1])
    elif cmd == 'plan-measures':
        for p, nc, no in plan_measures(a[1], a[2], opt('--max-checks', 400)): print(p, nc, 'entries', no, 'object-checks')
    elif cmd == 'merge-measures':
        m = merge_measures(a[1], a[2:]); print(f"measures {len(m['measures'])}, undecided {len(m['undecided'])}")
    elif cmd == 'coverage':
        r = coverage(a[1], a[2], a[3], opt('--min', 0.9))
        print(json.dumps({k: v for k, v in r.items() if k != 'unread_or_short'}))
        for x in r['unread_or_short'][:25]: print('  ', x['path'], f"{x['read']}/{x['lines']}", 'grep-only' if x['grep_only'] else '')
    else: print(__doc__); sys.exit(1)
