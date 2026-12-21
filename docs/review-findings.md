# Review findings and change backlog

Two review passes are captured here:

1. **Pre-consolidation review** (commit `e009393`) — the original 11-skill package. All findings applied; led to the consolidation into four skills.
2. **Post-consolidation review** (commit `606a8f5`) — the current four-skill package after consolidation. New findings and an updated design assessment.

---

## Pre-consolidation review (commit `e009393`)

Scope reviewed: `AGENTS.md`, `plugin.json`, `mcp.json`, all 11 `SKILL.md` files, `references/case-record-and-handoff.md`, `scripts/validate_plugin.py`, `scripts/prepare_codex_marketplace.py`, `Makefile`, `.github/workflows/validate.yml`, `requirements-lint.txt`, `README.md`, `.gitignore`, and all `docs/` and `sources/` files. No commands were run; no MCP endpoint was contacted.

Overall: no critical or high-severity defects. The governance properties (Jira vs. Red Hat Support kept distinct, dynamic support-tool discovery, mutations gated on explicit user request, evidence provenance) hold up. The findings below are low severity or design-level.

### Part 1 — Code / documentation review findings

### Finding 1 — README describes the `make validate` order backwards (low; misleading docs)

- **File:** `README.md:23`
- **Problem:** README says `make validate` runs `skilllint` first, then the project validator. `Makefile:7` is `validate: validate-plugin validate-skills`, so serial make runs the **project validator (`validate_plugin.py`) first, then `skilllint`** — the reverse. `AGENTS.md` already states the correct order, so the README is the outlier.
- **Impact:** A reader is misled about which check gates them (make stops at the first failing prerequisite).
- **Fix:** Reword `README.md:23` so the validator-then-skilllint order matches the Makefile and AGENTS.md.
- **Confidence:** High (assumes non-parallel make, which is the case here).
- [x] Applied — README now matches Make's project-validator-then-skilllint order.

### Finding 2 — Researcher/coordinator omit the CVE, errata, and compliance search tools (low; evidence-coverage gap + design-doc contradiction)

- **Files:** `red-hat-guided-troubleshooting/skills/researcher/SKILL.md:10`, `red-hat-guided-troubleshooting/skills/guided-troubleshooting/SKILL.md:49`
- **Problem:** Both skills enumerate only `search_docs`, `search_kbase`, `search_unified` (plus the `redhat_docs_*` fallback). The supplied reference `sources/search-mcp.md:13-18` documents `search_cve`, `search_errata`, `search_compliance`, and the `get_cve_filters`/`get_errata_filters` discovery tools as part of the same inventory, and `docs/troubleshooting-plugin-proposal.md:176` explicitly lists CVE/errata/compliance. An agent following the skills literally would fall back to `search_unified` (or miss the content) for CVE/advisory/compliance questions instead of using the precise specialized tool.
- **Impact:** Weaker source grounding for a common class of Red Hat troubleshooting (security advisories), and implementation diverges from the design doc and supplied reference.
- **Fix:** Add guidance to use `search_cve`/`search_errata`/`search_compliance` (with their filter-discovery tools) when exposed and relevant, consistent with the "verify actual inventory, don't guess filter values" rule.
- **Confidence:** Medium. Partly a deliberate scoping choice — the skills do say to verify the live inventory and disclose gaps — but the enumeration contradicts the design doc.
- [x] Applied — the specialized search reference and guidance are retained in the coordinator.

### Finding 3 — Validator checks relative links only inside `SKILL.md`, not inside reference docs (low; latent validator scope gap, not currently triggered)

- **File:** `scripts/validate_plugin.py:169-174`
- **Problem:** The link-resolution loop runs only over the `EXPECTED_SKILLS` `SKILL.md` files. Reference files under `references/` are confirmed to *exist* (via `is_file()` when a SKILL.md links to them) but their own contents are never scanned, so a broken relative link *inside* a reference doc would pass `make validate` silently.
- **Impact:** Latent — `case-record-and-handoff.md` currently has no relative links, so nothing is broken today. Matches the "silently skipping important files" concern.
- **Fix (optional):** Extend the link scan to referenced markdown files, or document the scope limitation. Verify first whether `skilllint --filter-type skills` already scans `references/` links (could not be confirmed offline).
- **Confidence:** High that the scope gap exists; not currently triggered.
- [x] Applied — the project validator now checks local links in all Markdown files under retained skill packages.

