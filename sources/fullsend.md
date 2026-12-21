# Fullsend: SDLC capability summary for another agent

**Purpose.** This is a practical map of Fullsend's software development lifecycle (SDLC) concepts and capabilities, based on the repository documentation in this checkout. It emphasizes what agents do to work items and change proposals. Fullsend's installation, credentials, runners, and cloud infrastructure are deliberately summarized only where they explain an SDLC boundary.

**Status convention.** “Available” means the repository documents a working feature, possibly requiring opt-in or configuration. “Planned” means a design goal, problem exploration, or proposal; do not describe it as shipped. Default agent definitions live in the separate `fullsend-ai/agents` repository and are resolved at runtime, so the documented agent set and exact behavior should be checked against the version actually deployed.

## 1. Mental model

Fullsend is a platform and Go CLI for agent participation in development on Git-hosted repositories, including GitHub, GitLab, and Forgejo. Jira can serve as a pre-alpha issue source for selected stages. Its central idea is an **agentic SDLC**: agents can process work from issue intake through implementation, verification, review, and feedback, while people set strategic direction and retain required approval paths. The system uses familiar records—issues, pull requests or merge requests, comments, labels, checks, and reviews—as the visible coordination surface. A stage finishes by recording an outcome that can trigger the next stage. This is an event-driven workflow, not one long agent conversation.

A **work item** is usually an issue (GitHub, GitLab, or, with the pre-alpha integration, Jira). A **change proposal** is a pull request (PR) or merge request (MR). An **agent** is a named unit assigned one job on one work item. Its spec, called a *harness* in configuration, combines a prompt, skills, trigger, role, output schema, validation, and host-side scripts. The **agent runtime** is the model/tool loop that executes the prompt. A **role** is the identity and authority used for the stage; multiple agents can share one role. These distinctions matter: editing a prompt is different from changing a stage's trigger, authority, or publishing behavior.

Fullsend's vision puts work in a continuous loop:

```text
Discovery → Refinement → Prioritization → Execution → Verification
     ↑                                               ↓
 Feedback ← Monitoring ← Delivery ←───────────────────┘
```

The documented, integrated path is strongest for **bug feedback → triage → code → tests and review → fixes → merge → retrospective**. The other phases have partial or opt-in tools. In particular, running Fullsend does not imply autonomous product discovery, formal feature approval, global backlog management, production monitoring, or universal automatic merging.

## 2. Capability map by SDLC phase

| Phase | What Fullsend can do | Status and boundary |
| --- | --- | --- |
| Feedback and intake | React to new or edited issues; read issue text, comments, attachments, and repository context. An opt-in Scribe agent can turn substantive meeting-note topics into comments on existing issues or proposed new issues. A Retro agent can turn lessons from finished PRs into new improvement issues. | Issue intake and Retro are documented agent behaviors. Scribe is opt-in and needs its own workflow; it is not a general chat or meeting listener. |
| Discovery | Identify duplicates, blockers, missing information, upstream dependencies, and recurring workflow problems. Scribe can surface decisions or action items from its configured note source. | These are targeted discovery mechanisms. Autonomous discovery from production signals and technical debt across the organization is a broader planned phase. |
| Refinement | Triage classifies issues, asks clarifying questions, checks dependencies, may attempt reproduction or produce a failing test, and leaves a structured handoff for coding. | Available as triage. Full strategic feature scoping, decomposition, and authorization are larger unresolved design areas. |
| Prioritization | The Prioritize agent computes a reasoned RICE score (Reach, Impact, Confidence, Effort) and can update a GitHub Projects board. | Available on demand. Scheduled scoring requires a separately created scheduler and board configuration. It is not automatic organization-wide backlog ownership. |
| Execution | The Code agent reads the work item and handoff, edits a branch, runs tests and linters, opens a linked PR/MR, and reacts to required CI failures within a retry limit. | Available. Triage can automatically promote sufficiently specified bugs, documentation work, and performance issues. Features and other work need an explicit handoff or authorization rather than being coded merely because they exist. |
| Verification | Tests, linters, CI checks, protected-path/secret checks, specialized PR review, and a bounded Review→Fix→Review loop provide feedback before merge. | Available, subject to each repository's actual test and CI quality. A passing pipeline is evidence, not proof of correctness or authorized intent. |
| Delivery | The change can merge after forge requirements pass. The Code agent can optionally enable the forge's native auto-merge for its PRs/MRs. CODEOWNERS, branch protection, and required checks still decide whether merge is allowed. | Auto-merge is opt-in and off by default. A broad autonomous delivery policy with demonstrated graduation criteria remains a design and governance concern. |
| Monitoring | Fullsend records agent-run status, metrics, traces, and artifacts for debugging and evaluation. | This is **monitoring the development system**. Continuous monitoring of the product in production and automatically turning product signals into work is a planned phase. |
| Learning and feedback | Retro reconstructs the issue/PR/agent interaction history, identifies wasted cycles or missed context, and files improvement proposals that can flow back through triage. | Available after an authorized PR close/merge or on demand. The quality of the proposals still needs human or later-agent evaluation. |

