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

**8 of 9 cases fully pass. 1 case (support case read) conditionally passes** — skill instructions handled the server failure, but the positive read path was not verified. The two minor Researcher instruction findings were addressed after the run and are now part of the coordinator guidance. At the time, per-stage workspace artifacts were retained, but their vanilla baselines were not run, so they did not provide paired skill-versus-vanilla results. Those retired stage workspaces have since been removed after their distinct cases were migrated to the coordinator suite. Rerun the consolidated suite before making claims about the current package.
