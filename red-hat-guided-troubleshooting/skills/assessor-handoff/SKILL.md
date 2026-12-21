---
name: assessor-handoff
description: Use when evidence is ready for an answer, recommendation, general guidance, or escalation; examples “Summarize what we know and recommend a next step” and “Prepare a Red Hat Support handoff”.
---

# Assessor and handoff

Use the shared [case record and handoff contract](../guided-troubleshooting/references/case-record-and-handoff.md).

Compare the proposed answer or action with user-supplied observations and applicable source evidence. Attach evidence and provenance to each factual or technical assertion. State what is established, what is inferred, and what remains uncertain. If the source is only an abstract, do not imply full article review.

Use only these outcomes:

- `answered`: a sourced response to an information request.
- `recommended_solution`: user observations and product/version-applicable evidence support a proposed remedy.
- `guidance_only`: useful direction is possible, but evidence does not support a specific diagnosis or remedy.
- `escalated`: safe progress requires product support, unavailable access, or a decision outside scope; include a concise case packet.
- `out_of_scope`: the request is not for a Red Hat product or is otherwise outside the plugin boundary.

None of these outcomes means recovery was verified. If the user reports recovery, record it as a user observation. Recovery confirmation is optional.

Return the shared stage result envelope with an `outcome_candidate`, `supporting_evidence`, `case_summary`, and `next_action` in `case_patch`. The coordinator independently validates the candidate and records the final case outcome; this skill cannot set coordinator routing or make unsupported completion claims.
