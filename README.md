# Red Hat technical advisor plugin PoC

[![Validate and build plugin package](https://github.com/dmartinol/troubleshooting-plugin/actions/workflows/validate.yml/badge.svg)](https://github.com/dmartinol/troubleshooting-plugin/actions/workflows/validate.yml)

This repository contains an Agent Plugins 1.0 package for source-backed technical advice across Red Hat products. One advisor owns troubleshooting and technical-concept work; a separate capability handles Red Hat Support case actions, and two OpenShift adapters add installation or deployment context. The plugin supports Red Hat products; non-Red Hat products and non-technical domains are out of scope.

The package's [`mcp.json`](red-hat-technical-advisor/mcp.json) declares the Knowledge Search, Atlassian, and Red Hat Support endpoints without access tokens or passwords. Atlassian is used only for read-only Jira context from `redhat.atlassian.net`; the support server is used for Red Hat Support case lifecycle actions. A declared URL does not prove that a host is connected, authenticated, or exposing the expected tools. Check the target host's actual MCP inventory before relying on a connection.

The portable package follows Agent Plugins 1.0. [`scripts/prepare_codex_plugin.py`](scripts/prepare_codex_plugin.py) is optional and creates a Codex-compatible standalone plugin archive, or an expanded local marketplace when needed for Codex CLI installation. [`scripts/prepare_claude_plugin.py`](scripts/prepare_claude_plugin.py) is optional and adapts the same source package for Claude Code's plugin layout. Neither adapter adds functionality or installs the plugin. Hosts that load the standard package directly do not need these scripts.

## Current Codex integration status

The observed local Codex CLI state and a successful Red Hat documentation search/fetch are recorded in [MCP integration status](docs/mcp-integration-status.md). The package now declares Atlassian at `/v2/mcp`, while the local CLI still lists `/v1/mcp` and reports authentication as `Unknown`. Its visible Red Hat tools are `redhat_docs_search` and `redhat_docs_fetch`, with `search_docs`, `search_kbase`, and `search_unified` absent. The plugin is not yet installed in the local CLI. Update the host connection and verify Atlassian access and Search capabilities before relying on the integration.

## Validate the package

With `uv` installed, run from the repository root:

```sh
make validate
```

`make validate` runs the project-specific validator for `plugin.json`, `mcp.json`, the expected four-skill inventory, and packaged Markdown links, then runs `skilllint` with its Codex adapter in an isolated `uv run` environment. The pinned tool version is in [`requirements-lint.txt`](requirements-lint.txt); `uv` resolves and installs it automatically. Validation does not connect to an MCP server, authenticate, discover tools, or validate against a live copy of the remote JSON Schemas.

## Build plugin packages

With `uv` and Claude Code installed, run from the repository root:

```sh
make claude-plugin
```

The target validates the standard package, converts only `red-hat-technical-advisor/` to Claude Code's `.claude-plugin/plugin.json` and `.mcp.json` layout, copies the skills unchanged, runs `claude plugin validate --strict`, and creates:

- `dist/claude/claude-red-hat-technical-advisor.zip`

To generate the Codex-compatible standalone plugin archive, run:

```sh
make codex-plugin
```

This creates:

- `dist/codex/codex-red-hat-technical-advisor.zip`

The archive contains one plugin directory, the Agent Plugins 1.0 manifests, and Codex compatibility overlays; it intentionally contains no marketplace wrapper. For Codex CLI's expanded local-marketplace flow, run `python3 scripts/prepare_codex_plugin.py --mode marketplace`.

To generate all three archives with one command, run:

```sh
make build
```

This creates:

- `dist/standard/red-hat-technical-advisor.zip`
- `dist/claude/claude-red-hat-technical-advisor.zip`
- `dist/codex/codex-red-hat-technical-advisor.zip`

Load the archive for one Claude Code session with:

```sh
claude --plugin-dir dist/claude/claude-red-hat-technical-advisor.zip
```

Packaging and strict validation do not connect to, authenticate with, or discover tools from the declared MCP servers. GitHub Actions runs `make build` on pushes to `main`, pull requests, manual dispatches, and published releases. Every run uploads all three ZIPs as Actions artifacts. Pushes to `main` also update the rolling `latest` GitHub release, and a published release attaches all three ZIPs to its tag. Actions artifacts use a seven-day retention period, while release assets remain available with the release.

## Connect and test in Codex

Before running the connected workflow:

1. Confirm the configured remote streamable HTTP endpoints are reachable and inspect authentication and entitlement requirements. Configure credentials through Codex's connection or secret handling; do not put credential values in the package.
2. Run `make validate` (requires `uv`; it provisions the pinned linter in an isolated environment).
3. Load the standard Agent Plugins package or `dist/codex/codex-red-hat-technical-advisor.zip` in a compatible Codex host. If using Codex CLI's local marketplace path, run `python3 scripts/prepare_codex_plugin.py --mode marketplace`, then register and install the generated `.local-marketplace` using the commands printed by the script.
4. In Codex, verify discovery of the troubleshooting coordinator, the Support case capability, both OpenShift adapters, and the actual Search, Atlassian, and support tools. The expected Search MCP tools are `search_docs`, `search_kbase`, and `search_unified`; if a tool is absent, record the gap and use only another discovered tool for the source type it actually covers. Verify Jira issue reads can include relevant comments and determine which support-case operations are actually exposed. Confirm authentication with harmless reads before running the host smoke cases; test mutations only with an explicitly designated test case and an explicit user request.
5. Follow the [skill evaluation guide](docs/smoke-cases.md) to compare realistic cases with and without the skills, and record the host, model, MCP inventory, outputs, and evaluator notes. Then run the [host integration smoke cases](docs/host-smoke-cases.md) to check import, routing, and live MCP behavior. The user runs every suggested command; the agent must not execute them. Use an explicitly designated test case and request for any mutation checks.

The current package is not a public catalog submission. Gemini and catalog compatibility, listing assets, and submission requirements follow the Codex PoC. Search results may contain abstracts and `view_uri` links; use a separate fetch tool if one is exposed and full article content is needed.

## Repository layout

- `red-hat-technical-advisor/`: portable plugin package with the advisor, Support case capability, two OpenShift domain adapters, MCP template, and per-skill evaluation cases.
- `scripts/`: offline validator and optional Codex plugin/marketplace and Claude Code plugin adapters.
- `Makefile`, `requirements-lint.txt`, and `.github/workflows/validate.yml`: shared validation, Claude packaging, artifact upload, and release-attachment workflow.
- `docs/`: design, skill evaluation guidance and results, and host integration smoke cases.
- `sources/`: supplied reference material.