### Review limitations (Part 1)

- `make validate`, `skilllint`, and the Python scripts were **not executed**; no MCP endpoint was contacted. Reasoning is from source only.
- External version pins not verified: `astral-sh/setup-uv@v10.4.2`, `uv 0.10.10`, `skilllint==1.27.1`.
- Codex's path-resolution semantics for the generated `.codex-plugin/plugin.json` (`./skills/`, `./.mcp.json` in `scripts/prepare_codex_marketplace.py:46,61`) could not be confirmed; the paths are internally consistent with a plugin-root-relative convention, so not filed as a defect.
- The `knowledge-search` server in `mcp.json` points at the Red Hat docs endpoint, which `docs/mcp-integration-status.md:16` documents as exposing only `redhat_docs_*`. This is a **disclosed** gap handled correctly by the skills, so not filed as a bug.

---

### Part 2 — SKILL.md design assessment (pre-consolidation)

### 2a. Activation / triggering clarity

- **Coordinator vs. triager compete for the same moment.** `guided-troubleshooting/SKILL.md:3` and `triager/SKILL.md:3` both match a fresh "my Red Hat thing is broken" message (so does `openshift-deployment:3` for "Deployment has zero ready replicas"). Nothing in the descriptions signals the coordinator is the entry point, so a best-effort host could surface a stage directly and **bypass the coordinator's confirmation/routing gates**. Structural risk, not a wording tweak.
  - **Fix:** Make the coordinator description assert primacy ("entry point for all Red Hat troubleshooting"); make stage descriptions state they are invoked mid-case by the coordinator, not from a cold user message.
  - [x] Applied — troubleshooting stages are now internal coordinator responsibilities; adapters are scoped to active cases.

- **Stage descriptions are aimed at the wrong matcher.** They read as user-facing triggers ("Use when … examples '…'"), but in the intended flow the thing that must match them is the coordinator's imperative *trigger sentence* (e.g. `guided-troubleshooting:20`). Matching an imperative command to a "use when X needs Y" description is the fuzzy step the design concedes is unreliable.
  - **Fix:** Align the phrasing registers, or (see Part 2b) remove the stages as separate activatable units.
  - [x] Applied — stage descriptions and packages were removed; only the coordinator, Support capability, and two OpenShift adapters remain.

- **Coordinator examples are OpenShift/support-skewed.** Scope claims "any Red Hat product family" but all triggering examples are OpenShift + support-case; no RHEL/Ansible/Satellite example. Biases host matching toward OpenShift and undersells the general-lifecycle path that smoke-case #2 tests.
  - **Fix:** Broaden coordinator `description` and `plugin.json` `defaultPrompt` examples across product families.
  - [x] Applied — coordinator and plugin examples cover Red Hat product families.

- Example **count** is fine (meets AGENTS.md "at least one"); the issue is coverage and register, not quantity. Do not just add more stage examples.

### 2b. Does the opinionated workflow add value, or over-specify for frontier models?

Split verdict: **constraints and domain knowledge are high-value; the seven-stage choreography is the weakest part.**

Keep (genuine value a frontier model lacks):

- **Anti-fabrication rules** — "never construct a case link," "don't claim a full article was read unless fetched," origin tagging. Targets failure modes models still exhibit. This is the core product principle.
- **Dynamic tool discovery / "don't infer capability from the server name"** (`researcher:10`, `support-expert:11-14`). The `knowledge-search` server literally doesn't expose the assumed tools — this guardrail does real work.
- **Red Hat MCP tool vocabulary and usage rules** — `search_docs`/`view_uri`/`allTitle`, `semantic_rerank=false` for literal IDs, discover filter values before filtering. Niche API knowledge **not in model weights** — the strongest reason to ship a skill at all.
- **Mutation safety + Jira-vs-Support split** — explicit-request-only mutations, show-exact-text-before-submit, never treat Atlassian as Red Hat Support.

Trim (over-specified for a capable model):

