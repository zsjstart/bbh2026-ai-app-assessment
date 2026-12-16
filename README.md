# Code assessment of AI applications: risk exposure and recommended measures

Method and scripts of an independent study of AI applications built at Big Berlin Hack 2026. The study asks whether the builders incorporated security, privacy and AI-specific regulatory requirements into their code.

This repository holds the **method only**: rules, agent definitions, scripts and aggregated numbers. It does not contain the applications' code or any per-application result, and it names no team or application.

## What is measured

- **Potential risk (exposure).** What the code does makes a risk possible: a place where a risk could occur. Exploitability is not tested.
- **Recommended measure observed.** The code shows a measure that the framework (OWASP LLM/Agentic/Web/Mobile Top 10, EDPB LLM privacy risks, OWASP Privacy Top 10, MASVS-PRIVACY, EU AI Act) recommends for that risk. Effectiveness is not judged.
- **Unit: the specific risk.** A *specific risk* is one triggered rule of one risk category on one object (for example "unauthorised access" on one route). 179 rules in 70 risk categories (security 39, privacy 21, EU AI Act 10).
- **Default configuration.** Only the shipped default counts: code defaults and files the code actually loads. A measure that only works after a setting is changed is not counted; template files such as `.env.example` do not count.
- **Observed / partly / not observed.** "Partly": a recommended measure is found but covers only part of the object or part of the recommendation.

## The three steps

1. **Mapping agent** (`.claude/agents/bbh-app-decomposer.md`): reads the code and writes the architecture (components, entry points, data flows, data stores) and an object inventory (routes, model calls, tools, sinks). Description only, no risks. Validated by `scripts/validate_architecture.py`.
2. **Fact-extraction agent** (`.claude/agents/bbh-risk-facts.md`): records facts about every object from a fixed list of facts and allowed values (`docs/methods/risk_facts.md`). It records no risk and no judgement. A script (`scripts/derive_risks_from_facts.py`) derives the specific risks with the fixed rules.
3. **Measure-checking agent** (`.claude/agents/bbh-measure-facts.md`): for each specific risk, checks whether the recommended measures (`docs/methods/condition_measures.md`, criteria in `docs/rules_framework_only/<category>.md`) are present in the code, and records each implementation with two evidence points. A script (`scripts/expand_measures.py`) turns the records into observed / partly / not observed.

So the agents only extract facts or check measures; **scripts apply the rules**.

## Large repositories

One agent handles one step of one repository, up to a size limit. Above it, a script (`scripts/large_repo.py`), never an agent, splits the work:

- Step 2: groups of at most 25 objects (routes, model calls, tools, sinks) per agent.
- Step 3: shards of at most 1,500 object checks (one measure checked on one object) per agent.
- Every agent writes a read log of the files it actually read; a script compares it with what was assigned.

These limits are provisional and not yet calibrated. Details: `docs/methods/large_repos.md`.

## Limitations

- **Both the risk identification and the measure checks rely on rules.** Where a rule is not defined clearly, an agent can judge inconsistently.
- Observation only: a measure found in the code says nothing about whether it works.

## Layout

| Path | Content |
|---|---|
| `docs/methods/` | risk facts and rules, exposure conditions and measures, large-repository rules |
| `docs/checklists/checklist.json` | the 70 risk categories |
| `docs/rules_framework_only/` | per category: exposure conditions and recommended measures, with their sources |
| `.claude/agents/` | the four agent definitions (Claude Code subagents) |
| `.claude/skills/bbh-pipeline/` | the runbook for running one application through the steps |
| `scripts/` | derivation, expansion, validation, splitting and merging, slide figures |
| `data/analysis/slides_stats_run2.json` | aggregated numbers (all applications together) |