## 3. The concrete issue-to-merge path

### A. Issue intake and triage

An eligible new or edited issue starts Triage, or an authorized person can request `/fs-triage` on a GitHub/GitLab issue. Triage examines the issue and nearby repository context. Its outcomes are visible as a comment and control labels:

- **Duplicate:** link the canonical issue and close the duplicate.
- **Blocked:** link prerequisite issues or PRs; it may create an upstream tracking issue only within configured target allowlists.
- **Needs information:** ask the reporter for specific missing facts. A later edit or explicit rerun can continue the work.
- **Question/support:** answer or route as a question rather than treating it as an implementation task.
- **Ready:** attach a structured summary and, for eligible lower-risk categories, `fs:code:ready` so Code can start. A fully specified feature normally receives `fs:triage:triaged` and waits for human prioritization or an explicit coding request.

Triage's labels are **workflow state**. Contextual labels such as `area/api` are descriptive and do not by themselves authorize or dispatch a stage. An issue body, label, or claim that something is “approved” should be understood as evidence to inspect, not unquestioned authority.

### B. Optional scoring

`/fs-prioritize` asks the Prioritize agent to score an issue with RICE and post its per-dimension reasoning. A configured project board can receive the score. This helps compare candidate work, but a RICE score does not itself authorize strategic features or start the Code agent. A separate scheduler can periodically find unscored board items; Fullsend does not manage that scheduler for the adopter.

### C. Implementation and CI

`fs:code:ready` or an authorized `/fs-code` starts Code. The stage checks inputs and existing PRs that already close the issue, then the agent reads the issue, triage output, and repository conventions, edits code, and runs local validation. A host-side publish step checks the proposed change and creates a linked PR/MR. Required CI checks run on the published change; the agent can inspect failures, correct them, and push again up to configured limits. The code agent's output is a reviewable change proposal, not an automatic merge decision.

The intent boundary is important: the bugfix path is comparatively easy to authorize because a reproducible defect and linked issue give a clear objective. A new feature, API change, or architectural change may need product and architecture decisions that the current automatic triage-to-code path does not supply.

### D. Independent review

The Review agent evaluates PRs and MRs, whether human- or agent-authored, for correctness, security, intended behavior, conventions, tests, and documentation currency. Its `pr-review` skill uses specialized sub-agents and combines their structured findings. The bugfix guide also describes independent review rounds with a coordinator that consolidates verdicts. Findings can appear in an overall review and, when positionable, inline on the diff. A prior review is available during re-review to check whether earlier findings were addressed.

A review round may:

- **Approve / ready for merge:** apply `fs:review:ready-for-merge` when the review criteria are met. This is tied to the reviewed PR head; a changed diff needs fresh evaluation.
- **Request changes:** give actionable findings to the Fix stage.
- **Need human judgment:** apply `fs:review:manual-review` when findings or reviewer opinions conflict or the decision cannot be made confidently.
- **Reject:** in the documented rejection path, mark the PR rejected and close it.

