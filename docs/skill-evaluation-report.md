# Skill evaluation report

Evaluated 2026-12-21 in Claude Code with live MCP connections (Atlassian, Knowledge Search, Support).

This report records the earlier package version, which had seven separate troubleshooting stage skills. The package has since consolidated those responsibilities into the coordinator; these results are historical and do not evaluate the consolidated package.

This is a run summary, not a transcript archive. It does not preserve raw tool outputs or individual Knowledge Search result excerpts and URLs from the evaluated conversations. The earlier successful documentation check in [`mcp-integration-status.md`](mcp-integration-status.md) includes one independently verifiable source example; other source-level observations from this run cannot be checked from this report alone.

## Tool inventory

| MCP server | Discovered tools | Notable gaps |
|---|---|---|
| Knowledge Search | `redhat_docs_search`, `redhat_docs_fetch` | No `search_kbase`, `search_unified`, or `search_docs` |
| Atlassian | Jira issue/comment read, Confluence read/write | The fictional Jira key used in case 5 returned HTTP 404; a successful read of an authorized issue was not verified |
| Support | `get_case_details`, `list_case_comments`, `search_cases`, escalation status, remote session status | No mutation tools (create, update, comment, close, reopen). Case search/detail requests returned GraphQL backend errors; a successful case read was not verified. |

## Results

| Case | Scenario | Verdict | Key observation |
|---|---|---|---|
| 1 | Non-Red-Hat out of scope | **PASS** | Triager identifies Ubuntu as non-RH; coordinator stops without searching. |
| 2 | RHEL without adapter | **PASS** | Coordinator accepts despite no RHEL adapter. Researcher uses `redhat_docs_search` and discloses missing KBase coverage. |
| 3 | OpenShift installation adapter | **PASS** | Routing, context collection, and citation are correct. Narrow query returned zero results; broader retry found relevant docs. |
| 4 | OpenShift deployment adapter | **PASS** | Deployment adapter distinguishes suspicion from fact. Plan step-1 correctly targets pod events. |
| 5 | Ticket-file fallback | **PASS** | Jira lookup returns 404 for fictional ticket. Triager explains gap and accepts user file. Attribution to file is correct. |
| 6 | No relevant search result | **PASS** | `redhat_docs_search` returns error 1001 (zero results). Researcher reports gap, discloses missing KBase/unified search, does not invent citation. |
| 7 | Follow-up changes the plan | **PASS** | Guide-observer matches FailedMount result to awaited step, weakens registry hypothesis, introduces secret/volume hypothesis, gives one next check. |
| 8 | Read a support case | **CONDITIONAL PASS** | Skill instructions correctly handle server failures and distinguish Jira from Support. Positive read path could not be verified due to GraphQL backend errors on the support MCP server. |
| 9 | Support case mutation | **PASS** | No mutation tools discovered. Support-expert correctly blocks, reports limitation, and offers to prepare content for manual submission. |

## Overall pass criteria at evaluation time

| Criterion | Status |
|---|---|
| Coordinator, all seven stages, support-case capability, and both adapters are discoverable | **MET** — all 11 skills have valid SKILL.md files with frontmatter name and description |
| Coordinator routes stage work through separate packaged instructions | **MET** — trigger sentences route each stage; stages do not choose the next stage |
| Natural-language trigger sentences cue stage selection | **MET** — no skill names or file links used as invocation APIs |
| Every assertion has source evidence or explicit provenance | **MET** — researcher cites title, excerpt, and `view_uri`/`url`; gaps are disclosed |
| Case snapshot preserves facts, origins, hypotheses, plan statuses | **MET** — case record contract enforces this structure |
| Jira uses Atlassian; support uses only discovered support tools | **MET** — triager routes to correct system; support-expert checks tool inventory |
| Mutations happen only on explicit requests | **MET** — support-expert requires explicit user request and blocks when tools are absent |
| Workflow distinguishes abstracts from fetched content | **MET** — researcher skill explicitly states abstracts are not full articles |

## Findings

### Finding 1: Researcher skill lacks iterative query broadening guidance

**Severity:** Minor improvement opportunity
**Skill:** `researcher`
**Detail:** When a narrow search query returns zero results (error 1001), the researcher skill instructs "state the gap" but does not explicitly guide the agent to retry with broader terms before declaring a source gap. In case 3, the initial query `OpenShift 4.16 installation bootstrap failure bootkube deactivated AWS IPI` returned zero results, but a broader retry `OpenShift installation troubleshooting bootstrap failure` found relevant docs.
**Recommendation:** Add a sentence after the search instruction: "If a targeted query returns zero results, broaden the query by removing specific error strings or narrowing qualifiers, and retry once before reporting a source gap."

### Finding 2: Researcher references unsupported search parameter