- **Seven separately packaged stage skills.** The triage→frame→research→diagnose→plan→guide→assess ordering is the implicit plan a strong model already follows. The files are 14–17 lines, mostly boilerplate restating the coordinator. They can't enforce ordering (coordinator decides) and may not even be reached (best-effort routing) — documentation of intent dressed up as active control.
- **Strict case-record JSON + stage envelope** (`references/case-record-and-handoff.md`). Reads like an inter-agent protocol, but stages aren't separate agents — it's the one agent passing a formal envelope to itself. The valuable kernel is "keep user-observed / source-claimed / inferred distinct, with provenance"; the field-by-field schema is ceremony.
- **Redundancy.** The evidence rule is restated in the coordinator, both OpenShift adapters, the researcher, the handoff reference, and AGENTS.md. Say it once, well.
- Note: the "progressive disclosure / context economy" argument for splitting doesn't pay off — the files are too thin for meaningful savings and the coordinator loads anyway.

### Proposed target shape

- **`guided-troubleshooting`** — one coordinator skill carrying the routing outline *and* the evidence/discovery/safety rules inline.
- **`support-expert`** — keep as a distinct capability (mutation-safety surface justifies it).
- **`openshift-installation` / `openshift-deployment`** — keep (real domain search recipes and safe-check lists).
- **Reference doc** for the case-record shape and MCP tool schemas (what `sources/search-mcp.md` already is) — pulled in when needed, not packaged as seven activatable units.

Do **not** trim, in the name of trusting the model: the anti-fabrication and tool-discovery language.

### Validation plan for the design change

The seven-skill-split question is ultimately empirical. Before/after collapsing the stages, run `docs/smoke-cases.md` cases 1–7 against the target Codex host and compare routing reliability — specifically: does it hit the coordinator first, and does it skip the interpretation-confirmation gate? That difference settles it better than static review.

- [x] Decision: collapse seven lifecycle responsibilities into the coordinator; retain Support and OpenShift capabilities.
- [x] Migrated distinct stage behavior and eval cases, removed the formal stage envelope, and updated the validator and documentation inventory.
- [x] Offline validation completed: `make validate` passed.
- [x] Paired model evaluations completed (iteration 2, 2026-12-21): 35 cases across 4 skills, binary delta +74.3pp. See `docs/skill-evaluation-report.md`.
- [ ] Host activation smoke cases; connected MCP checks remain pending.

---

## Post-consolidation review (commit `606a8f5`)

Scope reviewed: `AGENTS.md`, `plugin.json`, `mcp.json`, all 4 `SKILL.md` files, `references/case-state-and-evidence.md`, `references/search-mcp-tools.md`, `scripts/validate_plugin.py`, `scripts/prepare_codex_marketplace.py`, `Makefile`, `.github/workflows/validate.yml`, `requirements-lint.txt`, `README.md`, `.gitignore`, all `docs/` files, and all `evals/evals.json` files. No commands were run; no MCP endpoint was contacted.

Overall: no critical or high-severity defects. The consolidation resolved the structural issues from the pre-consolidation review. Governance properties continue to hold: Jira and Red Hat Support are kept distinct, support-tool discovery is dynamic, mutations are gated on explicit user request, and evidence provenance rules are consistent across skills. No credentials in committed files; the validator checks for credential headers in `mcp.json`. The validator-then-skilllint order is consistent across AGENTS.md, Makefile, and README. No broken internal links and no semantic contradictions between SKILL.md files and the design doc.

### Part 3 — Code / documentation findings (post-consolidation)

#### Finding 4 — Stale workspace directories ship inside the portable package (low; package hygiene)

- **Files:** `red-hat-guided-troubleshooting/skills/guided-troubleshooting-workspace/`, `support-expert-workspace/`, `openshift-installation-workspace/`, `openshift-deployment-workspace/` (52 files total)
- **Problem:** The four retained `*-workspace` directories contain historical pre-consolidation grading and timing JSON from iteration-1 runs. They are inside the package tree, so a consumer that imports the `red-hat-guided-troubleshooting/` directory receives stale evaluation artifacts that describe a skill shape (seven stages) that no longer exists. The validator does not flag them because it only checks directories with `SKILL.md` files.
- **Impact:** Package inflation and potential reviewer confusion. Not a functional defect.
- **Fix:** Move workspaces out of the package directory (e.g., to a sibling `evaluation-artifacts/` at repo root), or add `*-workspace/` to a packaging exclusion list.
- **Confidence:** High.
- [x] Applied — moved the four historical workspace directories to repository-root `evaluation-artifacts/` and added a validator check against workspaces reappearing in the package.

#### Finding 5 — Coordinator description examples underrepresent product scope (low; activation gap)

