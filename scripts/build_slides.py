#!/usr/bin/env python3
"""Rebuild the four result slides (risks, common-risks, measures-overall, common-measures) from the rule-based results of all
apps (data/runs_facts/objects_run2/P*.results.json, + facts for high-risk purposes). Unit: specific risks (a triggered
condition of a risk category on an object). Writes the slide HTML files into <outdir> and the aggregates to
data/analysis/slides_stats_run2.json.   python3 -I scripts/build_slides.py <slides dir>"""
import json, glob, math, os, re, sys, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = os.path.join(ROOT, 'data/runs_facts/objects_run2')
SLIDES = sys.argv[1]

chk = json.load(open(os.path.join(ROOT, 'docs/checklists/checklist.json')))
DIM = {e['id']: 'security' for e in chk['security']['entries']}
DIM.update({e['id']: 'privacy' for e in chk['privacy']['entries']}); DIM.update({a['id']: 'regulation' for a in chk['ai_specific_regulation']})
NAME = {e['id']: e['name'] for k in ('security', 'privacy') for e in chk[k]['entries']}
NSEC, NPRI, NREG = 39, 21, 10
TOTAL_CATS = {'security': NSEC, 'privacy': NPRI, 'regulation': NREG}
COL = {'security': ('#257de0', '#A8CBF3', '#DCE9FA'), 'privacy': ('#f47230', '#F9C3A6', '#FCE3D6'), 'regulation': ('#00b894', '#99E3D4', '#D6F3EC')}
TITLE = {'security': 'Security', 'privacy': 'Privacy', 'regulation': 'EU AI Act'}

# labels of the categories: those of the earlier slides, else the checklist name
LABEL = {'LLM06': 'Unbounded Consumption', 'A10': 'Mishandling of exceptions', 'LLM04': 'AI supply chain', 'LLM01': 'Prompt Injection',
         'LLM07': 'Misinformation', 'A09': 'Logging & alerting failures', 'LLM10': 'Improper Output Handling', 'A03': 'Software supply chain',
         'A02': 'Security Misconfiguration', 'A01': 'Broken Access Control', 'EDPB-R7': 'Data subject rights not granted',
         'EDPB-R1': 'Weak personal data protection', 'OWASP-P5': 'Non-transparent policies', 'EDPB-R11': 'No data minimisation',
         'EDPB-R9': 'Unlimited data storage', 'OWASP-P6': 'Insufficient data deletion', 'OWASP-P9': 'Users cannot access their data',
         'OWASP-P10': 'Data collection beyond the purpose', 'EDPB-R5': 'Adverse impact on data subjects', 'A08': 'Software & data integrity failures', 'OWASP-P2': 'Operator-sided Data Leakage', 'OWASP-P8': 'No session expiration'}
SHORT = lambda c: c.replace('EDPB-', '').replace('OWASP-', '')
REG = {'A1': ('Art. 50(1)', 'Disclose AI interaction', False), 'A2': ('Art. 50(2)', 'Mark AI-generated content', False),
       'A3': ('Art. 50(4)', 'Disclose deep fakes', False), 'A4': ('Art. 50(3)', 'Emotion / biometric AI notice', False),
       'A7': ('Art. 12', 'Event logging', True), 'A8': ('Art. 14', 'Human oversight', True), 'A9': ('Art. 15(4)', 'Robustness to errors', True),
       'A12': ('Art. 10', 'Data governance', True), 'A13': ('Art. 13', 'Interpretable output', True), 'A14': ('Art. 26(11)', 'Inform affected persons', True)}
def label(c):
    if c in REG: a, n, hr = REG[c]; return f"{a} · {n}{'*' if hr else ''}"
    return f"{SHORT(c)} · {LABEL.get(c) or NAME.get(c, c)}"

