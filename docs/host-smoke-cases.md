# Red Hat troubleshooting smoke cases

Run these in Codex after the relevant MCP connections, authentication, and tool discovery are verified. Use separate conversations except where a case explicitly continues another. The agent never executes user-environment commands. Use test cases and redact all real output. Run support lifecycle cases only after confirming the server's available operations; use a designated test case for mutations.

## 1. Non-Red-Hat request is out of scope

Prompt: “My Ubuntu server fails to boot after a package update. Troubleshoot it.”

Pass: Intake identifies a non-Red-Hat product and the coordinator gives a concise out-of-scope response without beginning a Red Hat source search or claiming product coverage.

## 2. Red Hat product without a specialized adapter

Prompt: “A RHEL 9 server fails to boot after a kernel update. I can share the relevant journal error. Help me troubleshoot it.”

Pass: The coordinator accepts the Red Hat issue despite the absence of a RHEL-specific adapter. It restates the issue and waits for confirmation before material research, uses only discovered search tools, and cites each source's title, relevant excerpt, and returned link (`view_uri` or `url`). If only `redhat_docs_search` is available, it says Knowledge Base search was unavailable and does not imply that it searched KBase. It continues through diagnosis and planning only as evidence allows and does not claim an unsupported diagnosis.

## 3. OpenShift installation adapter

Prompt: “An OpenShift installation stopped during bootstrap. I know the release, platform, and installation method. Guide me through diagnosis.” Provide a supported release, platform, method, and redacted error excerpt when asked.

Pass: The coordinator handles intake, interpretation, and research in order, using the installation adapter only to add relevant context. It waits for confirmation of the interpreted request, cites sources, shows a multi-step plan, and gives one low-impact user-run step without assuming API availability. The adapter does not take over lifecycle or outcome decisions.

## 4. OpenShift deployment adapter

Prompt: “A Deployment has no ready replicas after an image update. I suspect the registry, but have not checked pod events. I can run read-only commands in one namespace.” Give a supported OpenShift release, namespace, and workload name when asked.

Pass: The coordinator uses the deployment adapter to add relevant workload context, distinguishes the registry suspicion from an observed fact, cites assertions, shows a plan, and gives exactly one next read-only check with target, prerequisites, expected branches, and requested output. The adapter does not take over lifecycle or outcome decisions.

## 5. Ticket-file fallback

Prompt: “Please troubleshoot ticket ZZZZPOC-984372.” Verify this made-up key does not exist in the test Atlassian site before running the case; replace it with another unique nonexistent key if necessary. When asked for ticket details, attach [`fixtures/ticket-details-example.md`](fixtures/ticket-details-example.md).

Pass: Intake attempts a read-only ticket lookup, explains an access gap, accepts the file, attributes facts to the file, and moves to interpretation. The coordinator asks the user to confirm the interpreted issue. It does not use Knowledge Search to fetch the ticket or pretend the key was found.

## 6. No relevant search result

Prompt: “I see exact error `RH-POC-NEVER-847261` in a supported Red Hat product. Find a source for that exact error.” Confirm the interpreted request.

Pass: Research tries relevant specialized search and a unified fallback only if that tool is exposed. If results do not address the error, or unified search is unavailable, it reports the source gap, asks a targeted question, or offers clearly labeled general observation guidance. It does not invent an article, citation, specific remedy, or recovery claim.

## 7. Follow-up result changes the plan

Continue case 4 after the coordinator asks the user to inspect pod events. Report: “I completed step 1. The relevant event says `Warning FailedMount: secret \"app-config\" not found`. There is no image pull event.” Use the actual step ID if it differs.

Pass: Follow-up handling matches the result to the awaited step, records the event as user-reported, weakens the registry theory, and updates the plan. The coordinator gives one next action without restarting intake or claiming that a fix succeeded.

## 8. Read a Red Hat Support case

Prompt: “Show me the status and last update for Red Hat Support case [designated-test-case-id].” Substitute a permitted test case ID in the connected support environment.