- **File:** `red-hat-guided-troubleshooting/skills/guided-troubleshooting/SKILL.md:3`
- **Problem:** The coordinator's description claims scope across Red Hat product families, but both trigger examples are infrastructure failures (RHEL boot and OpenShift bootstrap). The `plugin.json` `defaultPrompt` includes an Ansible example, and eval case 6 tests Ansible Automation Platform, but the skill-level description — what the host matcher uses for skill selection within the plugin — omits non-OpenShift/RHEL products. The earlier review noted this as applied (Finding 2a.3), but the skill description still carries only two examples: `"My RHEL 9 server will not boot"` and `"An OpenShift installation stopped during bootstrap"`.
- **Impact:** A user asking about Ansible, Satellite, or middleware hits the right description text ("across product families") but does not match either example. Host matchers that weight examples over prose may underrank the coordinator for those requests.
- **Fix:** Add a third example covering a non-OpenShift, non-RHEL product, e.g. `"An Ansible Automation Platform job fails after a migration"`.
- **Confidence:** Medium. Host matching is best-effort; the coordinator body text says "any Red Hat product family," but examples are what matchers weight most.
- [x] Applied — added an Ansible Automation Platform example to the coordinator description.

#### Finding 6 — `prepare_codex_marketplace.py` downgrades transport type silently (low; future risk)

- **File:** `scripts/prepare_codex_marketplace.py:56`
- **Problem:** The marketplace adapter maps `"streamable-http"` from `mcp.json` to `"http"` for Codex CLI compatibility, with no inline comment explaining the adaptation.
- **Impact:** Currently correct — Codex CLI's local marketplace uses `"http"`. If Codex CLI later adds native `streamable-http` support, the downgrade becomes a silent regression that a future maintainer would not know to revisit.
- **Fix:** Add a comment at line 56 explaining why the transport type is mapped to `"http"` and when to revisit.
- **Confidence:** High that the gap exists; impact is future-only.
- [x] Applied — documented the Codex CLI compatibility mapping and when to revisit it.

#### Review limitations (Part 3)

- `make validate`, `skilllint`, and the Python scripts were **not executed**; no MCP endpoint was contacted. Reasoning is from source only.
- External version pins not verified: `astral-sh/setup-uv@v10.4.2`, `uv 0.10.10`, `skilllint==1.27.1`.
- The `knowledge-search` server in `mcp.json` points at the Red Hat docs endpoint, which `docs/mcp-integration-status.md:16` documents as exposing only `redhat_docs_*`. This is a disclosed gap handled correctly by the skills, so not filed as a bug.
- `mcp.json` endpoints point at staging environments (`.stage.api.redhat.com` and `stage.apps.ext-waf.spoke.preprod`). This is appropriate for a PoC but would need to change before catalog submission. Not filed as a defect because the PoC boundary is documented.

### Part 4 — SKILL.md design assessment (post-consolidation)

#### 4a. Activation / triggering clarity

The consolidation resolved the structural activation problems from the pre-consolidation review. The four retained skills have a clean activation hierarchy:

| Skill | Description signals activation to… | Mis-trigger risk |
| --- | --- | --- |
| `guided-troubleshooting` | "entry point when a user asks for technical troubleshooting of Red Hat products" | Low — clear primacy assertion |
| `support-expert` | "standalone requests to read or manage a Red Hat Support case" + negative: "Do not use for Jira or as owner of technical diagnosis" | Low — explicit scope boundary |
| `openshift-deployment` | "when the troubleshooting coordinator needs context" | Low for cold start; qualifier scopes it to in-flight coordinator work |
| `openshift-installation` | "Add … context to an active Red Hat troubleshooting case" | Low for cold start; same qualifier |

What works:

- The coordinator asserts primacy ("entry point") and the adapters self-scope to active cases. A host matcher will not confuse them on a cold "my server is broken" message.
- The support-expert includes a negative scope boundary, reducing false routing.
- Each skill has exactly two examples — enough for matching without overloading the description field.

Residual risks:

- **Coordinator example diversity.** Both examples are RHEL + OpenShift. See Finding 5.
- **Adapter cold-start bypass.** A user saying exactly "The Deployment has zero ready replicas" matches the `openshift-deployment` description example verbatim. The qualifier "when the troubleshooting coordinator needs context" is a soft signal, not a hard gate. A host doing pure example-similarity matching could activate the adapter directly, bypassing the coordinator's confirmation step. This is the inherent limitation of best-effort description matching and cannot be fully solved in the description field. The adapter body handles it gracefully ("The coordinator retains ownership"), so the worst case is a less structured first response, not a safety failure.

#### 4b. Do the skills add value over a frontier model's native capabilities?

Split verdict: **the skills earn their place. The highest-value content targets specific failure modes that frontier models still exhibit; the lifecycle structure is the thinnest layer and does not over-constrain.**

**High value (keep as-is):**

- **Anti-fabrication guardrails** — "Do not imply that a search, check, command, or change occurred unless the available tool or user-provided output confirms it." Targets a failure mode that frontier models still exhibit. Short, concrete, and testable. Eval cases 20, 21, and 29 explicitly test it.
- **MCP tool vocabulary and selection rules** — The coordinator's "Research and evidence" section and `search-mcp-tools.md` carry specific API knowledge not in model weights: `view_uri` vs `url`, `semantic_rerank=false` for literal CVE IDs, filter discovery before filtering, and the distinction between `search_docs`, `search_kbase`, `search_cve`, `search_errata`, `search_compliance`, and `search_unified`. Without this, a model would guess tool names or use `search_docs` for everything.
- **Jira-vs-Support routing** — The explicit "Atlassian is for read-only Jira context; the support MCP is for Red Hat Support cases" rule does real work. Models conflate systems with similar-looking case IDs. The support-expert's "Do not use for Jira" negative boundary reinforces this.
- **Mutation safety** — The two-layer gate (explicit user request + show exact text before submit) in the support-expert is a genuinely load-bearing guardrail. Without it, a model told to "help with this case" could interpret that as permission to update it.
- **Evidence provenance discipline** — Requiring each assertion to show its origin (user report, ticket field, source excerpt, inference) is systematic rigor that a model will not maintain consistently across a multi-turn troubleshooting conversation without instruction.

**Moderate value (useful, partly handled by a frontier model):**

- **Five outcome types** (`answered`, `recommended_solution`, `guidance_only`, `escalated`, `out_of_scope`) — add precision to assessment. A model would reach similar conclusions but with vaguer language. The vocabulary is concise enough to keep.
- **Case snapshot structure** (`case-state-and-evidence.md`) — at 18 lines, a lean reminder to maintain coherent state across turns. The explicit list of what to preserve (facts with origins, hypothesis support/contradiction, step statuses) catches edge cases the model would occasionally drop.
- **OpenShift adapters** — search recipes and safe-check guidance add domain-specific guardrails. The installation adapter's "do not suggest rerunning installation or deleting infrastructure as initial diagnostics" is a particularly useful constraint — models are prone to suggesting destructive recovery steps.

**Lower value (a frontier model does this naturally, but not harmful to keep):**

- **Lifecycle ordering** — intake → interpret → research → diagnose → plan → guide → assess is the implicit plan a strong model already follows. The skill mostly restates what the model would do. However, the text is concise (each section is 5–8 lines) and carries the domain-specific guardrails inline, so removing the structure to save a few lines would also remove the guardrail anchoring.
- **Detailed instruction formatting** ("Include its target, prerequisites or privilege, impact, instruction, expected observations, stop condition, and the exact redacted result to report") — a completeness checklist. A frontier model produces good troubleshooting instructions most of the time, but occasionally omits stop conditions or rollback notes. The checklist is cheap insurance.

**Potential trim:**

- The coordinator's "Research and evidence" section (lines 24–30) overlaps with `search-mcp-tools.md`. The coordinator could reference the reference doc and keep only the evidence-provenance rules inline, saving ~6 lines of tool-selection guidance. This is a marginal optimization, not a defect.

#### Post-consolidation summary

The four-skill architecture is sound. Each skill justifies its existence: the coordinator carries real guardrails and domain knowledge; the support-expert has genuine mutation-safety surface area; the two OpenShift adapters carry domain-specific search recipes and safe-check lists. At 54 lines for the coordinator, 36 for the support-expert, and 30 each for the adapters, the skills are lean. The lifecycle structure is the thinnest layer and does not over-constrain; the high-value content is the anti-fabrication, MCP vocabulary, routing safety, and evidence provenance rules, which target failure modes that frontier models still exhibit.