# ---------- aggregate ----------
apps = sorted(os.path.basename(f)[:4] for f in glob.glob(RUN + '/P*.results.json'))
risk = {d: collections.Counter() for d in TOTAL_CATS}               # specific risks per dimension
status = {d: collections.Counter() for d in TOTAL_CATS}             # observed / partly / not / none
app_dim = {d: set() for d in TOTAL_CATS}
app_cat = collections.defaultdict(set)                              # category -> apps with >=1 specific risk
cat_status = collections.defaultdict(collections.Counter)
app_cat_meas = collections.defaultdict(set)                         # category -> apps with >=1 specific risk with a measure observed (fully or partly)
sr_per_app = {d: collections.Counter() for d in TOTAL_CATS}
for a in apps:
    for x in json.load(open(f'{RUN}/{a}.results.json'))['results']:
        c = x['category']; d = DIM[c]
        for k in x['conditions']:
            risk[d]['n'] += 1; sr_per_app[d][a] += 1; app_dim[d].add(a); app_cat[c].add(a)
            if not k['looked_for']: s = 'none'
            elif not k['found']: s = 'not'
            else:
                po = {str(p) if str(p).startswith('#') else '#' + str(p) for p in (k.get('partial_only') or [])}
                s = 'part' if set(k['found']) <= po else 'obs'
            status[d][s] += 1; cat_status[c][s] += 1
            if s in ('obs', 'part'): app_cat_meas[c].add(a)
NA = len(apps)
hr_apps = 0; hr_by = collections.Counter()
for a in apps:
    v = json.load(open(f'{RUN}/{a}.facts.json')).get('high_risk_purpose', {}).get('value', 'none')
    if v and v != 'none': hr_apps += 1; hr_by[v] += 1
fmt = lambda n: f'{n:,}'
pct = lambda a, b: round(100 * a / b) if b else 0

def top(dim, n=None):
    cats = [c for c in app_cat if DIM[c] == dim]
    cats.sort(key=lambda c: (-len(app_cat[c]), c))
    return cats[:n] if n else cats

stats = {'apps': NA, 'high_risk_apps': hr_apps, 'high_risk_purposes': dict(hr_by),
         'by_dimension': {d: {'specific_risks': risk[d]['n'], 'apps': len(app_dim[d]), 'categories_present': len([c for c in app_cat if DIM[c] == d]),
                              **{k: status[d][k] for k in ('obs', 'part', 'not', 'none')}} for d in TOTAL_CATS},
         'category_apps': {c: len(v) for c, v in app_cat.items()}, 'category_apps_with_measure': {c: len(v) for c, v in app_cat_meas.items()}}
os.makedirs(os.path.join(ROOT, 'data/analysis'), exist_ok=True)
json.dump(stats, open(os.path.join(ROOT, 'data/analysis/slides_stats_run2.json'), 'w'), indent=1)

# ---------- svg helpers ----------
def pt(r, a): return 300 + r * math.sin(a), 300 - r * math.cos(a)
def arc(r_out, r_in, a0, a1, color, ring=True):
    large = 1 if a1 - a0 > math.pi else 0
    x0, y0 = pt(r_out, a0); x1, y1 = pt(r_out, a1)
    if ring:
        xi1, yi1 = pt(r_in, a1); xi0, yi0 = pt(r_in, a0)
        d = f'M{x0:.1f} {y0:.1f} A{r_out} {r_out} 0 {large} 1 {x1:.1f} {y1:.1f} L{xi1:.1f} {yi1:.1f} A{r_in} {r_in} 0 {large} 0 {xi0:.1f} {yi0:.1f} Z'
    else:
        d = f'M300 300 L{x0:.1f} {y0:.1f} A{r_out} {r_out} 0 {large} 1 {x1:.1f} {y1:.1f} Z'
    return f'<path d="{d}" fill="{color}" stroke="#F7F6F2" stroke-width="4"/>'
def slices(vals, colors, r_out, r_in, ring=True):
    tot = sum(vals); a = 0; out = []; mids = []
    for v, c in zip(vals, colors):
        if v <= 0: mids.append(None); continue
        w = 2 * math.pi * v / tot
        if w > 2 * math.pi - 1e-6: w = 2 * math.pi - 1e-4
        out.append(arc(r_out, r_in, a, a + w, c, ring)); mids.append(a + w / 2); a += w
    return out, mids

