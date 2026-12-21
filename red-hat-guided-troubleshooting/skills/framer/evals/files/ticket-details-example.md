# Fictional ticket details for fallback smoke test

Ticket: ZZZZPOC-984372 (fictional; no live Jira access expected)

Description: An OpenShift application Deployment in namespace `demo-app` has no ready replicas after an image update. The reporter suspects a registry outage. The pod events have not yet been checked. The OpenShift release, image reference, and exact pod state are unknown.

Relevant comment: The previous image worked yesterday. No other namespaces are known to be affected. The reporter can run read-only `oc` commands in `demo-app` and will redact output before sharing it.
