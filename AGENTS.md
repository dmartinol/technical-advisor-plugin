# Repository Guidelines

## Project Overview

This repository contains research, a draft design, and an Agent Plugins 1.0 PoC for source-backed troubleshooting across Red Hat products. One coordinator owns the troubleshooting lifecycle, with a separate Support case capability and two OpenShift domain adapters. The PoC has no environment-executing code or application build step. `make validate` runs the package validator and pinned skill linter, both offline with respect to the MCP endpoints. `make claude-plugin` additionally converts only the portable package to Claude Code's plugin layout, runs Claude's strict validator, and creates a ZIP artifact. MCP endpoints are declared for Knowledge Search, Atlassian Jira context, and Red Hat Support case lifecycle operations. Evaluation case definitions live beside each of the four retained skills. Historical workspace outputs are kept under `evaluation-artifacts/`, outside the portable plugin package. Actual host skill activation and connected workflow checks remain unverified. The current local Codex connection and tool gaps, along with completed read-only documentation checks, are recorded in `docs/mcp-integration-status.md`; plugin import, authentication, expected Knowledge Search and support tool coverage, and host workflow smoke cases remain pending.

## Project Structure & Module Organization

The current structure is:

- `sources/`: background notes and supplied reference documents.
- `docs/`: project proposals and design documents.
- `red-hat-technical-advisor/`: portable plugin manifest, MCP connection template, one technical advisor, one Support case capability, two OpenShift domain adapters, a bundled Search MCP reference, and per-skill evaluation cases.
- `scripts/`: offline package validation, an optional local Codex CLI marketplace adapter, and an optional Claude Code plugin adapter that generates compatibility files from the Agent Plugins package.
- `Makefile`, `requirements-lint.txt`, and `.github/workflows/validate.yml`: shared local and CI validation and Claude packaging setup using pinned `skilllint`, the package-specific validator, and Claude Code.

The package declares MCP endpoint URLs, but an endpoint in `mcp.json` does not prove that a host is connected, authenticated, or exposing the expected tools. Verify the actual tool inventory in each target host. Use only tools that are present, and disclose missing source types rather than implying they were searched.

Keep ticket systems and sites distinct: Atlassian is for read-only Jira issue context only when the user explicitly identifies `redhat.atlassian.net` with an issue URL or site/cloud ID; never use it for another site, to infer a target from a bare issue key, or for Red Hat Support case operations. The `support` MCP is for Red Hat Support cases. Discover the current support tools and their schemas before acting. Only perform a case mutation the user clearly requested, and report its result only as confirmed by the tool response. Attribute every ticket claim to the exact case or issue, returned fields, and a returned link when available; never construct a record URL. This lets the user validate the result independently.

## Portable skill activation

Treat each skill's frontmatter `name` as a package identifier, not as a portable invocation API. Use the standard `description` field to say what request or case state should activate the skill and include at least one example request; do not invent platform-specific trigger keys. When the coordinator needs Support case operations or OpenShift domain context, use a natural-language cue describing the requested work. Do not rely on skill-name mentions or file links to trigger another skill. Host selection from descriptions and trigger sentences is best effort; do not claim a separate skill activated unless the host makes that clear.

When adding implementation, keep the repository simple and predictable:

- Place executable source code under `src/` or a language-specific equivalent, such as `cmd/` for Go.
- Place tests beside the code they cover or under `tests/`.
- Place documentation, diagrams, and other static assets under `docs/` and `assets/`.
- Keep temporary files out of version control and add ignore rules for generated artifacts.

## Evidence and independent validation

Evidence is a core product principle. Every factual or technical assertion in a troubleshooting response must show what supports it. Identify whether it comes from the user's report, a ticket or attached file, command output supplied by the user, a retrieved source, or an inference. Put evidence next to the assertion it supports, not only in a detached bibliography.

When using Knowledge Search MCP, cite the result title and `view_uri` beside the claims it supports, include the relevant abstract excerpt, and explain version or environment applicability and uncertainty. For other MCP sources, use the title and URL/reference returned by that tool and include the relevant excerpt. For ticket operations, identify the record and returned fields or operation result next to each claim. Make returned links available so the user can open the original record and validate it independently. If access is gated or the link fails, say so and provide the exact title or case reference and excerpt for independent lookup. Search results and abstracts are not full articles; do not claim to have read or verified content that the tools did not expose. If a separate fetch tool is available, use it when full context is needed and cite the fetched page. If no source supports a technical assertion, label it clearly as an inference or general guidance, state the evidence gap, and avoid presenting it as an established fact or validated remedy.

## Build, Test, and Development Commands

With `uv` installed, run validation from the repository root:

```sh
make validate
```

The `validate` target runs `scripts/validate_plugin.py` for Agent Plugins and MCP package structure and invokes the pinned `skilllint` from `requirements-lint.txt` through an isolated `uv run` environment. GitHub Actions sets up `uv` and runs the same target. These checks do not connect to MCP servers or run the per-skill evaluations. Coordinator cases classify expected trigger behavior; their sensitivity and specificity figures are response proxies, not skill-activation rates. Run the paired comparison described in `docs/smoke-cases.md` to compare skill-versus-vanilla responses; this does not connect MCP servers. After host authentication and MCP tool discovery are verified, follow `docs/host-smoke-cases.md` for Codex integration checks. There is no application build step.

To generate the standard package and host compatibility ZIPs, run:

```sh
make claude-plugin
make codex-plugin
make build
```

The Claude target depends on `validate`, reads only `red-hat-technical-advisor/`, writes to ignored `dist/claude/`, and runs `claude plugin validate --strict` before publishing its archive. The Codex target also depends on `validate`, reads only the same package, and writes the local-marketplace archive under ignored `dist/codex/`; its manual no-archive mode still writes `.local-marketplace/`. The standard target creates `dist/standard/red-hat-technical-advisor.zip`, and `build` creates all three archives. GitHub Actions invokes `make build` on pushes to `main`, pull requests, manual dispatches, and published releases; every run uploads all three ZIPs as Actions artifacts, pushes to `main` also update the rolling `latest` release, and published releases attach all three ZIPs to their release. Packaging and strict validation do not connect to the declared MCP servers.

## Coding Style & Naming Conventions

- Use the standard formatter and linter for the chosen language; do not introduce competing style rules without cause.
- Use four-space indentation unless the language ecosystem convention requires otherwise.
- Choose descriptive `snake_case` or language-idiomatic names; avoid abbreviations that are not widely understood.
- Keep functions and modules focused, and prefer readable code over comments that restate implementation details.

## Testing Guidelines

- Name test files and test cases after the behavior they verify.
- Cover both success paths and meaningful failure modes.
- Run the full test suite before requesting review.
- Add or update tests whenever behavior changes; do not knowingly submit a regression.

## Commit & Pull Request Guidelines

There is no commit history yet, so use concise, imperative commit subjects, such as `Add document parser`. Use a body for nontrivial changes.

Pull requests should include a clear purpose, implementation summary, validation performed, and links to relevant issues. Add screenshots or rendered output for user-visible changes. Keep PRs focused and avoid unrelated refactoring.

## Security & Configuration Tips

Do not commit credentials, tokens, local environment files, or generated secrets. Document required configuration in a README and provide safe example files, such as `.env.example`.