A code review can be requested with `/fs-review`. On GitHub, normal automatic review excludes draft PRs; authorized explicit requests can still review them. Review runs are skipped for a complete, unchanged effective diff after a verified prior approval; uncertainty causes a full review. GitLab's draft and update behavior differs, so use the platform-specific guide for exact triggers.

### E. Fix loop and human intervention

The Fix agent addresses a changes-requested review on the same PR/MR. For a bot-triggered run, the consolidated review body is primary input. For `/fs-fix [instruction]`, the person's instruction takes precedence. Fix edits the change, tests it, pushes a commit, and explains what it addressed or disagreed with. The new head can start review again. Bot-triggered fixes are automatic for the Code agent's own eligible PRs; human-authored or other bot PRs require an explicit opt-in label or an authorized `/fs-fix` command. `/fs-fix-stop` stops bot-triggered fixes for a PR.

Iteration caps prevent endless review/fix ping-pong. Near or at a cap, the workflow calls for human direction (`fs:fix:needs-human`) rather than silently looping. A person can edit the branch, close the PR, ask for a fresh review, or take over implementation at any point.

### F. Merge and retrospective

Review approval does not override required checks, CODEOWNERS, or branch protection. A person, merge queue, or enabled forge auto-merge performs the final merge under repository policy. On an authorized PR close or merge, Retro can reconstruct the whole chain—triage, coding, review, fixes, and human interventions—and post a summary plus improvement issues. Authorized users can also run `/fs-retro [focus]` on demand. Retro proposals can receive `fs:triage:ready`, which sends them back into the issue pipeline.

## 4. Dispatch, commands, and work-item state

Fullsend maps forge and tracker activity into normalized work-item/event information and evaluates agent triggers. The visible trigger surface is intentionally familiar: issue/PR events, control labels, comments, and slash commands. A custom agent can declare a CEL trigger over normalized entity state and the prompting event. A label is therefore both a human-readable state marker and, for certain labels, an executable handoff.

| Request | Typical surface | Meaning |
| --- | --- | --- |
| `/fs-triage` | Issue comment | Re-evaluate issue readiness and triage outcome. |
| `/fs-prioritize` | Issue comment | Publish RICE reasoning; optionally update a configured project board. |
| `/fs-code` | Issue comment | Request implementation; supports a controlled `--force` path on GitHub/GitLab. |
| `/fs-review` | PR/MR comment | Force a review of the current change. |
| `/fs-fix [instruction]` | PR/MR comment | Make targeted revisions to the current change. |
| `/fs-fix-stop` | PR/MR comment | Stop bot-triggered fix runs for that change. |
| `/fs-retro [focus]` | Issue or PR/MR comment | Analyze the completed or current workflow for improvement opportunities. |

Commands are permission-checked and limited to the entity type they make sense for. On GitHub, triage and review commands accept triage-level access; code, fix, prioritize, and retro need write-level access. GitLab has its own member-role rules. Jira integration is **pre-alpha**: Jira issue openings/edits and specific labels can start the built-in Triage and Code agents, but comments and `/fs-*` text do not dispatch agents there. Jira does not dispatch the built-in Review, Fix, Retro, or Prioritize agents from Jira issues. Check the deployed configuration and current guides before relying on a trigger in a specific installation.

## 5. Evidence, governance, and safety concepts

Fullsend treats **desired behavior**, **correct implementation**, and **permission to ship** as separate questions:

1. **Intent:** Is this actually wanted? A reproducible bug with a linked issue gives a stronger tactical signal than a vague feature request. Strategic or cross-repository changes may require explicit human approval. The intent-representation problem document explores several possible authorization models; those models are design options, not a shipped universal intent ledger.
2. **Verification:** Do tests, lint, CI, review findings, and the PR diff support the change? Review checks for missing tests, weakened tests, security issues, and mismatch with the issue or repository direction. Clear, reliable tests and CI are essential because agents use failures to correct themselves.
3. **Authority:** Who may start the agent, who may publish its result, and who may merge? Stage-specific permissions, protected paths, CODEOWNERS, branch rules, and the forge's merge requirements remain in force. The review agent does not gain code-push or merge authority merely by producing a verdict.