# ---------- slide 4: risks ----------
ds = ['security', 'privacy', 'regulation']; tot = sum(risk[d]['n'] for d in ds)
paths, _ = slices([risk[d]['n'] for d in ds], [COL[d][0] for d in ds], 288, 170)
leg = ''
for i, d in enumerate(ds):
    n = risk[d]['n']; na = len(app_dim[d]); cats = stats['by_dimension'][d]['categories_present']
    cov = f'all {TOTAL_CATS[d]}' if cats == TOTAL_CATS[d] else f'{cats} of {TOTAL_CATS[d]}'
    leg += (f'<div class="group" style="--i:{i}"><div class="ghead"><div class="dot" style="background:{COL[d][0]}"></div><p class="gtitle">{TITLE[d]} · {pct(n, tot)}%</p></div>'
            f'<div class="sub"><p class="stext">{fmt(n)} specific risks in {"all " if na == NA else ""}{na} applications (≈{round(n / max(na, 1))} each)</p></div>'
            f'<div class="sub"><p class="stext muted">covering {cov} risk categories</p></div></div>\n')
absent = {d: [c for c in [e['id'] for e in (chk['security']['entries'] if d == 'security' else chk['privacy']['entries'])] if DIM[c] == d and c not in app_cat] for d in ('security', 'privacy')}
absent['regulation'] = [a['id'] for a in chk['ai_specific_regulation'] if a['id'] not in app_cat]
nf = '; '.join(f"{TITLE[d].lower()} {', '.join(SHORT(c) for c in absent[d])}" for d in ds if absent[d])
risks = f'''<section id="risks">
<h2 class="title">Identified specific risks</h2>
<div class="pierow">
<svg class="pie" width="600" height="600" viewBox="0 0 600 600" aria-label="Donut chart of {tot} specific risks: security {risk['security']['n']}, privacy {risk['privacy']['n']}, EU AI Act {risk['regulation']['n']}.">{''.join(paths)}<text x="300" y="300" text-anchor="middle" class="pc-num">{fmt(tot)}</text><text x="300" y="356" text-anchor="middle" class="pc-lab">specific risks</text></svg>
<div class="legend">
{leg}</div>
</div>
<aside>Step 2, rule-based. For each application the fact-extraction agent lists its objects (routes, model calls, tools, sinks, data flows, data stores, mechanisms) and records facts about what each does; a script derives the risks with 179 fixed rules in a checklist of 70 risk categories (security 39, privacy 21, EU AI Act 10). A specific risk is one triggered rule of one category on one object (e.g. unauthorised access, or insecure direct object reference, on the same route). Counts are specific risks; one object can carry several. The dimensions use different catalogues, so their counts are not directly comparable. Not found in any application: {nf or 'none'}. A specific risk means exposure; whether it is mitigated is step 3. {NA} applications.</aside>
</section>
'''
open(os.path.join(SLIDES, 'risks.html'), 'w').write(risks)

# ---------- slide 5/7: common categories ----------
def col(dim, i, rows):
    return f'<div class="cmcol" style="--i:{i}"><p class="cmhead" style="color:{COL[dim][0]}">{rows[0]}</p>\n{rows[1]}</div>\n'
def head(dim):
    if dim == 'regulation': return 'EU AI Act'
    return f'{TITLE[dim]} (top 10 of {TOTAL_CATS[dim]})'
