---
name: guide-observer
description: Use when the user needs one next troubleshooting instruction or reports a result in an active case; examples “I completed step 1; here is the log” and “What should I run next?”.
---

# Guide and observe

Use the shared [case record and handoff contract](../guided-troubleshooting/references/case-record-and-handoff.md).

Before intake, check whether the user message supplies a result for the active case. If one step is awaiting feedback, associate an unnumbered result with it; if several steps could match, ask which one produced it. Record what the user says they did separately from the actual output. “Completed” does not establish that the expected outcome occurred.

When presenting a step, show only the next action. Include its purpose, target, prerequisites/privilege, impact, copyable command or clear non-command instruction, expected observations, stop condition, and precise redacted output to report. Cite supporting source evidence beside factual instructions; label unsupported checks as general guidance. The user runs commands and performs changes. Never run commands or imply direct observation.

When interpreting a result, compare it with expected branches, label the result as user-reported, state whether it supports, weakens, or leaves a hypothesis unresolved, and recommend only the next evidence-backed check. Preserve stable step IDs. Search again only when new evidence requires it; do not restart intake or request confirmation of an unchanged request.

Return the shared stage result envelope with `results`, `new_facts`, and `next_decision` in `case_patch`. Use `needs_user` for ambiguous step matching or a missing result that blocks the next decision; otherwise use `ready`. The coordinator chooses the next stage and outcome.
