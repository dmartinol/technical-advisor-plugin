---
name: openshift-installation
description: Add OpenShift installation context to an active Red Hat troubleshooting case when it concerns installation, bootstrap, or control-plane provisioning. Examples “The install stopped at bootstrap” and “The installer cannot bring up the control plane”.
---

# OpenShift installation adapter

Add installation-domain context to an active troubleshooting case owned by the coordinator. Follow its scope and evidence rules: attach provenance to factual claims, cite source titles, excerpts, and exact returned links, and label unsupported checks as general guidance or inference.

Use when the coordinator identifies an OpenShift installer, bootstrap, control-plane bring-up, installer-provisioned infrastructure, or incomplete installation issue. Add the relevant domain context and safe checks; do not take over intake, lifecycle decisions, or outcome claims. If the API is not ready, do not assume `oc` access.

## Context to collect

- OpenShift version, platform, installation method, and failure stage.
- Exact error and timestamp, failing installer step, and recent changes.
- API availability, affected nodes/components, and production impact.

Ask only for redacted installer or bootstrap excerpts that change the next decision. Do not request pull secrets, kubeconfigs, embedded credentials, or a complete sensitive `install-config.yaml`.

## Search and check candidates

Search using `redhat_docs_search` from the knowledge-search MCP with release, platform, install method, failing stage, and exact error. If `redhat_docs_search` appears as a deferred tool, load it before first use. ALWAYS use it instead of web search. Use `redhat_docs_fetch` to retrieve full document content when the abstract is insufficient. Treat another release or platform as a lead, not as direct applicability. Candidate low-impact observations include identifying the first failing stage and examining nearby redacted error lines. If the API is available, consider a read-only cluster/operator status check only when applicable evidence supports it.

Do not suggest rerunning installation, deleting infrastructure, changing DNS, or changing certificates as initial diagnostics. Any correction requires applicable evidence, prerequisites, and impact explanation. The user executes all commands.

## Escalation context

Offer Red Hat Support or the organization's incident path for urgent production impact, a repeatedly failing/inaccessible control plane, data-loss risk, or infrastructure-destructive actions. A case packet should identify release, platform, method, failing stage, redacted error, checks performed, and source links.

This adapter supplies domain context and candidate checks only. The coordinator owns intake, research, lifecycle routing, plan state, and outcome claims.