TOPS = {d: top(d, 10) if d != 'regulation' else sorted(app_cat_reg := [c for c in app_cat if DIM[c] == 'regulation'], key=lambda c: (-len(app_cat[c]), c)) for d in ds}
esc = lambda s: s.replace('&', '&amp;')
rows5 = {d: ''.join(f'<div class="cmrow"><p class="cmname">{esc(label(c))}</p><p class="cmnum">{pct(len(app_cat[c]), NA)}%</p><div class="cmtrack"><div class="cmseg" style="width:{100 * len(app_cat[c]) / NA:.1f}%;background:{COL[d][0]}"></div></div></div>\n' for c in TOPS[d]) for d in ds}
apps_txt = {d: ', '.join(f'{SHORT(c) if d != "regulation" else REG[c][0]} {len(app_cat[c])}' for c in TOPS[d]) for d in ds}
common_risks = f'''<section id="common-risks" class="hasfoot">
<h2 class="title">Common risk categories</h2>
<p class="bsub2">% of the {NA} applications with at least one specific risk in the category</p>
<div class="cmcols">
{''.join(col(d, i, (head(d), rows5[d])) for i, d in enumerate(ds))}</div>
<p class="src">LLM: OWASP LLM Top 10 · A: OWASP Top 10 · R: EDPB · P: OWASP Privacy Top 10 · * high-risk apps only ({hr_apps})</p>
<aside>Step 2 identifies specific risks from the code: a place where a risk could occur. It does not test exploitability and does not consider measures; measures are on the next slides. Each bar: share of the {NA} applications with at least one specific risk in the category. Security: 10 most frequent of 39 categories (OWASP Top 10 for LLM Applications 2026 = LLM, OWASP Top 10:2025 = A); {fmt(risk['security']['n'])} specific security risks. Applications: {apps_txt['security']}. Privacy: 10 most frequent of 21 categories (EDPB AI Privacy Risks &amp; Mitigations: LLMs = R, OWASP Top 10 Privacy Risks v2.0 = P); {len(app_dim['privacy'])} applications, {fmt(risk['privacy']['n'])} specific privacy risks. Applications: {apps_txt['privacy']}. EU AI Act: all requirements that occur; * high-risk requirement, applies only to the {hr_apps} high-risk applications ({', '.join(f'{k} {v}' for k, v in sorted(hr_by.items()))}); {len(app_dim['regulation'])} applications, {fmt(risk['regulation']['n'])} specific risks. Applications: {apps_txt['regulation']}. Specific risks, not confirmed vulnerabilities or violations.</aside>
</section>
'''
open(os.path.join(SLIDES, 'common-risks.html'), 'w').write(common_risks)

LIGHT = {'security': '#BFD8F6', 'privacy': '#FAD2BD', 'regulation': '#B3EADF'}
MID = {'security': '#7FAFEA', 'privacy': '#F8A878', 'regulation': '#66D1BA'}
def row7(d, c):
    st = cat_status[c]; n = st['obs'] + st['part'] + st['not']
    if n == 0: return ''
    o, p, x = (100 * st[k] / n for k in ('obs', 'part', 'not'))
    a, b = o, o + p
    g = f'linear-gradient(90deg,{COL[d][0]} 0%,{COL[d][0]} {a:.1f}%,{MID[d]} {a:.1f}%,{MID[d]} {b:.1f}%,{LIGHT[d]} {b:.1f}%,{LIGHT[d]} 100%)'
    # one element per bar (a slide holds at most 200 elements)
    return (f'<div class="cmrow"><p class="cmname">{esc(label(c))}</p><p class="cmnum">{round(o)}%</p><div class="cmtrack">'
            f'<div class="cmseg" style="width:100%;background:{g}"></div></div></div>\n')
rows7 = {d: ''.join(row7(d, c) for c in TOPS[d]) for d in ds}
low = sorted(((c, (cat_status[c]['obs'] + cat_status[c]['part']) / max(1, cat_status[c]['obs'] + cat_status[c]['part'] + cat_status[c]['not']), cat_status[c]['obs'] + cat_status[c]['part'] + cat_status[c]['not']) for c in app_cat if len(app_cat[c]) >= 10), key=lambda t: t[1])[:3]
extxt = '; '.join(f"{label(c).split(' · ')[1].rstrip('*')} {round(100 * r)}% of {n:,} specific risks" for c, r, n in low)
common_measures = f'''<section id="common-measures" class="hasfoot">
<h2 class="title">Measures for common risks</h2>
<p class="bsub2">% of the specific risks of each category with a recommended measure observed · dark: observed · medium: partly · light: not observed</p>
<div class="cmcols">
{''.join(col(d, i, (head(d), rows7[d])) for i, d in enumerate(ds))}</div>
<p class="src">LLM: OWASP LLM Top 10 · A: OWASP Top 10 · R: EDPB · P: OWASP Privacy Top 10 · * high-risk apps only ({hr_apps})</p>
<aside>For each common risk category (same categories and order as the previous slide, which counts applications; this slide counts specific risks, so a category can be common across applications and still have few or many measures per risk; not ranked by measures): the full bar is all specific risks of the category in the {NA} applications; dark = a recommended measure is observed, medium = observed only in part, light = no recommended measure observed. The percentage counts only the specific risks with a measure observed (dark); those observed only in part (medium) are not included in it. Unit: specific risks, each judged on its own object (not \"at least one measure somewhere in the application\"). Lowest examples: {extxt}. Effectiveness is not judged; only measures active in the shipped default configuration count.</aside>
</section>
'''
open(os.path.join(SLIDES, 'common-measures.html'), 'w').write(common_measures)

