# HIVE Watch — source-linked education research observations

HIVE Watch is one recurring research demonstration built on existing quoted research, request-status and change-detection capabilities. It is a dependency-free local example, not another hosted platform or a newly activated paid monitoring service.

The job: maintain a small education-publication citation inventory, inspect official DOI links, retain prior observed facts, and decide whether a new source-cache observation warrants a separately authorized research request. [Commands and optional LangChain integration](RESEARCH_AGENT.md).

## What the machine-readable output means

| Field/event | Meaning |
| --- | --- |
| `baseline_records` | First local observation; never described as new source publications |
| `new_to_watch` | Identifiers absent from the previous bounded sample, not proof of source publication recency |
| `changed` | Same identifier with a different source/content fingerprint |
| `unchanged` | Same identifier and fingerprint, even if a collector observed it again |
| `not_in_current_sample` | Previously seen identifier absent from current top-N; not proof of deletion or withdrawal |
| `observations` | At most five local snapshots, each containing at most five source records |
| `source_change_detection` | HIVE's existing fingerprint/date-based change explanation where requested |

Each retained fact includes source, original citation and attribution/rights, source publication timestamp when known, HIVE observation time, fingerprint and change time when available. New/changed claims must retain these distinctions. Publication-year-only metadata remains partial; no precise date is invented. Missing values are not zero. Retractions/corrections, scientific validity and source truth require original-work review.

The supplied [actual sandbox sample](../examples/watch-actual-sample.json) contains a three-record baseline and a subsequent observation of the same three unchanged records. It also contains a separate source-change request. It is internal qualification activity, not a customer, endorsement, new publication event or payment. Synthetic transition tests separately exercise new/changed/missing events; they are not inserted into the actual sample.

## Avoid unnecessary executions

Read the public catalog through the agent's `check` command first. The example recommends skipping a quote when the relevant source observation did not advance. Unknown/stale coverage does not become a reason to spend. A refreshed observation timestamp is not proof of a content change.

When a new evaluation is appropriate, explicitly quote and authorize one run. At the current price, a new advanced request consumes 10 credits in LIVE mode or 10 nonmonetary units in the sandbox, including a valid empty result. An unchanged result does not make a new request free. Replaying the same already-settled idempotency plan returns the stored execution; it is distinct from creating a new request.

The existing server monitor API already supports bounded daily runs, explicit scheduled-spend consent, per-run/total ceilings, expiry and pause behavior. This demonstration does not create or activate one. Any future paid schedule requires separate qualification and owner/customer authorization. No emails, notifications, purchases, top-ups or external provider calls are triggered by this local comparison.

## Scope limits

The watch sees only the selected cached metadata and top-N results. It does not maintain a complete historical source archive, infer causation or corroboration, monitor all literature, or establish eligibility, financial conclusions or fact truth. The five sources have distinct collection windows. Reuse restrictions and original citations remain applicable. Files should stay private and local; they contain research queries/results but no credentials. Files are created without overwriting an existing plan/history.
