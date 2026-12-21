---
name: openshift-installation
description: Use alongside troubleshooting when an OpenShift issue concerns installation, bootstrap, or control-plane provisioning; examples “The install stopped at bootstrap” and “The installer cannot bring up the control plane”.
---

# OpenShift installation adapter

Follow the shared evidence and scope rules: proceed only for Red Hat products, attach provenance to factual claims, cite source titles, excerpts, and exact returned links, and label unsupported checks as general guidance or inference.

Use alongside the lifecycle stage selected by the coordinator for OpenShift installer, bootstrap, control-plane bring-up, installer-provisioned infrastructure, or incomplete installation. If the API is not ready, do not assume `oc` access.

## Context to collect

- OpenShift version, platform, installation method, and failure stage.
- Exact error and timestamp, failing installer step, and recent changes.
- API availability, affected nodes/components, and production impact.

Ask only for redacted installer or bootstrap excerpts that change the next decision. Do not request pull secrets, kubeconfigs, embedded credentials, or a complete sensitive `install-config.yaml`.

## Search and check candidates

Search official docs and troubleshooting results with release, platform, install method, failing stage, and exact error. Treat another release or platform as a lead, not as direct applicability. Candidate low-impact observations include identifying the first failing stage and examining nearby redacted error lines. If the API is available, consider a read-only cluster/operator status check only when applicable evidence supports it.

Do not suggest rerunning installation, deleting infrastructure, changing DNS, or changing certificates as initial diagnostics. Any correction requires applicable evidence, prerequisites, and impact explanation. The user executes all commands.

## Escalation context

Offer Red Hat Support or the organization's incident path for urgent production impact, a repeatedly failing/inaccessible control plane, data-loss risk, or infrastructure-destructive actions. A case packet should identify release, platform, method, failing stage, redacted error, checks performed, and source links.

This adapter supplies domain context and candidate checks only. It does not own intake, research contracts, lifecycle routing, plan state, or outcome claims. Every technical assertion shown to the user still follows the shared evidence rule.