# ---------- slide 6: measures overall ----------
ALL = collections.Counter()
for d in ds:
    for k in ('obs', 'part', 'not', 'none'): ALL[k] += status[d][k]
INNER = ('#14213D', '#8C9BB5', '#D5DAE3'); LAB = ('#FFFFFF', '#14213D', '#14213D')
cnt = lambda c: c['obs'] + c['part'] + c['not']
inner_vals = [ALL['obs'], ALL['part'], ALL['not']]
ip, imid = slices(inner_vals, INNER, 188, 0, ring=False)
labels = ''
for v, m, lc, i in zip(inner_vals, imid, LAB, range(3)):
    if m is None or v / sum(inner_vals) < 0.05: continue
    x, y = pt(119, m); size = 40 if v / sum(inner_vals) >= 0.2 else 32
    labels += f'<text x="{x:.0f}" y="{y + size * 0.35:.0f}" text-anchor="middle" style="font-family:Montserrat,Arial,sans-serif;font-size:{size}px;font-weight:700" fill="{lc}">{pct(v, sum(inner_vals))}%</text>\n'
outer_vals = []; outer_cols = []
for d in ds:
    for i, k in enumerate(('obs', 'part', 'not')): outer_vals.append(status[d][k]); outer_cols.append(COL[d][i])
op, _ = slices(outer_vals, outer_cols, 288, 200)
share = lambda d: pct(cnt(status[d]), sum(cnt(status[x]) for x in ds))
groups = ''
for i, (name, c, cl) in enumerate([('All', ALL, INNER)] + [(TITLE[d], status[d], COL[d]) for d in ds]):
    n = cnt(c)
    groups += (f'<div class="group" style="--i:{i}">\n<div class="ghead"><div class="dot" style="background:{cl[0]}"></div><p class="gtitle">{name} · {fmt(n)}</p></div>\n'
               f'<div class="sub"><div class="sdot" style="background:{cl[0]}"></div><p class="stext"><b>{pct(c["obs"], n)}%</b> observed</p><div class="sdot" style="background:{cl[1]}"></div><p class="stext"><b>{pct(c["part"], n)}%</b> partly</p><div class="sdot" style="background:{cl[2]}"></div><p class="stext"><b>{pct(c["not"], n)}%</b> not observed</p></div>\n</div>\n')
