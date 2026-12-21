# Case state and evidence

Keep only a compact case snapshot in the active conversation. Do not assume a shared memory API, durable storage, background work, or a separate agent session. On resumption, reconstruct state from visible conversation; if it is insufficient, ask the user for the last snapshot.

The snapshot should preserve the information needed for the next decision:

- Confirmed request, product/version, environment, goal, and active constraints.
- Relevant facts labeled by origin: user report, ticket field, attached file, supplied output, retrieved source, or inference.
- Evidence references with source title, exact excerpt or returned field, returned URL, and applicability.
- Material assumptions and hypotheses, including evidence for and against each.
- Ordered plan steps with stable IDs, purpose, target, prerequisites, impact, expected observations, stop condition, requested result, and status.
- The step awaiting a result, if any, and the user-reported result when received.
- For a ticket, its system, exact reference, returned fields, operation result, and server-returned link when available.

Keep excerpts relevant and redacted. A source claim or inference does not become a user observation because it is summarized in the snapshot. Preserve uncertainty and mark unsupported technical guidance as inference or general guidance. Never construct a ticket or source URL.

For support-only work, record the exact requested case operation and only the result confirmed by the tool. Completion of a support case operation does not mean the underlying technical issue is resolved. A recommendation to escalate does not authorize creating or changing a case.
