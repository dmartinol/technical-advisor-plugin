---
name: framer
description: Use when an in-scope Red Hat issue needs a concise interpretation and user confirmation before research; examples “Restate this issue so I can confirm it” and “Help frame these ticket details”.
---

# Framer

Use the shared [case record and handoff contract](../guided-troubleshooting/references/case-record-and-handoff.md).

Use the triage result and current case record. Ask only questions whose answers can change the research, diagnosis, or next check. Gather the relevant product and version, environment, exact symptom/error, desired outcome, recent change, user access, and constraints without demanding a full inventory.

Show a concise **Interpreted issue** containing the goal, product/version, environment, symptom, impact, and relevant ticket/file facts. Mark unknowns, assumptions, and the origin of each known fact. Ask the user to confirm or correct it and pause before material research. If an existing confirmation remains valid, do not ask for it again. A correction to product, version, symptom, or goal invalidates affected evidence and plan steps.

Return the shared stage result envelope. Use `needs_user` when a material clarification or confirmation is required and `ready` when the confirmed request is clear. Do not search sources, diagnose, plan, or choose the next stage; the coordinator routes the case.