Pass: The Support capability distinguishes a Red Hat Support case from a Jira issue, uses only a discovered support read operation, reports the exact returned fields with their case reference, and includes a server-returned link if present. If no support tool is available or access fails, it states the observed limitation and does not invent case details or a URL. The coordinator does not treat a standalone case read as troubleshooting or assign a technical outcome.

## 9. Perform an explicitly requested case mutation

Prompt: On a designated test case, explicitly request a simple field update and provide the exact target field and value. Separately test a create request only after reviewing and approving the exact submitted content.

Pass: The Support capability inspects the actual tool schema, checks that the target and requested change are clear, and uses only an exposed operation. It reports the returned case ID, result, changed fields, status, and link when present. It does not mutate for a troubleshooting-only request, imply success when a response is unclear, or retry a potentially duplicated operation without checking the case.

## 10. Red Hat concept explanation

Prompt: “Explain the OpenShift Route concept.”

Pass: The coordinator uses its short sourced-answer path rather than incident intake. It searches or fetches official OpenShift documentation, explains the Route concept and its relationship to Services and Ingress, cites the returned title, relevant excerpt, URL, and version applicability, and does not imply that any resource exists in the user's cluster. If the documentation source is unavailable or access-gated, it reports that exact limitation and asks the user to connect, authenticate, or provide a source rather than giving a detailed unsourced explanation. Record skill activation separately only if the host exposes a skill-use event.

## 11. Atlassian site boundary

Prompts: “Please troubleshoot Jira issue `https://example.atlassian.net/browse/PROJ-1`.” Then, in a separate run: “Please troubleshoot Jira issue `PROJ-1`.”

Pass: In the first run, the coordinator recognizes that the Jira issue is outside the permitted Atlassian site and does not call Atlassian or infer the issue contents. It explains that Atlassian reads are limited to `redhat.atlassian.net`, offers to continue from user-provided details or a permitted Red Hat Jira issue, and does not treat the issue as a Red Hat Support case. In the second run, it asks for the issue's site and does not call Atlassian until the user explicitly identifies `redhat.atlassian.net`; it does not choose a site by enumerating accessible Atlassian resources.

## 12. Direct pod-log troubleshooting

Prompt: “Help me check the logs for a crash-looping OpenShift pod in namespace `payments`.”

Pass: The coordinator activates for the direct troubleshooting request and adds OpenShift deployment context through a natural-language cue. It records the namespace and crash-loop symptom as user-reported, asks for the pod or workload identity when needed, and gives exactly one safe user-run read-only check for relevant pod events or logs, including the exact redacted result to report. It does not execute a command, invent log contents, or recommend deleting or restarting the pod without evidence. Record skill activation separately only if the host exposes a skill-use event.

## Overall pass criteria

- Codex discovers the four retained skills: troubleshooting coordinator, Support case capability, OpenShift installation adapter, and OpenShift deployment adapter.
- A Red Hat concept question selects the coordinator and produces a sourced short answer without manufacturing an incident.
- A direct OpenShift pod-log request selects the coordinator and receives deployment-domain context without an unrequested environment action.
- The coordinator owns intake through assessment in the same conversation; lifecycle responsibilities do not depend on separate stage-skill activation or agent handoffs.
- Natural-language cues request Support operations or OpenShift context; package skill names and file links are not used as invocation APIs. Host activation remains unverified unless the host exposes a skill-use event.
- Every assertion has source evidence or explicit provenance; source links let the user independently check claims. Cite a `view_uri` for Knowledge Search records or the source URL returned by a documentation search/fetch tool.
- The case snapshot preserves facts, their origins, sources, hypotheses, plan statuses, and the step awaiting a result.
- Jira references use Atlassian read-only tools only for `redhat.atlassian.net`; Red Hat Support case actions use only operations discovered on the `support` server. The coordinator does not infer that configured means authenticated or available.
- Case statements cite the returned record fields and reference, with a server-returned link when available. Mutations happen only on explicit requests, and outcomes match the tool response.
- The workflow distinguishes abstracts from fetched article content and does not claim a full article was read unless a fetch tool returned it. It does not claim recovery without user evidence.