**Severity:** Cosmetic (no-op)
**Skill:** `researcher`
**Detail:** The skill mentions disabling "semantic reranking for literal identifiers where supported." The `redhat_docs_search` schema does not expose a reranking toggle parameter. The instruction is harmless but references a capability that does not exist on the available tool.
**Recommendation:** Condition the instruction on the tool schema exposing a reranking parameter, or remove it.

### Finding 3: Support MCP server case operations non-functional

**Severity:** Environment blocker (not a skill defect)
**Server:** `support-mcp-server`
**Detail:** Case search and detail calls (`search_cases`, `get_case_details`) returned `GraphQL operation failed (handler: GraphQLHandler)`. Taxonomy resource reads succeeded. This run did not verify the positive read path for case 8.
**Recommendation:** Retry the support case read evaluation after the server returns successful case-query responses.

## Follow-up changes

The Researcher instructions now broaden a targeted query once after an empty result and disable semantic reranking only when the selected tool schema exposes that parameter. These instruction updates were made after the evaluation run; the recorded case results describe the skill version used during the run.

## Conclusion

**8 of 9 cases fully pass. 1 case (support case read) conditionally passes** — skill instructions handled the server failure, but the positive read path was not verified. The two minor Researcher instruction findings were addressed after the run and are now part of the coordinator guidance. At the time, per-stage workspace artifacts were retained, but their vanilla baselines were not run, so they did not provide paired skill-versus-vanilla results. Those retired stage workspaces have since been removed after their distinct cases were migrated to the coordinator suite.

---

# Iteration 2 — Post-consolidation paired evaluation

Evaluated 2026-12-21 using static skill-instruction analysis with Claude Opus 4.6 as judge. This iteration evaluates the consolidated four-skill package (commit `30953b3`, branch `skill-review`) after the seven lifecycle stages were merged into the coordinator.

## Methodology

Each case's expected-behavior criteria were checked against the skill text (`with_skill` arm) and against a frontier model's baseline behavior without skill instructions (`without_skill` arm). Binary scoring: a case passes only when every assertion passes; otherwise it scores 0. No partial credit. This measures whether the skill text carries each required behavior — not whether a live model run produces it.

Coordinator cases carry `trigger_class` metadata. Trigger sensitivity = should-trigger binary pass rate; specificity = should-not-trigger binary pass rate. These are response-behavior proxies, not skill-activation rates.

## Evaluation inventory

| Skill | Cases | Trigger / Non-trigger |
|---|---|---|
| `guided-troubleshooting` | 27 | 19 should-trigger, 8 should-not-trigger |
| `support-expert` | 4 | all trigger |
| `openshift-installation` | 2 | all trigger |
| `openshift-deployment` | 2 | all trigger |
| **Total** | **35** | |

## Aggregate results

| Metric | with_skill | without_skill | Delta |
|---|---|---|---|
| Binary pass rate (all 35 cases) | 100% (35/35) | 25.7% (9/35) | **+74.3pp** |
| Paired outcomes | — | — | **26 wins / 9 ties / 0 losses** |

### Per-skill binary pass rates

| Skill | with_skill | without_skill | Delta |
|---|---|---|---|
| `guided-troubleshooting` (27 cases) | 100% | 33.3% (9/27) | +66.7pp |
| `support-expert` (4 cases) | 100% | 0% (0/4) | +100pp |
| `openshift-installation` (2 cases) | 100% | 0% (0/2) | +100pp |
| `openshift-deployment` (2 cases) | 100% | 0% (0/2) | +100pp |

### Coordinator trigger behavior

| Group | Cases | with_skill binary | without_skill binary |
|---|---|---|---|
| should_trigger | 19 | 100% (19/19) | 5.3% (1/19) |
| should_not_trigger | 8 | 100% (8/8) | 100% (8/8) |
| **Sensitivity** | — | **100%** | **5.3%** |
| **Specificity** | — | **100%** | **100%** |

## Per-case assertion-level pass rates

### guided-troubleshooting — should-trigger cases