The main security concern is **untrusted external content**: issues, comments, PR descriptions, commit messages, code comments, and linked material can contain instructions aimed at the agent. The repository threat model prioritizes external prompt injection, then insider/credential misuse, drift, and supply-chain threats (and separately discusses resource exhaustion). Fullsend therefore separates model-facing analysis from credentialed publishing: agents produce structured results; validation and host-side scripts apply permitted effects. Agent runs are constrained by role and sandbox policy, and the output must pass its schema. These controls reduce the blast radius but cannot prove that an agent's interpretation is strategically correct.

## 6. Customization and extension that affect the SDLC

- **`AGENTS.md`:** shared project conventions, test commands, architecture rules, and domain context read by agents working in the repository.
- **Skills:** focused instructions or helper material for one kind of task, such as label conventions or customer research. Teams can add skills or override built-in skills through agent configuration.
- **Agent settings and harness composition:** tune a stage's runtime/model, timeouts, validation, triggers, and other behavior. Repository `.fullsend/config.yaml` can register, disable, or override agents. Default definitions can be inherited rather than copied.
- **Custom agents:** `fullsend agent new` can scaffold a named agent with a trigger, prompt, result schema, and publish script. Register it in the repository, then test it locally. This lets an organization add a stage for its own SDLC gap without claiming that the default workflow covers it.
- **Follow-up workflows:** a repository can use validated run artifacts to start its own workflow after an agent completes, for example to retry CI or open a deployment. Such work is configured by the repository and gets its own permissions; it is not an implicit Fullsend agent capability.
- **Useful CLI surfaces for SDLC work:** `fullsend run` executes one agent locally; `fullsend dispatch` evaluates routing; `fullsend lint` checks agent/config definitions; `fullsend agent` manages registrations; `fullsend issues` provides tracker operations such as create, duplicate lookup, labels, fields, moves, and transitions. Use the command reference for exact flags and supported providers.

## 7. Visibility and practical limits

The primary human-readable record is still the work item or PR: comments explain triage, prioritization, review, fixes, and retro findings; labels show routing state. Agent jobs can also publish validated result files, metrics, traces, and logs. Teams can use those for audit, debugging, evaluation, and their own follow-up automation. Repository artifact settings can reduce or omit published content when a run touches private data.

This visibility concerns the **development workflow**. It should not be confused with the planned phase of observing a shipped product in production and feeding incidents, usage, or performance signals into future work.

**Operational reading rule for another agent:** When describing Fullsend, say which stage and forge/tracker you mean, identify the trigger and the visible output, and distinguish an available default behavior from an opt-in integration or design proposal. An `fs:*` label records workflow state; it does not by itself prove product intent, successful tests, or permission to merge.

## Source map

Paths are relative to the Fullsend repository root. These are the most useful starting points for checking this summary against the checkout or a later version:

- `README.md` and `docs/vision.md` — project purpose, full SDLC loop, and current versus planned phases.
- `docs/agents/README.md` plus each `docs/agents/{triage,prioritize,code,review,fix,retro,scribe}.md` — documented agents, triggers, outputs, and limits. Resolve actual default definitions from the deployed `fullsend-ai/agents` version.
- `docs/guides/user/bugfix-workflow.md` — integrated issue-to-merge narrative, labels, commands, review/fix loop, and intervention points.
- `docs/guides/user/adoption.md` — incremental adoption and opt-in auto-merge.
- `docs/guides/user/customizing-overview.md`, `docs/guides/user/bring-your-own-agent.md`, and `docs/guides/user/chaining-follow-up-workflows.md` — extension mechanisms.
- `docs/guides/user/jira-integration.md` — pre-alpha Jira behavior and label-only requests.
- `docs/cli/README.md` — CLI command map.
- `docs/glossary.md` and `docs/architecture.md` — agent, harness, runtime, event routing, and observability vocabulary.
- `docs/problems/intent-representation.md`, `docs/problems/autonomy-spectrum.md`, `docs/problems/repo-readiness.md`, `docs/problems/code-review.md`, and `docs/problems/security-threat-model.md` — SDLC design questions and trade-offs. Treat alternatives in `docs/problems/` as analysis unless a current guide or implementation confirms them.
