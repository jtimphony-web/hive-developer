# Bounded research usefulness and API reference measurements

Measured 2026-12-03 UTC using actual HIVE sandbox requests and the official public Crossref API. These are internal qualification observations, not customers, paid transactions, browser-AI benchmarks or a statistical performance study. [Machine-readable evidence](../evidence/benchmark.json).

| Measurement | Actual result | Practical limit |
| --- | --- | --- |
| HIVE academic quote → execute → status | 1,980.68 ms, seven HTTP calls, one workflow | Includes explicit scope/catalog/status safety checks; excludes human approval time |
| HIVE research execution HTTP call within that workflow | 407.52 ms | One request, not complete client workflow latency |
| Direct Crossref three-record lookup | 740.15 / 915.76 / 945.57 ms | Three public API calls; different provider/cache ranking may return different papers |
| HIVE idempotent replay through the client | 488.52 / 497.23 / 548.10 ms | Stored execution, not fresh research; each replay also checks scope |
| Additional units for those three replays | 0 | Same original quote and idempotency payload; new quotes still authorize new charges |
| Research engine/database observation | 1,353 D1 rows read, 0 research rows written, 29 ms engine wall time | Accounting separately read 88/wrote 22 rows; wall time is not platform CPU |
| Actual direct-source DOI completeness | 3/3 in each of the three calls | Does not verify paper correctness or link availability |
| Actual HIVE citation completeness | 3/3 in the academic task | Source-linked metadata, not independent fact verification |
| Paid source/model calls per HIVE execution | 0 / 0 | Hosting, complete CPU costs and operating profit remain unknown |

The full HIVE workflow was slower than the direct single-source API lookup in this small comparison. The execution call alone is not a fair substitute for the full workflow. No general faster/cheaper claim, customer saving, throughput advantage or profitability result follows from these observations.

## Relevance, coverage and recurring usefulness

Eight manually specified offline task queries over 812 real normalized source records returned 23 results with exact requested title-term coverage and correct source/country/indicator/form filters. All 812 normalized identifiers/URLs/observation fields and fingerprints were internally consistent; duplicate UIDs zero. This is a narrow lexical/provenance benchmark, not human usefulness scoring, scientific quality review or a guarantee for all cached records.

Actual API qualification exercised scientific bibliography, GDP, corporate filings, research funding, regulatory notices and scientific change detection with explicit sandbox ceilings. The initial singular `grant` regulatory query returned zero; a subsequent `notice` query returned three records. This illustrates a material boundary: upstream full-content query matches can be absent from the smaller metadata fields HIVE indexes. Empty results must be reported honestly.

The actual Watch demonstration established a three-record baseline and then correctly identified three unchanged records. A subsequent free catalog check returned `should_quote: false` for the unchanged source observation. Synthetic tests cover changed/new/missing events; the actual demonstration does not invent them. Five local snapshots of five results are a convenience, not a complete source history.

The current catalog reported 1,088 cached records across five sources after the guarded expansion, with source-specific observation timestamps and freshness limits. That is inventory, not 1,088 independently verified findings or proof of customer usefulness. Earlier retained samples can predate the new collection window. Crossref title/DOI metadata does not establish peer review, paper quality or retraction status. Read original works before relying on findings.

A separate per-record freshness audit found **960 fresh metadata candidates** within that inventory: Crossref536, SEC292, WDI20, Grants75 and Federal Register37. Candidates still require source-identifier/URL validation and query matching; the forty-candidate retrieval bound remains. The strict target of1,000 fresh, useful records is not asserted as complete. Three baseline DOI resolver HEAD checks returned302redirects to publisher hosts; publisher contents, access and fact truth were not reviewed. [Resolver evidence](../evidence/citation-resolution.json).

## Where the observed design is useful

- One client and result/provenance contract works across five bounded source families; an integrator can reuse quote, authorization, status and Watch handling instead of separately designing these controls for each source.
- Exact prices, scoped credentials and stable replay authorization provide a controllable transaction boundary for an external agent.
- The local Watch representation preserves citations and distinguishes retrieval, publication and change timestamps while avoiding a new paid monitoring service.
- A public freshness check can avoid an unnecessary paid evaluation when the relevant source observation did not advance.

These are demonstrated interface/control properties. Whether they outperform an existing researcher's workflow or justify payment is a customer-validation question. General web research, full literature coverage and unrestricted source search are outside HIVE's current scope. Direct APIs may be simpler and free for a single-provider task.
