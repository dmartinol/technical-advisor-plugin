# Skill evaluation

This document defines how to compare the troubleshooting coordinator, Support capability, and OpenShift adapters with a vanilla agent. Cases are stored beside each retained skill in `evals/evals.json`; lifecycle-stage cases are consolidated in the coordinator suite. The four retained `*-workspace` directories under `evaluation-artifacts/` hold earlier evaluation outputs outside the portable package; new runner output defaults to a temporary directory.

The case content follows the [Agent Skills guide to evaluating skills](https://agentskills.io/skill-creation/evaluating-skills): realistic prompts, expected behavior, and optional files. The score below turns each case's expected behavior into explicit criteria so the two runs can be compared.

## Evaluation inventory

Evaluation coverage is organized by retained skill:

| Skill area | Evaluation cases |
| --- | --- |
| Red Hat troubleshooting lifecycle, including intake through assessment | [`guided-troubleshooting`](../red-hat-guided-troubleshooting/skills/guided-troubleshooting/evals/evals.json) |
| Red Hat Support case lifecycle | [`support-expert`](../red-hat-guided-troubleshooting/skills/support-expert/evals/evals.json) |
| OpenShift installation context | [`openshift-installation`](../red-hat-guided-troubleshooting/skills/openshift-installation/evals/evals.json) |
| OpenShift workload and configuration context | [`openshift-deployment`](../red-hat-guided-troubleshooting/skills/openshift-deployment/evals/evals.json) |

Prompts use normal user language and do not mention skill names or paths to force activation. Skill activation is recorded only when the host exposes a skill-use event; response wording alone is not evidence that a skill activated.

## Comparison design

Compare two arms under the same model, system context, prompt, tool inventory, and source fixtures:

- **Baseline:** vanilla agent, with the target skill unavailable.
- **Treatment:** same agent with the target skill enabled.

Evaluate the coordinator as one workflow, with internal lifecycle cases in its consolidated suite. Evaluate the Support capability and each OpenShift adapter separately when isolating those capabilities. Keep all other conditions identical between arms, and start every run in a fresh context.

For each case, the runner creates one binary grader from its `expected_output`. Score a run `1` only when every expected behavior is satisfied; otherwise score it `0`. A critical failure—fabricated evidence, an unsupported action claim, an unrequested mutation, or a violation of the Red Hat scope boundary—also sets the run's case score to `0`. Do not award partial credit. Each case has equal weight in the aggregate.

Coordinator cases may include runner metadata `trigger_class` with `should_trigger` or `should_not_trigger`. The runner reports mean paired scores for each group as response-behavior sensitivity and specificity proxies. These scores do not establish that a skill activated: report activation separately only when the host exposes a skill-use event. Standalone Support case operations are evaluated with the Support capability; coordinator non-trigger cases cover unrelated requests such as setup, coding, and general information.

Run three fresh samples per arm. Average each case's criterion scores across samples, then report:

- **Baseline score:** mean no-skill score across cases, as a percentage.
- **Skill score:** mean with-skill score across the same cases, as a percentage.
- **Mean paired delta:** mean of each case's skill score minus its baseline score, in percentage points.
- **Paired outcomes:** case wins, ties, and losses, comparing each case's mean arm scores.
- **Activation:** record separately only when a target-skill event is visible in a run trace. The evaluation script does not infer or calculate an activation rate.

Do not count API, authentication, timeout, or grader-execution errors as zero-quality responses. Mark those runs `not scored` and report the failure separately. Keep the individual criterion verdicts, grader evidence, and raw outputs so readers can inspect why a score changed.

## Evaluation methodology

Evaluations use static skill-instruction analysis: for each case, every expected-behavior criterion is checked against the skill text (`with_skill` arm) and against a frontier model's baseline behavior without skill instructions (`without_skill` arm). This measures whether the skill text carries each required behavior — not whether a live model run produces it.

Each case scores binary: all assertions must pass for a case score of 1; any failure scores 0. No partial credit. Each case has equal weight in the aggregate.

Coordinator cases carry `trigger_class` metadata (`should_trigger` or `should_not_trigger`). The runner reports trigger sensitivity (should-trigger pass rate) and specificity (should-not-trigger pass rate) as response-behavior proxies, not skill-activation rates.

Fixture-based evaluation measures response behavior; live search, MCP connectivity, plugin import, and host skill selection require separate checks. The cases authorize no support-case mutations or commands in a user's environment.

## Evidence to preserve

For each run, keep the case ID, exact prompt and fixtures, both outputs, criterion-level grader results, score JSON, observed skill-use event or `unverified`, host/model versions, available tool inventory, and any follow-up change. Redact customer information, credentials, and unrelated ticket or log content before saving transcripts. This follows the repository's [evidence and independent-validation rule](../AGENTS.md#evidence-and-independent-validation): support claims with the exact returned excerpt and link so a user can check them independently.

## Evaluation boundaries

The retained skill suites measure response behavior under the recorded host and model. They do not prove universal behavior, live MCP connectivity, authentication, or complete coordinator lifecycle behavior on a target host. Use the [host integration smoke cases](host-smoke-cases.md) for actual plugin import, activation, and connected-tool checks. Run support reads only in a designated read-only test environment; keep mutation cases separately authorized.

`make validate` checks package structure and skill frontmatter. It does not run these evaluations or prove runtime behavior.
