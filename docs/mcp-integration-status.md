# MCP integration status

Observed on 2026-12-21 while implementing the Codex PoC. These checks describe the active local Codex environment; they do not prove that another host or an imported copy of this plugin has the same connections.

## Configured endpoints and discovered tools

The package [`mcp.json`](../red-hat-guided-troubleshooting/mcp.json) declares Atlassian at `https://mcp.atlassian.com/v2/mcp`, Red Hat documentation at `https://docs-mcp.stage.api.redhat.com/mcp`, and Red Hat Support at `https://sca-001-stage.apps.ext-waf.spoke.preprod.us-west-2.aws.paas.redhat.com/mcp`. The user confirmed the package should use Atlassian V2 and added the support endpoint.

The local `codex mcp list` output showed:

- `atlassian` at `https://mcp.atlassian.com/v1/mcp`, with authentication reported as `Unknown`.
- `rh-docs` at `https://docs-mcp.stage.api.redhat.com/mcp`, with authentication reported as `Unknown`.

The check can be repeated with `codex mcp list`. `codex plugin list` did not show `red-hat-guided-troubleshooting` in the local marketplace inventories, so the package has not yet been installed or discovered by this CLI.

The active tool inventory includes `redhat_docs_search` and `redhat_docs_fetch`. It does not include the expected Knowledge Search tools `search_docs`, `search_kbase`, or `search_unified`. Use the available Red Hat documentation tools for official documentation only; they do not establish Knowledge Base search coverage. Do not say KBase or unified search was performed.

The current local `codex mcp list` and active tool inventory do not show a `support` connection or support-case tools. A read-only initialization attempt against the newly configured support endpoint returned HTTP 401 with an empty response body. Its authentication requirements and available operations are therefore unverified. The plugin instructions must discover the actual support tool inventory at runtime and must not claim a case was read or changed until a tool returns that result.

## Successful read-only documentation check

A read-only search was run for `OpenShift deployment troubleshooting pod FailedMount secret volume`. Search returned **Troubleshooting image-based upgrades with Lifecycle Agent - Red Hat OpenShift Container Platform 4.22**. The search abstract included `Warning FailedMount ... VolumeID is not found`. Fetching the result URL returned metadata `product=openshift_container_platform` and `version=4.22`, plus the article text.

The fetched article says: “You must include `logicalvolumes.topolvm.io` in the application `Backup` CR.” The matching source is [Troubleshooting image-based upgrades with Lifecycle Agent - OpenShift Container Platform 4.22](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/troubleshoot-cnf_image_based_upgrade_troubleshooting_2). The link opens the Red Hat source so the user can verify the excerpt and its version context independently.

This confirms that documentation search and fetch worked in this session. The package now declares Atlassian `/v2/mcp`, but the local Codex CLI still lists `/v1/mcp`. Authentication remains reported as `Unknown`; no issue read was run, so Jira access through the package endpoint is unverified. The local Codex connection must be updated separately. This also does not verify the separate Knowledge Search tools, support-case tools, or plugin import/discovery.

## Remaining checks

1. Update the local Codex Atlassian connection from `/v1/mcp` to the confirmed package endpoint `/v2/mcp`, then verify authentication and Jira issue/comment read access using a harmless read.
2. Confirm whether the intended Search connection is the Red Hat docs server above or a separate Search MCP endpoint. If it is separate, configure its supplied URL; do not guess one.
3. Verify which tools the imported plugin actually exposes. Run the smoke cases only after checking source coverage and Jira read access; report any missing Knowledge Base or unified search capability.
4. Authenticate and discover the support server's case operations. Verify a harmless case read before relying on it; test any mutation only against an explicitly designated test case.
5. Import and test the plugin in the target Codex host. The current filesystem sandbox does not permit changing the user's Codex configuration outside this workspace.