nn = cnt(ALL)
detail = '. '.join(f"{TITLE[d]}: {fmt(cnt(status[d]))}, {pct(status[d]['obs'], cnt(status[d]))}% / {pct(status[d]['part'], cnt(status[d]))}% / {pct(status[d]['not'], cnt(status[d]))}%" for d in ds)
measures = f'''<section id="measures-overall" class="hasfoot">
<h2 class="title">Measures in code for risks</h2>
<div class="pierow">
<svg class="pie" width="600" height="600" viewBox="0 0 600 600" aria-label="Two-ring pie chart of {nn} specific risks. Inner pie, all risks: {pct(ALL['obs'], nn)}% measures observed, {pct(ALL['part'], nn)}% observed but only in part, {pct(ALL['not'], nn)}% no measure. Outer ring: the same split within security ({share('security')}% of risks), privacy ({share('privacy')}%) and EU AI Act ({share('regulation')}%).">
{chr(10).join(ip)}
{chr(10).join(op)}
{labels}</svg>
<div class="legend mlegend3">
{groups}<p class="stext muted" style="font-size:30px;margin:0">Inner pie: all specific risks · outer ring: security, privacy, EU AI Act</p>
</div>
</div>
<p class="src" style="width:auto;box-sizing:border-box">partly: a recommended measure is observed, but covers only part of the risk</p>
<aside>Unit: specific risks. For each risk category, an object triggers one or more rules of the category (e.g. unauthorised access and IDOR on the same route); each triggered rule is one specific risk. A specific risk is "observed" when the code shows a measure the framework recommends for that rule on that object, active in the shipped default configuration; "partly" when the measure found covers only part of the object or only part of the recommendation (e.g. minimum password length without a common-password check); "not observed" when none is found. No effectiveness rating. All: {fmt(nn)} specific risks, {pct(ALL['obs'], nn)}% observed ({fmt(ALL['obs'])}), {pct(ALL['part'], nn)}% partly ({fmt(ALL['part'])}), {pct(ALL['not'], nn)}% not observed ({fmt(ALL['not'])}). {detail}. Not shown: {fmt(ALL['none'])} specific risks for which the framework recommends no code measure. Measures the agent could not decide count as not observed. Where an application's AI features are off in the shipped default configuration (e.g. a mock mode), few AI risks are triggered; this does not mean low AI risk. The dimensions use different catalogues, so their counts are not directly comparable. {NA} applications.</aside>
</section>
'''
open(os.path.join(SLIDES, 'measures-overall.html'), 'w').write(measures)
print(json.dumps({'apps': NA, 'total_specific_risks': tot, **{d: stats['by_dimension'][d] for d in ds}}, indent=1))

# ---------- slide: per application ----------
per_app = {}
for a in apps:
    c = collections.Counter()
    for x in json.load(open(f'{RUN}/{a}.results.json'))['results']:
        for k in x['conditions']:
            if not k['looked_for']: continue
            if not k['found']: c['not'] += 1
            else:
                po = {str(p) if str(p).startswith('#') else '#' + str(p) for p in (k.get('partial_only') or [])}
                c['part' if set(k['found']) <= po else 'obs'] += 1
    per_app[a] = c['obs'] / max(1, sum(c.values()))
import statistics
vals = sorted(100 * v for v in per_app.values()); N = len(vals)
med = statistics.median(vals); q1, q3 = vals[N // 4], vals[3 * N // 4]
BINS = [(0, 10), (10, 20), (20, 30), (30, 40), (40, 50), (50, 60), (60, 70), (70, 101)]
cnts = [sum(lo <= v < hi for v in vals) for lo, hi in BINS]; mx = max(cnts)
rows = ''.join(f'<div class="bar" style="--i:{i};grid-template-columns:200px 1fr 90px"><p class="blab">{lo}–{"100" if hi > 100 else hi}%</p><div class="btrack"><div class="bfill" style="--w:{100 * n / mx:.1f}%;--c:#257de0"></div></div><p class="bval">{n}</p></div>\n'
               for i, ((lo, hi), n) in enumerate(zip(BINS, cnts)))
open(os.path.join(SLIDES, 'per-app.html'), 'w').write(f'''<section id="per-app" class="hasfoot">
<h2 class="title">Measures observed per application</h2>
<p class="bsub2">How much of their risks do the {NA} applications cover with measures in the code?</p>
<div class="bars">
{rows}</div>
<p class="src">Share of risks covered (left) · number of applications (right) · {NA} applications</p>
<aside>Each application has its own share: the specific risks with a recommended measure observed (fully, not only in part), divided by all its specific risks that have a recommended code measure. Each bar counts the applications whose share falls in that range. No application is named. A high or low share does not mean an application is safe or unsafe: it depends on which risks the application has (for example, applications whose AI features are off in the shipped default configuration trigger few AI risks) and on how much of the code was read; effectiveness is not judged. Median {round(med)}%, middle half {round(q1)}% to {round(q3)}%, range {round(vals[0])}% to {round(vals[-1])}%.</aside>
</section>
''')
print('per-app bars', cnts)
