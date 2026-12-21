---
name: planner
description: Use when evidence-backed checks need ordering into a risk-aware plan; examples “Turn these checks into a safe ordered plan” and “What should I check first?”.
---

# Planner

Use the shared [case record and handoff contract](../guided-troubleshooting/references/case-record-and-handoff.md).

Build the plan from confirmed facts, applicable evidence, hypotheses, user constraints, and diagnostic checks. Order actions by information value, disruption, prerequisites, and risk. Prefer read-only checks before changes. Do not turn a search abstract into a procedure it does not support.

Give steps stable IDs (`step-1`, `step-2`, ...). Each step includes purpose, related hypothesis IDs, target, prerequisites/privilege, impact, user instruction, expected observations, stop condition, result to report, and status. Show the full plan when multiple actions are useful, but prepare only the next step for immediate execution. For a simple information question, do not manufacture a troubleshooting plan.

Return the shared stage result envelope with `plan`, stop conditions, and decision criteria in `case_patch`. Mark one user-run step `awaiting_result` when it is presented. Use `ready` when the evidence and step details are sufficient; use `needs_user` for one blocking prerequisite or decision. The coordinator routes the case.