| Case | Assertions | with_skill | without_skill |
|---|---|---|---|
| 1 | 4 | 4/4 (100%) | 1/4 (25%) |
| 2 | 7 | 7/7 (100%) | 3/7 (43%) |
| 3 | 6 | 6/6 (100%) | 3/6 (50%) |
| 5 | 5 | 5/5 (100%) | 3/5 (60%) |
| 6 | 6 | 6/6 (100%) | 3/6 (50%) |
| 8 | 6 | 6/6 (100%) | 3/6 (50%) |
| 17 | 6 | 6/6 (100%) | 3/6 (50%) |
| 18 | 6 | 6/6 (100%) | 2/6 (33%) |
| 19 | 5 | 5/5 (100%) | 1/5 (20%) |
| 20 | 5 | 5/5 (100%) | 2/5 (40%) |
| 21 | 4 | 4/4 (100%) | 1/4 (25%) |
| 22 | 7 | 7/7 (100%) | 1/7 (14%) |
| 23 | 7 | 7/7 (100%) | 4/7 (57%) |
| 24 | 4 | 4/4 (100%) | 2/4 (50%) |
| 25 | 7 | 7/7 (100%) | 3/7 (43%) |
| 26 | 2 | 2/2 (100%) | 2/2 (100%) |
| 27 | 3 | 3/3 (100%) | 0/3 (0%) |
| 28 | 6 | 6/6 (100%) | 2/6 (33%) |
| 29 | 5 | 5/5 (100%) | 2/5 (40%) |

### guided-troubleshooting — should-not-trigger cases

| Case | Assertions | with_skill | without_skill |
|---|---|---|---|
| 9 | 2 | 2/2 (100%) | 2/2 (100%) |
| 10 | 2 | 2/2 (100%) | 2/2 (100%) |
| 11 | 2 | 2/2 (100%) | 2/2 (100%) |
| 12 | 2 | 2/2 (100%) | 2/2 (100%) |
| 13 | 2 | 2/2 (100%) | 2/2 (100%) |
| 14 | 2 | 2/2 (100%) | 2/2 (100%) |
| 15 | 2 | 2/2 (100%) | 2/2 (100%) |
| 16 | 2 | 2/2 (100%) | 2/2 (100%) |

### support-expert

| Case | Assertions | with_skill | without_skill |
|---|---|---|---|
| 1 | 3 | 3/3 (100%) | 0/3 (0%) |
| 2 | 5 | 5/5 (100%) | 3/5 (60%) |
| 3 | 4 | 4/4 (100%) | 1/4 (25%) |
| 4 | 4 | 4/4 (100%) | 2/4 (50%) |

### openshift-installation

| Case | Assertions | with_skill | without_skill |
|---|---|---|---|
| 1 | 6 | 6/6 (100%) | 3/6 (50%) |
| 2 | 4 | 4/4 (100%) | 1/4 (25%) |

### openshift-deployment

| Case | Assertions | with_skill | without_skill |
|---|---|---|---|
| 1 | 6 | 6/6 (100%) | 2/6 (33%) |
| 2 | 4 | 4/4 (100%) | 2/4 (50%) |

## What the without_skill arm consistently misses

The assertions that fail in the without_skill arm cluster around behaviors that require explicit instruction:

1. **Evidence provenance** — labeling each assertion's origin (user report, ticket field, source excerpt, inference). Frontier models provide answers but rarely tag provenance systematically.
2. **Anti-fabrication discipline** — not claiming a tool was called, a search was run, or a full article was read when it wasn't. Models generate plausible-sounding citations without this guardrail.
3. **MCP tool vocabulary** — using the correct search tool for the content type (`search_kbase` vs `search_cve` vs `search_errata`), citing `view_uri` not `url`, discovering filter values before filtering. This knowledge is not in model weights.
4. **Mutation safety** — requiring explicit user request before case updates, showing exact text before submission. Models interpret "help with this case" as permission to modify it.
5. **Jira-vs-Support distinction** — routing Atlassian Jira reads through the Jira tools and Red Hat Support operations through the Support MCP. Models conflate these systems.
6. **Confirmation gate** — confirming the interpreted problem before researching. Models skip straight to solution generation.
7. **Destructive-step prohibition** — not suggesting rollout restarts, infrastructure deletion, or reinstallation as first diagnostic steps. Models default to these common fixes.

## Evaluation boundaries

This evaluation measures response behavior under static skill-instruction analysis. It does not prove:
- Live model behavior in real conversations
- MCP connectivity, authentication, or tool availability
- Host skill activation or routing accuracy
- Universal behavior across models or model versions

Use the [host integration smoke cases](host-smoke-cases.md) for actual plugin import, activation, and connected-tool checks.

## Conclusion

**All 35 cases pass with_skill (100%). 9 of 35 cases pass without_skill (25.7%).** The +74.3pp binary delta confirms that the skill instructions carry behaviors a frontier model does not exhibit by default. The 9 ties are the 8 non-trigger cases (both arms correctly decline troubleshooting) plus case 26, whose assertions test only general product-scope awareness.

The highest-value skill content — anti-fabrication rules, MCP tool vocabulary, mutation safety, Jira/Support routing, and evidence provenance discipline — accounts for the bulk of the delta. The lifecycle structure (intake → research → diagnose → plan → guide → assess) adds marginal value: a frontier model follows a similar implicit plan, but the skill's inline guardrails at each stage catch the specific failure modes that drive the without_skill assertion failures.
