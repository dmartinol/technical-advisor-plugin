# MCP integration status

Observed on 2026-12-21 while implementing the Codex PoC. These checks describe the active local Codex environment; they do not prove that another host or an imported copy of this plugin has the same connections.

## Configured endpoints and discovered tools

The package [`mcp.json`](../red-hat-guided-troubleshooting/mcp.json) declares Atlassian at `https://mcp.atlassian.com/v1/mcp` and Red Hat documentation at `https://docs-mcp.stage.api.redhat.com/mcp`.

The local `codex mcp list` output showed:

- `atlassian` at `https://mcp.atlassian.com/v1/mcp`, with authentication reported as `Unknown`.
- `rh-docs` at `https://docs-mcp.stage.api.redhat.com/mcp`, with authentication reported as `Unknown`.

The check can be repeated with `codex mcp list`. `codex plugin list` did not show `red-hat-guided-troubleshooting` in the local marketplace inventories, so the package has not yet been installed or discovered by this CLI.

The active tool inventory includes `redhat_docs_search` and `redhat_docs_fetch`. It does not include the expected Knowledge Search tools `search_docs`, `search_kbase`, or `search_unified`. Use the available Red Hat documentation tools for official documentation only; they do not establish Knowledge Base search coverage. Do not say KBase or unified search was performed.

## Successful read-only documentation check

A read-only search was run for `OpenShift deployment troubleshooting pod FailedMount secret volume`. Search returned **Troubleshooting image-based upgrades with Lifecycle Agent - Red Hat OpenShift Container Platform 4.22**. The search abstract included `Warning FailedMount ... VolumeID is not found`. Fetching the result URL returned metadata `product=openshift_container_platform` and `version=4.22`, plus the article text.

The fetched article says: “You must include `logicalvolumes.topolvm.io` in the application `Backup` CR.” The matching source is [Troubleshooting image-based upgrades with Lifecycle Agent - OpenShift Container Platform 4.22](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/troubleshoot-cnf_image_based_upgrade_troubleshooting_2). The link opens the Red Hat source so the user can verify the excerpt and its version context independently.

This confirms that documentation search and fetch worked in this session. The package and local Codex CLI now list the same Atlassian `/v1/mcp` endpoint. Authentication remains reported as `Unknown`; no issue read was run, so Jira access through this connection is unverified. This also does not verify the separate Knowledge Search tools or plugin import/discovery.

## Remaining checks

1. Verify authentication and Jira issue/comment read access on the package's configured Atlassian `/v1/mcp` endpoint using a harmless read.
2. Confirm whether the intended Search connection is the Red Hat docs server above or a separate Search MCP endpoint. If it is separate, configure its supplied URL; do not guess one.
3. Verify which tools the imported plugin actually exposes. Run the smoke cases only after checking source coverage and Jira read access; report any missing Knowledge Base or unified search capability.
4. Import and test the plugin in the target Codex host. The current filesystem sandbox does not permit changing the user's Codex configuration outside this workspace.
