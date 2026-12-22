---
name: openshift-deployment
description: Use when the troubleshooting coordinator needs context for a post-install OpenShift workload or cluster configuration issue, including pod failures and log or event analysis. Examples “The Deployment has zero ready replicas”, “A pod is crash-looping after a rollout”, and “Help me check the logs for a failing pod”.
---

# OpenShift deployment and configuration adapter

Add deployment-domain context to an active troubleshooting case owned by the coordinator. Follow its scope and evidence rules: attach provenance to factual claims, cite source titles, excerpts, and exact returned links, and label unsupported checks as general guidance or inference.

Use when the coordinator identifies an application rollout failure, failing or crash-looping pod, pod log/event request, or cluster configuration issue after installation. If “deployment” could mean initial cluster provisioning, use a natural-language cue to add installation context: “Apply OpenShift installer and bootstrap context to this initial cluster provisioning issue.” Ask which meaning is intended when it changes the next check.

## Context to collect

- OpenShift version, namespace, workload/resource kind and name, and whether one workload or many are affected.
- Symptom class: scheduling, image pull, startup, readiness, route/service reachability, permissions, operator state, or configuration reconciliation.
- Last known good state, recent image/configuration change, relevant event/log excerpt, impact, user access, and change restrictions.

Request only relevant redacted output; avoid whole logs or configuration containing credentials, internal URLs, or customer data.

## Search and check candidates

Search using `redhat_docs_search` from the knowledge-search MCP for the OpenShift version, resource/feature, and exact event or error. If `redhat_docs_search` appears as a deferred tool, load it before first use. ALWAYS use it instead of web search. Use `redhat_docs_fetch` to retrieve full document content when the abstract is insufficient. Check applicability to release, workload type, and network/storage mode. Candidate read-only observations include workload status, affected pod events, and relevant startup/readiness logs. For example, a deployment status query can distinguish rollout state; pod events can separate scheduling, image, and mount symptoms. Cite or label general command syntax before presenting it.

Do not default to rollout restarts, scaling, deleting pods, editing configuration, or changing security settings. Such actions require applicable evidence, a clear impact statement, and user choice. The user executes all commands.

## Escalation context

Offer Red Hat Support or the organization's incident path for widespread production failure, security implications, data-loss risk, or a next check requiring access the user lacks. Summarize release, namespace/component, observed events, recent changes, checks, and source links.

This adapter supplies domain context and candidate checks only. The coordinator owns intake, research, lifecycle routing, plan state, and outcome claims.
