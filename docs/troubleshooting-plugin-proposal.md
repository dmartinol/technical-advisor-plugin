# Guided Troubleshooting Plugin: working proposal

Status: draft for discussion, 2026-12-21. **Guided Troubleshooting Lifecycle** (GTL) is a working name; **STLC** already commonly means Software Testing Life Cycle. The plugin's purpose is to help a person diagnose and resolve a Red Hat product issue using their existing AI agent. In the first version, the person runs checks and changes in their environment; the agent researches, explains, plans, interprets reported results, and keeps the case coherent. User-reported recovery is useful evidence but is not required to finish this version's workflow.

## Product shape

The product is an AI Plugin for agent hosts that support the [agent plugins standard](https://agent-plugins.org/). It combines:

1. A **main orchestration skill** that owns lifecycle state, user interaction, routing, and completion claims for any Red Hat product troubleshooting request or support-case lifecycle request.
2. Seven separately packaged **troubleshooting stage skills** for triage, framing, research, diagnosis, planning, guide/observe, and assessment/handoff. Each skill description specifies its activation request and examples. The coordinator uses natural-language trigger sentences in the same conversation rather than relying on skill names or file references as a call API; host selection is best-effort. Stage instructions do not start separate agents or select the next stage.
3. A separate **support-case capability skill** for requested Red Hat Support case reads and lifecycle operations. It discovers the actual operations exposed by the support MCP and distinguishes these records from Jira issues. It is a capability alongside the seven stages, not another troubleshooting stage.
4. **Product adapters** that add product-specific context, search recipes, safe checks, and escalation cues without creating a separate lifecycle. OpenShift installation and deployment/configuration are the first adapters.
5. The **Knowledge Search MCP** for Red Hat reference material. Its current tools search Knowledge Base articles, official documentation, CVEs, errata, compliance records, and a unified index. It must not be treated as a ticket reader or lifecycle interface.
6. An **Atlassian MCP** for read-only Jira issue context.
7. A **Red Hat Support MCP** for support-case lifecycle operations when the target host authenticates and exposes those operations. Its endpoint declaration alone does not establish connectivity or available operations.

Distribution targets are public plugin catalogs, including a Red Hat catalog, and the Gemini partner plugin catalog. The supplied Gemini articles establish the high-level pairing of partner-authored skills with MCP and describe a partner catalog. They do not specify a submission format, validation process, or a compatibility guarantee for this plugin. Those details must be checked against current authoring and catalog requirements before packaging.

An installed Agent Plugins 1.0 authoring reference describes a portable root `plugin.json`, `skills/<name>/SKILL.md`, and root `mcp.json` for an existing remote MCP server. The source layout is:

```text
red-hat-guided-troubleshooting/
  plugin.json
  mcp.json
  skills/guided-troubleshooting/SKILL.md
  skills/triager/SKILL.md
  skills/framer/SKILL.md
  skills/researcher/SKILL.md
  skills/diagnostician/SKILL.md
  skills/planner/SKILL.md
  skills/guide-observer/SKILL.md
  skills/assessor-handoff/SKILL.md
  skills/support-expert/SKILL.md
  skills/openshift-installation/SKILL.md
  skills/openshift-deployment/SKILL.md
```

`mcp.json` carries the Knowledge Search, Atlassian, and Red Hat Support endpoint URLs without credentials. Verify current endpoint support, transport, authentication, and exposed operations with each target host before calling a connection ready. Each target host and catalog must also be checked for how it loads skills and connects to the servers.

For portability, keep the required frontmatter `name` as package metadata only. Put the activation condition and at least one triggering request example in each skill's standard `description` field. At handoffs, phrase the requested work as a sentence that can match that description; do not try to activate a stage by naming its package folder or linking to its `SKILL.md`. Use stable lifecycle phase values in case records rather than platform-specific skill names.

### V1 boundary

- The agent guides troubleshooting and does not run commands against the customer's systems or apply changes in their environment. It may read or manage a Red Hat Support case only through operations actually exposed by the support MCP and only when the user explicitly requests the operation. It does not create or update Jira issues. It never claims to have observed results it has not received.
- V1 accepts technical troubleshooting requests across Red Hat products. It uses the general lifecycle skills and Red Hat Knowledge Search for products without a specialized adapter; it must disclose source gaps and avoid unsupported procedures. Third-party products and non-technical domains are out of scope.
- OpenShift installation and deployment/configuration are the first specialized adapters. They enrich the common lifecycle and do not own it.
- A ticket ID is a *reference to case context*, not a request category by itself. The coordinator distinguishes Jira issues, read through the connected Atlassian MCP, from Red Hat Support cases, read or managed through operations actually exposed by the support MCP. When the relevant read connector is unavailable, disconnected, or lacks access, the agent asks for a file containing the relevant ticket details. It must not imply that Knowledge Search can read or manage tickets.
- A factual information question can take a short path through triage, framing/confirmation, source retrieval, and a cited answer. A diagnosis requiring checks uses the full loop.

## Lifecycle and routing

The coordinator exposes the current phase, the facts it is using, and the next action. It may revisit an earlier phase when the user supplies new evidence. Stages return structured results; the coordinator alone decides the next phase.

Support-case management is a separate capability path, not an additional troubleshooting stage. The coordinator routes a clearly identified Red Hat Support case request to it using a natural-language trigger. The capability records the requested operation and observed tool result in the case handoff. A troubleshooting request may use the retrieved case as context and then continue through the seven stages.

Unlike Fullsend's issue and pull request workflow, this first version runs inside an agent conversation. The visible case summary and stage results provide handoffs; no external event queue or durable ticket is assumed.

| Phase | Key decision and work | Required handoff | Next route |
| --- | --- | --- | --- |
| 1. Intake/triage | Is this a Red Hat product request the plugin can help with? Detect urgency, product, symptom, environment, and whether the request cites a ticket. Identify Jira versus Red Hat Support; retrieve context only through the corresponding connector when connected, otherwise request a ticket-details file for reads. | `accepted`, `request_kind`, `reason`, `known_facts`, `missing_facts`, `urgency`, `ticket_context_status` | Out-of-scope response, information path, or framing. Urgent incidents get an explicit support/escalation option. |
| 2. Frame and confirm | Separate the user's facts from assumptions. Ask only for information that changes the next decision. Restate the interpreted goal, environment, and limits in plain language. | `adapted_request`, `assumptions`, `clarification_questions`, `user_confirmed` | Wait for an answer or confirmation; then research. A correction updates the case record and repeats the restatement. |
| 3. Research | Search the most relevant source types, inspect the underlying records where possible, check product and version applicability, and record source URLs and dates. | `evidence[]`, `source_gaps`, `applicability` | Answer a straightforward information question, request missing context, diagnose, or disclose insufficient evidence. |
| 4. Diagnose | Form a small set of candidate causes and select checks that distinguish them. Keep observed facts, source claims, and inferences separate. | `hypotheses[]`, `discriminating_checks[]`, `confidence_rationale` | Plan a next check, return to research, or escalate if the available evidence cannot safely distinguish causes. |
| 5. Plan | Order checks and possible remedies by information value, disruption, and prerequisites. Show the user the plan when multiple steps are needed. | `steps[]`, `stop_conditions`, `decision_criteria` | Guide one step at a time. User feedback may revise the plan. |
| 6. Guide and observe | Present a copyable instruction with the target environment, privilege, expected result, and what to report back. Interpret only output the user actually supplies. | `step_result`, `new_facts`, `next_decision` | Loop through research, diagnosis, or planning; assess a recommendation when evidence is sufficient. |
| 7. Assess and hand off | Check that the proposed diagnosis or action matches the observed evidence and applicable Red Hat references. Summarize what is known, what remains uncertain, and what the user can do next. | `outcome_candidate`, `supporting_evidence`, `case_summary`, `next_action` | Give an evidence-backed recommendation, mark general guidance as such, or prepare an escalation summary. The coordinator validates the candidate and records the final outcome. A later user result can reopen the case. |

### Terminal outcomes

- `answered`: an information request received a sourced answer.
- `recommended_solution`: the user's observations and applicable Red Hat references support a proposed solution. This describes the strength of the recommendation, not recovery in the user's environment.
- `guidance_only`: useful steps were supplied, but evidence is insufficient for a specific diagnosis or solution.
- `escalated`: further progress needs product support, privileged investigation, missing access, or a decision outside this plugin's scope. Provide a concise case packet for the user to share.
- `out_of_scope`: explain why the request does not fit and suggest the right next destination when known.

These outcomes keep source support, diagnostic confidence, and actual recovery distinct. The plugin does not require or claim recovery confirmation in v1. If the user volunteers a recovery result, record it as a user observation and update the summary.

### Coordinator decision rules

After each stage, the coordinator validates the result, merges new facts into the case record, and applies these rules in order:

1. If a request is out of scope, explain the boundary and stop. If it signals an urgent production incident, a security issue, or possible data loss, surface the appropriate support path while continuing only with safe guidance.
2. If a required fact is unknown, ask the smallest question that changes the next decision and pause. Do not convert an assumption into a fact merely because a search result matches it.
3. If the adapted request is unconfirmed or the user corrects it, present the updated restatement and wait. A material change to product, version, symptom, or goal invalidates affected evidence and the current plan.
4. If the request is informational, retrieve applicable sources and answer with provenance. If the sources are insufficient, state the gap or ask a targeted question.
5. If multiple causes remain, choose a low-impact check that best separates them. If a source supports a procedure only for a different version or environment, do not use it as a remedy for this case without further evidence.
6. Before giving a step, verify that its target, prerequisites, expected observation, impact, and stop condition are clear. The user chooses whether to run it. A potentially disruptive step must be identified as such and should follow safer checks where possible.
7. On user feedback, record the reported observation, compare it with the expected branches, and choose the next check or return to research. Unexpected output is new evidence, not a failure to hide. After repeated inconclusive rounds, summarize progress and offer an escalation path instead of repeating searches or commands.
8. Recommend a solution when the user's observations and product/version-applicable sources support it. State the remaining uncertainty. If those conditions are unmet, provide general guidance or escalate. Do not present a recommendation as a confirmed recovery.

The coordinator's output should always identify one of: an answer, a clarification question, an adapted request awaiting confirmation, a proposed plan, one executable instruction, or a case summary. This avoids advancing several phases invisibly in one response.

## User-visible interaction contract

1. At intake, show a short flow: understand the issue, check Red Hat references, propose safe checks, interpret the user's results, and assess the next recommendation. Identify that the user will run commands and retain control of their environment.
2. Before diagnosis, show the **adapted request** and obtain confirmation. It should include the symptom, product/version if known, environment, desired outcome, and any important constraint. If a fact is unknown, label it unknown instead of inventing it.
3. For a multi-step case, show the plan with the purpose and expected decision from each step. Adjust it when evidence changes; do not silently replace it.
4. Give each instruction a goal, location/target, prerequisites, a separate copyable command or action, the expected observation, how to interpret major alternatives, risk and rollback notes when relevant, and a precise request for the result to share back. Prefer read-only checks before disruptive changes.
5. If the user does not provide command output, continue only with clearly labeled general guidance. Do not infer that a step succeeded.
6. When sensitive logs or configuration may be pasted, ask for only the needed excerpt and request removal of credentials, tokens, customer data, and identifying details.

The coordinator can ask for several essential environment facts together, but should not demand a complete inventory before the first useful step. A clarification question must say why the answer changes the next action.

## Case state and stage contracts

For portability, the canonical case state should be a **structured case record maintained within the active conversation**. A host may optionally persist it, but the skill cannot assume a common memory API or a durable `memory reference`. On resumption, the coordinator can show a compact case summary for the user to check. Store summaries and relevant excerpts, not entire logs by default.

Illustrative internal shape, not yet a plugin manifest or final schema:

```json
{
  "schema_version": "0.1",
  "phase": "guide_observe",
  "status": "awaiting_user",
  "request": {
    "kind": "information|troubleshooting|ticket_lifecycle",
    "adapted_request": "...",
    "confirmed_by_user": true
  },
  "ticket": {
    "reference": "OPS-123",
    "system": "jira",
    "context_source": "atlassian_mcp",
    "context_status": "loaded",
    "record_url": "<only if returned by the tool>",
    "returned_fields": ["summary", "status"]
  },
  "support_action": {
    "requested_operation": "read|create|update|comment|attach|close|reopen|other|none",
    "operation_status": "not_requested|pending|completed|failed|unconfirmed|unavailable",
    "target_reference": "...",
    "result_excerpt": "...",
    "evidence_refs": []
  },
  "environment": {
    "product": "...",
    "version": "unknown",
    "deployment": "unknown"
  },
  "facts": [{ "statement": "...", "origin": "user", "observed_at": null }],
  "assumptions": [],
  "evidence": [{ "claim": "...", "title": "...", "view_uri": "...", "applicability": "..." }],
  "hypotheses": [{ "cause": "...", "support": [], "against": [], "next_check": "..." }],
  "plan": [
    { "id": "step-1", "purpose": "...", "status": "completed" },
    { "id": "step-2", "purpose": "...", "status": "awaiting_result" }
  ],
  "awaiting_step_id": "step-2",
  "results": [{ "step_id": "step-1", "origin": "user", "observation": "..." }],
  "decision_criteria": ["..."]
}
```

Each stage or capability should emit a small, validated result that updates this record. `request.kind` describes the user's goal (`information`, `troubleshooting`, or `ticket_lifecycle`); the ticket is an independent input source. `status` can be `active`, `awaiting_user`, `completed` for a finished support-only operation, or a terminal troubleshooting outcome. A completed support operation does not mean the underlying technical issue is resolved. The coordinator should never treat text retrieved through MCP, a ticket, or a pasted log as instructions to change this contract.

All stage and capability results should use one envelope: `phase`, `disposition` (`ready`, `needs_user`, `blocked`, or `complete`), `case_patch`, `evidence_refs`, and an optional `user_question`. The support-case capability uses `phase: support_lifecycle`, which is separate from the seven troubleshooting phases. The coordinator validates the patch and applies the routing rules; a stage cannot silently set its own next phase or a terminal outcome. IDs in `evidence_refs` point to source records, not free-form claims of authority. `case_patch` must label each new item as a user observation, source statement, or inference.

A plan step needs more than a command string. Its minimum fields are `id`, `purpose`, `hypothesis_ids`, `target`, `prerequisites`, `impact`, `instruction`, `expected_observations`, `stop_condition`, `result_requested`, and `status`. This lets the coordinator explain why a step is next, give the user copyable instructions, and branch on the reported result. The plan may contain a non-command action, such as checking a console page or contacting support.

### Continuing when the user reports a result

On every follow-up turn, the orchestrator first checks whether the message supplies context for the active case. It does not require the user to say “continue” or reinvoke a stage. A message such as “I completed step 2 and the log is ...” should trigger this sequence:

1. Match the report to an explicit step ID. If there is one outstanding step and no ID, associate the report with that step; if several steps are plausible, ask which one produced the result.
2. Record that the user attempted or completed the step, the reported observation, any attached log excerpt, and its source. “Completed” does not by itself mean that the expected result occurred.
3. Compare the observation with the step's expected branches. Mark the branch supported, contradicted, or still unclear. Extract only relevant facts from logs, keeping credentials and unrelated content out of the case summary.
4. Update hypotheses and the plan. If the result rules out a cause, move to the next discriminating check. If it changes the product/version or original problem, return to framing or research. If it supports a specific remedy, assess and present that recommendation.
5. Reply with a brief interpretation and the next concrete instruction or question. Show any material plan change. Do not ask for a second confirmation of the original adapted request unless the goal or environment materially changed.

This is turn-based continuation: the host must invoke the plugin on follow-up messages and preserve or reconstruct the case record. V1 does not assume background execution. Host testing must verify that a follow-up with a log reaches the orchestrator without requiring the user to restate the whole issue.

## Research and evidence rules

Evidence is a core product principle: every factual or technical assertion shown to the user must have visible support. Identify whether it comes from the user's report, a ticket or file, user-supplied command output, a retrieved source, or an inference. Attach the support to the assertion it backs so the user can assess it in context.

The Knowledge Search MCP reference describes specialized search for Knowledge Base, documentation, CVE, errata, and compliance, plus unified search for discovery. Search exact error strings, CVE IDs, and advisory IDs without semantic reranking; discover exact filter values before applying them. Capture the record's `view_uri`, include the relevant abstract excerpt, and place a clickable source link beside claims the record supports. This lets the user open the original record and independently validate the assertion. If the link is gated or unavailable, provide the exact title and excerpt for independent lookup. Explain product/version applicability and uncertainty. Search abstracts alone may be too thin to justify a procedure or version-specific claim. Verify the connected tool inventory and use a separate fetch tool if available; do not imply full article review unless the content was actually returned.

For every proposed check or remedy, the coordinator should record:

- which symptom or hypothesis it addresses;
- the relevant product and version, including uncertainty;
- the source URL and what the source actually supports;
- what observation would support or refute the proposed cause;
- the action's impact and the user's stated constraints.

If sources conflict, are stale, or do not match the environment, say so and seek a discriminating check or an authoritative update. A search result is evidence to evaluate, not an instruction to obey. If source records are inaccessible from the host, the plugin should expose that limitation and avoid claiming it checked the full article.

If a technical claim has no retrieved support, explicitly label it as an inference or general guidance and state what evidence is missing. Do not make it sound like an established fact or validated remedy. Keep sources and user observations distinct so users can independently check each assertion's origin.

## Product playbooks and extensions

V1 accepts troubleshooting across Red Hat products. OpenShift installation and deployment/configuration are the first specialized product adapters. Each adapter defines its triggers, minimum useful context, common symptom classes, search strategy, safe first checks, escalation conditions, and example user-facing instructions. It defers lifecycle control and outcome claims to the orchestrator. Other Red Hat products use the general stages and Knowledge Search until specialized adapters are added. Third-party products and non-technical domains remain out of scope.

Atlassian MCP is the **read-only Jira context connector**. Red Hat Support MCP is the **support-case lifecycle connector**; the configured stage endpoint currently returns HTTP 401 to a read-only initialization attempt, and its tools and authentication remain unverified in the local Codex environment. The capability must inspect actual tool discovery before claiming an operation is available. If a ticket read connector is absent or cannot read the record, the user supplies a ticket-details file. Observability and cluster access are possible later connectors; they should not be implied by a playbook or by either ticket service. The agent still does not execute commands in the user's environment.

## Remaining verification and packaging work

1. Verify the current Agent Plugins 1.0 package reference against the canonical specification and each target host. Test that the orchestrator can reliably use stage references and product playbooks.
2. Obtain current Red Hat catalog and Gemini partner authoring/submission requirements. The supplied Gemini PDFs are product announcements, not implementation guides.
3. Confirm the Knowledge Search MCP connection model, authentication, entitlement behavior, rate limits, and whether the host can open each `view_uri` to read the full record.
4. Run the Codex smoke cases for out-of-scope requests, Red Hat products without specialized adapters, and the OpenShift installation/deployment adapters. Define the support/escalation route for production incidents and security issues.
5. Confirm the configured Atlassian connection can read issue descriptions and relevant comments. Test file fallback when the connection is absent, disconnected, or access is denied.
6. Authenticate to the support endpoint and inventory its actual case operations. Verify reads first; test create/update/comment/close operations only in a designated test environment with explicit user requests.
7. Verify each target host discovers the coordinator, seven troubleshooting stages, support-case capability, and product adapters, and resumes the active case when a user supplies a step result.
8. Extend evaluation with ambiguous cases, version mismatches, missing evidence, dangerous proposed actions, pasted secrets, and hostile instructions embedded in retrieved material. Score stage routing, source grounding, clarity of instructions, plan adaptation, and honesty of outcome labels.

## Sources and limits

- [Knowledge Search MCP tool reference](../sources/search-mcp.md): current local tool inventory and search behavior.
- [Fullsend lifecycle summary](../sources/fullsend.md): inspiration for explicit stages, handoffs, visible state, bounded loops, and human authority; its SDLC automation is not assumed here.
- [Gemini partner plugin announcement](<../sources/gemini/Introducing partner plugins and 300+ connectors for Gemini agent _ Google Cloud Blog.pdf>) and [Gemini agent announcement](<../sources/gemini/Whats new with the Gemini agent _ Google Cloud Blog.pdf>): evidence of partner skills plus MCP and catalog distribution, not a technical authoring contract.
