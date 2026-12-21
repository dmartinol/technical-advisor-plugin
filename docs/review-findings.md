# Review findings and change backlog

Working notes from a read-only review of commit `e0093938372aecc3635fe4bc645f8736b24a9f82`.
Two assessments are captured here so we can turn them into changes:

1. **Code/documentation review** — actionable defects found across the package, scripts, Makefile, CI, and docs.
2. **SKILL.md design assessment** — activation/triggering clarity and whether the opinionated seven-stage workflow earns its keep.

Scope reviewed: `AGENTS.md`, `plugin.json`, `mcp.json`, all 11 `SKILL.md` files, `references/case-record-and-handoff.md`, `scripts/validate_plugin.py`, `scripts/prepare_codex_marketplace.py`, `Makefile`, `.github/workflows/validate.yml`, `requirements-lint.txt`, `README.md`, `.gitignore`, and all `docs/` and `sources/` files. No commands were run; no MCP endpoint was contacted.

Overall: no critical or high-severity defects. The governance properties (Jira vs. Red Hat Support kept distinct, dynamic support-tool discovery, mutations gated on explicit user request, evidence provenance) hold up. The findings below are low severity or design-level.

---

## Part 1 — Code / documentation review findings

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

## Part 2 — SKILL.md design assessment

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
- [x] Offline validation completed: `make validate` and `scripts/run_claude_evals.py --validate-only` passed.
- [ ] Run paired model evaluations and host activation smoke cases; connected MCP checks remain pending.
