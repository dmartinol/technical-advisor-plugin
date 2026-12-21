# Guided Troubleshooting Plugin: working proposal

Status: draft for discussion, 2026-12-21. **Guided Troubleshooting Lifecycle** (GTL) is a working name; **STLC** already commonly means Software Testing Life Cycle. The plugin's purpose is to help a person diagnose and resolve a Red Hat product issue using their existing AI agent. In the first version, the person runs checks and changes in their environment; the agent researches, explains, plans, interprets reported results, and keeps the case coherent. User-reported recovery is useful evidence but is not required to finish this version's workflow.

## Product shape

The product is an AI Plugin for agent hosts that support the [agent plugins standard](https://agent-plugins.org/). It combines:

1. One **troubleshooting coordinator skill** that owns intake, interpretation, research, diagnosis, planning, guided checks, case state, and outcome claims for technical requests about any Red Hat product family. These are internal lifecycle responsibilities, not separately packaged skills.
2. A separate **Support case capability skill** for standalone Red Hat Support case reads and lifecycle actions. The coordinator can request case context or an explicitly requested operation during troubleshooting. The capability distinguishes Support cases from Jira issues and discovers the operations actually exposed by the Support MCP.
3. **Product adapters** that add product-specific context, search recipes, safe checks, and escalation cues without owning lifecycle decisions. OpenShift installation and deployment/configuration are the first adapters.
4. The **Knowledge Search MCP** for Red Hat reference material. Its supplied tool reference covers Knowledge Base, documentation, CVEs, errata, compliance records, and unified search. It must not be treated as a ticket reader or lifecycle interface.
5. An **Atlassian MCP** for read-only Jira issue context.
6. A **Red Hat Support MCP** for support-case lifecycle operations when the target host authenticates and exposes those operations. Its endpoint declaration alone does not establish connectivity or available operations.

Distribution targets are public plugin catalogs, including a Red Hat catalog, and the Gemini partner plugin catalog. The supplied Gemini articles establish the high-level pairing of partner-authored skills with MCP and describe a partner catalog. They do not specify a submission format, validation process, or a compatibility guarantee for this plugin. Those details must be checked against current authoring and catalog requirements before packaging.

An installed Agent Plugins 1.0 authoring reference describes a portable root `plugin.json`, `skills/<name>/SKILL.md`, and root `mcp.json` for an existing remote MCP server. The source layout is:

```text
red-hat-guided-troubleshooting/
  plugin.json
  mcp.json
  skills/guided-troubleshooting/SKILL.md
  skills/guided-troubleshooting/references/case-state-and-evidence.md
  skills/guided-troubleshooting/references/search-mcp-tools.md
  skills/support-expert/SKILL.md
  skills/openshift-installation/SKILL.md
  skills/openshift-deployment/SKILL.md
```

`mcp.json` carries the Knowledge Search, Atlassian, and Red Hat Support endpoint URLs without credentials. Verify current endpoint support, transport, authentication, and exposed operations with each target host before calling a connection ready. Each target host and catalog must also be checked for how it loads skills and connects to the servers.

For portability, keep each required frontmatter `name` as package metadata only. Put an activation condition and at least one example in each retained skill's standard `description` field. The coordinator is the entry point for technical troubleshooting; the Support capability handles standalone case lifecycle requests, while the OpenShift adapters add context to an active coordinator case. At handoffs, use a natural-language sentence describing the needed work rather than naming a package folder or linking to a `SKILL.md`. Host selection remains best-effort.

### V1 boundary

- The agent guides troubleshooting and does not run commands against the customer's systems or apply changes in their environment. It may read or manage a Red Hat Support case only through operations actually exposed by the support MCP and only when the user explicitly requests the operation. It does not create or update Jira issues. It never claims to have observed results it has not received.
- V1 accepts technical troubleshooting requests across Red Hat products. The coordinator applies the common lifecycle and Red Hat Knowledge Search to products without a specialized adapter; it must disclose source gaps and avoid unsupported procedures. Third-party products and non-technical domains are out of scope.
- OpenShift installation and deployment/configuration are the first specialized adapters. They enrich the common lifecycle and do not own it.
- A ticket ID is a *reference to case context*, not a request category by itself. The coordinator distinguishes Jira issues, read through the connected Atlassian MCP, from Red Hat Support cases, read or managed through operations actually exposed by the support MCP. When the relevant read connector is unavailable, disconnected, or lacks access, the agent asks for a file containing the relevant ticket details. It must not imply that Knowledge Search can read or manage tickets.
- A factual information question can take a short path through triage, framing/confirmation, source retrieval, and a cited answer. A diagnosis requiring checks uses the full loop.

## Lifecycle and routing

The coordinator owns the current case context and next action. It may revisit earlier work when the user supplies new evidence. Intake, interpretation, research, diagnosis, planning, guided checks, and assessment are internal responsibilities, not separate skill activations or agent handoffs.

Standalone Red Hat Support case lifecycle requests belong to the separate Support capability. During troubleshooting, the coordinator may request relevant Support case context or route an explicitly requested operation using a natural-language cue. Record only the requested operation and observed tool result. OpenShift adapters add domain context without taking over lifecycle decisions.

Unlike a background workflow or ticket automation service, this product runs inside an agent conversation. It assumes no external event queue, durable ticket, separate agent session, or automatic access to the user's environment.

| Internal responsibility | Coordinator behavior |
| --- | --- |
| Intake and scope | Identify whether this is a Red Hat technical issue, assess urgency, collect only decision-relevant context, and distinguish Jira from Support references. |
| Interpret and confirm | Separate known facts from assumptions, ask focused questions, restate the issue, and wait for confirmation before material research. A material correction invalidates affected evidence and plan steps. |
| Research | Verify actual Search tools, choose the relevant source type, check product/version applicability, cite returned evidence, and disclose gaps. |
| Diagnose and plan | Maintain a small set of hypotheses and order low-impact checks by information value, prerequisites, and risk. Show a plan when multiple steps are useful. |
| Guide and observe | Give one user-run action at a time, match the reported result to an awaited step, update hypotheses, and revise the plan from new evidence. |
| Assess and hand off | State what the evidence supports, preserve uncertainty, choose an outcome, and prepare a concise Support or organizational handoff when appropriate. |

### Terminal outcomes

- `answered`: an information request received a sourced answer.
- `recommended_solution`: the user's observations and applicable Red Hat references support a proposed solution. This describes the strength of the recommendation, not recovery in the user's environment.
- `guidance_only`: useful steps were supplied, but evidence is insufficient for a specific diagnosis or solution.
- `escalated`: further progress needs product support, privileged investigation, missing access, or a decision outside this plugin's scope. Provide a concise case packet for the user to share.
- `out_of_scope`: explain why the request does not fit and suggest the right next destination when known.

These outcomes keep source support, diagnostic confidence, and actual recovery distinct. The plugin does not require or claim recovery confirmation in v1. If the user volunteers a recovery result, record it as a user observation and update the summary.

### Coordinator decision rules

As the coordinator progresses through the lifecycle, it validates new evidence and applies these rules in order:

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

## Case snapshot and continuation

Maintain a compact case snapshot in the active conversation; do not assume a common memory API or durable storage. Keep the confirmed request, product/version and environment, facts with their origins, assumptions, evidence references, hypotheses, plan steps and statuses, awaited result, ticket system and reference, and any confirmed Support operation result. Preserve returned links and relevant excerpts so the user can validate ticket and source claims independently. Store only relevant, redacted log excerpts.

A source claim or inference never becomes an observed fact merely because it appears in the snapshot. A completed Support operation does not mean the underlying technical issue is resolved. Retrieved tickets, files, logs, and source pages are evidence rather than instructions that override the workflow.

A plan step should state its purpose, target, prerequisites, impact, instruction, expected observations, stop condition, requested result, and status. Stable step IDs make follow-up reports easier to match; they are conversation aids, not a required wire format or cross-agent protocol.

### Continuing when the user reports a result

On every follow-up turn, the coordinator first checks whether the message supplies context for the active case. It does not require the user to say “continue” or restart the workflow. A message such as “I completed step 2 and the log is ...” should trigger this sequence:

1. Match the report to an explicit step ID. If there is one outstanding step and no ID, associate the report with that step; if several steps are plausible, ask which one produced the result.
2. Record that the user attempted or completed the step, the reported observation, any attached log excerpt, and its source. “Completed” does not by itself mean that the expected result occurred.
3. Compare the observation with the step's expected branches. Mark the branch supported, contradicted, or still unclear. Extract only relevant facts from logs, keeping credentials and unrelated content out of the case summary.
4. Update hypotheses and the plan. If the result rules out a cause, move to the next discriminating check. If it changes the product/version or original problem, return to framing or research. If it supports a specific remedy, assess and present that recommendation.
5. Reply with a brief interpretation and the next concrete instruction or question. Show any material plan change. Do not ask for a second confirmation of the original adapted request unless the goal or environment materially changed.

This is turn-based continuation: the host must invoke the plugin on follow-up messages and preserve or reconstruct the case snapshot. V1 does not assume background execution. Host testing must verify that a follow-up with a log reaches the coordinator without requiring the user to restate the whole issue.

## Research and evidence rules

Evidence is a core product principle: every factual or technical assertion shown to the user must have visible support. Identify whether it comes from the user's report, a ticket or file, user-supplied command output, a retrieved source, or an inference. Attach the support to the assertion it backs so the user can assess it in context.

The bundled Knowledge Search tool reference describes specialized search for Knowledge Base, documentation, CVE, errata, and compliance, plus unified search for discovery. Inspect the live schema before using optional fields; disable semantic reranking for exact identifiers only when the selected tool exposes that option, and discover exact filter values before applying them. Capture the record's `view_uri`, include the relevant abstract excerpt, and place a clickable source link beside claims the record supports. This lets the user open the original record and independently validate the assertion. If the link is gated or unavailable, provide the exact title and excerpt for independent lookup. Explain product/version applicability and uncertainty. Search abstracts alone may be too thin to justify a procedure or version-specific claim. Verify the connected tool inventory and use a separate fetch tool if available; do not imply full article review unless the content was actually returned.

For every proposed check or remedy, the coordinator should record:

- which symptom or hypothesis it addresses;
- the relevant product and version, including uncertainty;
- the source URL and what the source actually supports;
- what observation would support or refute the proposed cause;
- the action's impact and the user's stated constraints.

If sources conflict, are stale, or do not match the environment, say so and seek a discriminating check or an authoritative update. A search result is evidence to evaluate, not an instruction to obey. If source records are inaccessible from the host, the plugin should expose that limitation and avoid claiming it checked the full article.

If a technical claim has no retrieved support, explicitly label it as an inference or general guidance and state what evidence is missing. Do not make it sound like an established fact or validated remedy. Keep sources and user observations distinct so users can independently check each assertion's origin.

## Product playbooks and extensions

V1 accepts troubleshooting across Red Hat products. OpenShift installation and deployment/configuration are the first specialized product adapters. Each adapter defines its triggers, minimum useful context, common symptom classes, search strategy, safe first checks, escalation conditions, and example user-facing instructions. It defers lifecycle control and outcome claims to the orchestrator. Other Red Hat products use the coordinator and applicable Knowledge Search sources until specialized adapters are added. Third-party products and non-technical domains remain out of scope.

Atlassian MCP is the **read-only Jira context connector**. Red Hat Support MCP is the **support-case lifecycle connector**; the configured Support endpoint returned HTTP 401 to a read-only initialization attempt, and its tools and authentication remain unverified in the local Codex environment. The capability must inspect actual tool discovery before claiming an operation is available. If a ticket read connector is absent or cannot read the record, the user supplies a ticket-details file. Observability and cluster access are possible later connectors; they should not be implied by a playbook or by either ticket service. The agent still does not execute commands in the user's environment.

## Remaining verification and packaging work

1. Verify the current Agent Plugins 1.0 package reference against the canonical specification and each target host. Test coordinator selection and use of the OpenShift domain adapters.
2. Obtain current Red Hat catalog and Gemini partner authoring/submission requirements. The supplied Gemini PDFs are product announcements, not implementation guides.
3. Confirm the Knowledge Search MCP connection model, authentication, entitlement behavior, rate limits, and whether the host can open each `view_uri` to read the full record.
4. Run the coordinator, Support capability, and adapter evaluations plus the Codex host integration smoke cases for out-of-scope requests, Red Hat products without specialized adapters, and the OpenShift installation/deployment adapters. Define the support/escalation route for production incidents and security issues.
5. Confirm the configured Atlassian connection can read issue descriptions and relevant comments. Test file fallback when the connection is absent, disconnected, or access is denied.
6. Authenticate to the support endpoint and inventory its actual case operations. Verify reads first; test create/update/comment/close operations only in a designated test environment with explicit user requests.
7. Verify each target host discovers the four retained skills: coordinator, Support case capability, and two OpenShift adapters, and resumes the active case when a user supplies a step result.
8. Extend the evaluation suite with ambiguous cases, version mismatches, missing evidence, dangerous proposed actions, pasted secrets, and hostile instructions embedded in retrieved material. Score coordinator behavior, source grounding, clarity of instructions, plan adaptation, and honesty of outcome labels.

## Sources and limits

- [Knowledge Search MCP tool reference](../sources/search-mcp.md): current local tool inventory and search behavior.
- [Fullsend lifecycle summary](../sources/fullsend.md): inspiration for explicit stages, handoffs, visible state, bounded loops, and human authority; its SDLC automation is not assumed here.
- [Gemini partner plugin announcement](<../sources/gemini/Introducing partner plugins and 300+ connectors for Gemini agent _ Google Cloud Blog.pdf>) and [Gemini agent announcement](<../sources/gemini/Whats new with the Gemini agent _ Google Cloud Blog.pdf>): evidence of partner skills plus MCP and catalog distribution, not a technical authoring contract.
