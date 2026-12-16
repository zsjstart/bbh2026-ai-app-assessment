# Large repositories: when and how work is split (rule, 2026-12-16)

Status: provisional values (marked *), to be calibrated; the structure of the rule is fixed.

## Principle

An agent reads completely only what fits its capacity. The capacity is measured, not assumed: the largest unit of work that agents read to at least 90% of its lines (read log, `scripts/large_repo.py part-coverage`). All split sizes below are this one capacity measured in the unit of each step. A script decides; no agent and no researcher judgement per app.

## Rule

| Step | Size measure | Not split when | Split into |
|---|---|---|---|
| 1 mapping (object inventory) | one agent, always; the routes of its inventory are compared with the routes a script finds (`route-compare`) | no entry on which the two lists differ | the entries on which they differ (script only / agent only) go to one check agent (`bbh-route-check`), which confirms, corrects or rejects each from a few lines of code; the script applies the decisions (`route-apply`); nobody re-identifies the routes |
| 2 fact extraction | objects of the inventory | objects <= **25*** | groups of at most 25* objects (sorted by type and location); one agent per group; each group agent reads whatever code its objects need |
| 3 measure checking | object checks of the task view | checks <= **1,500*** | shards of whole categories, at most 1,500* checks each |

- **Big app** = an app whose size exceeds the value in the "not split when" column of that step. The test is applied per step, to the size of that step's input.
- **Follow-up pass:** after each agent, the read log is compared with its list; unread items are given to one more agent, once. What is still unread after that is reported as a coverage gap, not retried.
- **Reporting:** every app reports its code lines, number of parts or groups, and the share of items read (read log).

## Decision on cost (researcher, 2026-12-16)

Splitting every large repository into parts of 5,000 lines (P122: 39 parts + 4 follow-ups + merge, over 3 million tokens, about 20 times one agent) is **not accepted**. Step 1 is one agent plus the route comparison with a script; only the differing entries are checked, by a check agent that reads a few lines each. On P122 the single agent's inventory had all 176 route registrations that grep finds; the full split produced 230 backend routes (duplicates and different spellings) and 685 objects, mostly user-interface objects, and is kept only as a research result (`data/architecture_run3b/`).

## Calibration (to do)

* values = provisional. Calibrate by running parts of different sizes (e.g. 2k, 5k, 10k lines) on the same apps and choosing the largest size with >= 90% read. Evidence so far (P122): parts of 13,000 to 16,500 lines: none read fully (5 of 5); one part of 10,000 lines in 27 small files: read fully; parts of 3,000 to 5,000 lines: under test.

## Consequence for the existing results

With a 5,000-line limit, 110 of the 141 cloned repositories are "big" (median 14,130 lines). Step 1 of the 123 analysed apps was done by one agent each; for most of them it did not read all the code. This is a limitation of the existing results.
