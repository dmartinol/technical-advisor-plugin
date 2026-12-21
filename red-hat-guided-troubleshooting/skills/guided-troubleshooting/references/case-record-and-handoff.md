# Case record and stage handoff

The coordinator maintains the case record in the active conversation. Do not assume a host memory API, durable storage, background work, or a separate agent session. If the record is missing on resumption, reconstruct only from visible conversation or ask for the last case snapshot.

## Case record

Keep these fields compact and update them only from validated stage results:

```json
{
  "phase": "triage",
  "status": "active",
  "request": {"kind": "information|troubleshooting|ticket_lifecycle", "adapted_request": "...", "confirmed_by_user": false},
  "ticket": {"reference": "...", "system": "jira|red_hat_support|unknown", "context_source": "atlassian_mcp|support_mcp|user_file|none", "context_status": "loaded|unavailable|denied|not_needed", "record_url": "...", "returned_fields": []},
  "support_action": {"requested_operation": "read|create|update|comment|attach|close|reopen|other|none", "operation_status": "not_requested|pending|completed|failed|unconfirmed|unavailable", "target_reference": "...", "result_excerpt": "...", "evidence_refs": []},
  "product": {"name": "...", "version": "unknown", "environment": "..."},
  "facts": [{"statement": "...", "origin": "user|ticket|user_output|source|inference"}],
  "assumptions": [],
  "evidence": [{"id": "source-1", "claim": "...", "title": "...", "abstract_excerpt": "...", "view_uri": "...", "applicability": "..."}],
  "hypotheses": [],
  "plan": [{"id": "step-1", "purpose": "...", "status": "not_started|awaiting_result|completed|superseded"}],
  "awaiting_step_id": null,
  "results": [],
  "decision_criteria": []
}
```

Facts retain their origin. A source claim or inference never becomes an observed fact merely because it appears in the case record. Store only relevant, redacted log excerpts.

For a support-only request, set `request.kind` to `ticket_lifecycle`. `support_action.operation_status: completed` means the requested case operation completed according to the tool response; it does not mean the underlying technical issue is resolved.

## Stage result envelope

Each stage returns one concise handoff with these fields:

```yaml
phase: triage | framing | research | diagnosis | planning | guide_observe | assessment_handoff | support_lifecycle
disposition: ready | needs_user | blocked | complete
case_patch: <new or corrected case fields, with provenance for each item>
evidence_refs: [<case evidence IDs>]
user_question: <one blocking question, or null>
```

Use `ready` when the stage has produced enough information for the coordinator's next decision. Use `needs_user` when the user must answer before safe progress. Use `blocked` when an input or capability is unavailable and the coordinator must choose a fallback or escalation. Use `complete` only to signal that the stage's own work is done; it does not set a terminal case outcome.

`phase` uses the stable lifecycle values above, not a skill package name. `support_lifecycle` is a ticket capability handoff alongside (not an eighth stage in) the seven-stage troubleshooting lifecycle. Package names and their platform-specific conventions are not part of this handoff contract.

`case_patch` may add facts, assumptions, evidence, hypotheses, plan steps, or results. New facts must identify their origin. Evidence references point to records in the case, not free-form claims of authority. A stage may request information or report completion, but it must not set the next phase or unilaterally choose a terminal outcome. The coordinator validates and applies each patch, then routes the case.

For support-case operations, record the ticket system and exact reference, the requested operation, the operation status actually returned by the tool, and only the fields or excerpt needed for the active request. Include a record URL only when the MCP returned one; never construct a case link. Attribute each case-derived assertion to the case ID and returned field, and preserve a relevant excerpt or tool result so the user can validate it independently. An unavailable or unconfirmed operation must not be represented as completed.

## Plan step minimum

Every actionable step contains `id`, `purpose`, `hypothesis_ids`, `target`, `prerequisites`, `impact`, `instruction`, `expected_observations`, `stop_condition`, `result_requested`, and `status`. IDs remain stable when revising a plan; superseded steps are marked rather than renumbering completed work.

## Follow-up result matching

On each turn, check whether the message reports an awaited step result before starting intake. Match an explicit step ID; if exactly one step awaits a result, associate an unnumbered report with it. If more than one step is plausible, ask which one produced it. Record what the user says they did separately from what the supplied output shows. “Completed” does not mean the expected outcome occurred. Compare the report with expected branches, update hypotheses and the plan, and give one next action. Never claim a command succeeded or a service recovered without supporting user evidence.
