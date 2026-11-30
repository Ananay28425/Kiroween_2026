# Revenant — Software Requirements Specification

**Version 0.2 · 25 November 2026 · Reviewed for implementation. Product acceptance pending.**

**Release decision.** A backend engineer has a candidate release and an identified rollback target. After the candidate writes a record, can the rollback target still read the value the customer expects? Revenant shall run both application builds against disposable PostgreSQL state, test that expectation, and return evidence a reviewer can replay before merge.

The first release serves developers using Kiro and reviewers of stateful services in GitHub. The Kiroween category is **Frankenstein**. Its defining combination is the candidate’s real writer and its predecessor’s real reader operating on the same persisted record. Amazon documents the operational problem and a prepare-then-activate rollout strategy. This establishes the problem class. Adoption by Amazon or the Kiro team remains an open question. [Amazon Builders’ Library, “Two-phase deployment technique”](https://aws.amazon.com/builders-library/ensuring-rollback-safety-during-deployments/)

## 1. Users and release scope

| User | Decision | What the user needs to see |
| --- | --- | --- |
| PR author using Kiro | Is my change compatible with our selected rollback target? | A local command, the failing step, and actual versus expected values. |
| Release reviewer | Is this check sufficient evidence to merge this change? | Build identities, passing controls, failed or untested scenarios, and a replay command tied to this run. |
| First-time evaluator | What happened to the customer’s order? | One browser action, a visible consequence, and a fixed rollout they can run themselves. |

**Supported workload.** One service per rehearsal, two immutable Linux container images per version pair, one PostgreSQL database per test case, synthetic fixtures, and deterministic HTTP/JSON operations. The operator supplies a compatible starting schema and selects the actual rollback image. Establishing which release is deployed is an operator responsibility. A Git parent or PR base alone is insufficient evidence of deployment.

**Scope boundary.** The first release covers a shared schema on which both builds can start, including changes to how values are encoded within a column. Schema downgrade orchestration, distributed transactions, overlapping writer races, production traffic capture, and automatic repair or deployment are outside this release. Sequential handoff is enough to test a persisted value across versions. Passing evidence applies to the recorded scenarios and environment.

## 2. Rehearsal contract

A **scenario** is a versioned declaration of a synthetic input, a write operation, a read operation, and the business fields that must survive the handoff. The service’s own code performs both operations. An **assertion** compares the reader’s typed output with an expectation defined independently of either release’s response. A **control** exercises one build as both writer and reader.

| Case | Writer | Reader | Question |
| --- | --- | --- | --- |
| Baseline control | Rollback target | Rollback target | Does the established workflow work on this fixture? |
| Candidate control | Candidate | Candidate | Does the proposed release work in isolation? |
| Upgrade | Rollback target | Candidate | Can the candidate interpret existing data? |
| Rollback | Candidate | Rollback target | Can the rollback release interpret newly written data? |

For each case the runner provisions fresh state, initializes the declared schema, starts the writer, performs the write, and captures the logical record reference. It then stops the writer, starts the reader against that same database, reads the same record, evaluates assertions, and tears down the case. Switching releases preserves committed state. Switching cases clears it. Same-version controls use the same handoff procedure.

The writer must acknowledge persistence and return a usable reference before the handoff. If the write times out after a possible commit, classify the case as inconclusive. Any retry gets fresh state. Capture the allowlisted stored fields immediately after the commit, so the inspector can show what the writer persisted even if the reader mutates the row or teardown has finished.

**Order acceptance example.** The judge places synthetic order `R-49` for USD 49.00. Both releases expose the same public order representation. Internally, the older writer uses `total_cents` and the new writer uses `amount_minor` in a PostgreSQL JSONB column. The oracle expects the exact order ID, currency `USD`, and integer amount `4900`. The intentionally incompatible older reader defaults the missing amount to zero. HTTP 200 with a zero amount is a failed business assertion. The example represents an incorrect order display, with no payment transaction.

**Fixed rollout.** Prepare a build that reads both encodings and continues to write the old encoding. Then activate a build that reads both and writes the new encoding. Test the original-to-prepared and prepared-to-activated pairs separately. Display each rollback target explicitly. Rolling straight from activated back to original can still fail.

## 3. Functional requirements

| ID | Requirement | Acceptance evidence |
| --- | --- | --- |
| FR-01 | Before provisioning, the runner shall validate a versioned manifest containing the two image digests, schema/bootstrap identity, scenario ID, fixture, service-relative write/read operations, record reference binding, assertions, and timeout. | Invalid version, mutable tag alone, missing assertion, or external operation URL yields a field-specific error and starts zero containers. |
| FR-02 | When a scenario runs, the runner shall execute all four cases on isolated state and preserve the writer’s committed record across each handoff. | The same synthetic order ID can be inserted in every case. No case sees another case’s rows. Concurrent runs with that ID remain independent. |
| FR-03 | When evaluating a read, the runner shall check the declared response status and typed business fields. It shall distinguish missing, null, zero, and a numeric string. | HTTP 200 plus `0`, `null`, a missing amount, or `"4900"` fails an integer expectation of `4900`. A missing order or reader error after successful startup is visible with the failing operation. |
| FR-04 | The runner shall derive a run verdict from required cases using the decision table below. It shall retain completed evidence when another case fails. | A broken control, unavailable image, failed schema setup, or timeout cannot produce a compatibility pass. A valid cross-version failure identifies its direction. |
| FR-05 | Each execution shall emit a human summary and a versioned JSON report, with the assertion evidence and identities required for replay. | Local CLI, CI summary, and browser agree on the verdict for the same run ID. A reviewer can inspect the exact expected and observed value and identify its writer and reader. |
| FR-06 | Given a report and its pinned inputs, the CLI shall support a one-command replay against fresh disposable state. | On a clean supported runner with the inputs available, replay repeats the failing assertion and its direction. Missing input produces an actionable error naming the missing digest. |
| FR-07 | A GitHub Actions job shall invoke the same CLI, publish its report and replay instructions, and signal the run verdict to the PR reviewer. | An incompatible candidate and an inconclusive run both produce unsuccessful checks with distinct summaries. A matching all-pass run succeeds. |
| FR-08 | The public demo shall let a guest rehearse a bundled case, inspect its synthetic record, and run the fixed rollout without credentials. | A fresh browser shows a run ID, writer, reader, expected and observed amounts, and a keyboard-operable replay action. Completed examples carry a recorded-run label whenever shown. |
| FR-09 | A second service shall be configurable using the documented manifest and a service-owned fixture adapter exposing write/read operations. | A fresh checkout runs the second scenario without edits to runner code. Record the adapter, setup steps, elapsed onboarding time, and any help needed. |
| FR-10 | When a Kiro-assisted edit touches a watched serializer, a scoped Kiro hook shall invoke the documented rehearsal for that fixture. Project steering shall restrict rehearsal data and resources to the approved test scope. | Preserve the actual spec change, hook definition, triggering edit, invocation, and resulting report. Editing an unrelated file does not run the hook. Human review precedes application fixes. |

**Build and expectation provenance (FR-01, FR-07, FR-10).** Resolve the candidate from the exact source under review before running. The local hook builds the edited working tree, records its source fingerprint and resulting image identity, and keeps the rollback target fixed. CI records the tested commit, platform and image digest. Verify that changing only the candidate serializer produces a different candidate digest and that the reported run actually used it. A stale or unavailable build yields exit 2. Use a reviewer-approved fixture and oracle for the required PR check. A PR that changes them may run the proposed scenario separately while preserving the existing check and surfacing the change for review. Retain the exact images or a digest-verifiable image bundle alongside the replay inputs.

### Verdict and interface

| Run verdict | Rule, in evaluation order | CLI exit |
| --- | --- | --- |
| Inconclusive | A required case lacks valid evidence, setup or orchestration failed, or either same-version control failed. Report any observed cross-version mismatches alongside the cause. | 2 |
| Incompatible | Both controls passed, every required case completed, and at least one cross-version assertion failed. | 1 |
| Passed | Every required assertion passed in all four cases. Name the tested scenarios in the summary. | 0 |

For a valid case, an unexpected response from a ready application is application evidence. Failure to provision the case or determine what the application returned is an execution error. Invalid input also returns exit 2. Cancellation shall yield a non-successful CI outcome and mark any retained report incomplete.

For a reader that terminates during a read, require a successful pre-read readiness check plus attributable application failure evidence before classifying the case as a mismatch. An unexplained disconnect, out-of-memory kill, or deadline expiry yields exit 2. Verify the distinction with a reader returning a contract-breaking response and a separate run whose reader is stopped externally. An incompatible verdict describes the tested *release pair*. Label the failing direction so a forward-read failure cannot be presented as a failed rollback.

**Proposed CLI contract.** The order manifest names the two builds. The first command writes the report. The second resolves the immutable input bundle identified in that report. These commands specify the implementation target.

```sh
revenant run --manifest scenarios/order.yaml --report artifacts/order.json
revenant replay --report artifacts/order.json
```

**Evidence contract.** The report shall include schema and runner versions, run ID, UTC timestamps, duration by phase, fixture/manifest/bootstrap digests, PostgreSQL and application image digests, application revisions when known, and case results. Each result shall include writer and reader identity, operation, completed assertions, allowlisted expected and observed fields, and a stable failure code. Include a replay command and a reference to the immutable manifest and fixture bundle, retained with each CI report. Redact credentials, headers, raw session data, and unrestricted database rows. Render only explicitly allowlisted synthetic fields in the public inspector.

## 4. Operational and quality requirements

The following limits and timing budgets are proposed acceptance targets. Measurements begin with the first working runner.

| ID | Requirement and verification |
| --- | --- |
| NFR-01 · Isolation | Run user-owned manifests in their own local or CI environment. The public service shall accept only enumerated bundled scenario IDs and pinned images. Reject custom repositories, image URLs, database URLs, and shell commands before scheduling a job. Case containers get an isolated test network and ephemeral credentials. They have no host Docker socket or production credentials. |
| NFR-02 · Time and capacity | For one four-case order run, target a warm p95 of 90 seconds across 20 runs on a documented Linux runner with 2 vCPU, 4 GiB RAM, and pre-pulled images. Measure cold pulls separately. Bound execution at 180 seconds after dispatch. The hosted demo shall allow one active rehearsal and at most three queued jobs per instance, give waiting jobs a 180-second queue deadline, and return a visible busy response when full. Show queue wait separately from execution. |
| NFR-03 · Recovery | Tag every runtime resource with its run ID. On pass, failure, timeout, or cancellation, remove only resources owned by that run. After a runner restart, reclaim abandoned resources within ten minutes without interrupting live jobs. Verify by cancelling during the handoff and starting a second run with the same fixture. |
| NFR-04 · Repeatability | Pin the fixture, builds, schema, database version, and runner. Record any deterministic seed. Across three fresh runs of each reference scenario, require the same verdict, failed field and direction. Unique run IDs, ports, timestamps and durations may vary. A manual retry creates a new run linked to the original. |
| NFR-05 · Usability | A first-time evaluator shall be able to start the bundled order case and identify which release misread which value within two minutes after results appear. Test with two people unfamiliar with the fixture. Both must be able to describe the failure unaided. Provide keyboard access, visible focus, text verdicts, and readable mobile layout. |
| NFR-06 · Data lifecycle | Use PostgreSQL for disposable application state. The fixture bootstrap identifies its schema version and lookup key. Use the same indexed record key for writer and reader lookups. Keep reports and replay inputs as artifacts. The demo needs no long-lived customer database. Test recovery by recreating the case from its inputs. Retain judge-facing evidence and its pinned inputs through the event judging period. |

**Hosted boundary checks.** Keep the public web process unprivileged. Only its isolated worker may provision the fixed demo builds. Execute PR code on a disposable CI runner with no deployment credentials. With one worker, three jobs ahead can consume the entire 180-second queue budget. Expire a waiting job visibly at its deadline, release its slot, and keep a clearly labelled completed run available for immediate inspection. Report queue expiry separately from software compatibility. For warm p95, use the 19th ordered duration out of 20 scheduled trials and report all timeouts and errors alongside it.

## 5. Evidence needed before release

The research method comes from Weaponized Curiosity. Each consequential claim below has a baseline, an observation that could disprove it, and a decision that follows. A local Django check verified the historical compatibility mechanism. The product runner, target-stack tests and user trials are pending. [Weaponized Curiosity](https://github.com/ayushrajsinghparihar/weaponized-curiosity)

| Priority | Claim under test | Controlled comparison and decision |
| --- | --- | --- |
| 1 · Independent regression | The runner can identify a documented version transition without embedding a verdict for that project. | Use a PostgreSQL-backed Django session with a harmless synthetic preference. Freeze the 3.0.14 reader, the fixture, test configuration, and assertion. Compare a 3.1.0 writer with a 3.1.1 writer under the documented transition configuration. The older reader should recover the preference only with the fixed writer. Run both four-case matrices and record exact image identities. If controls fail, diagnose the environment. If both writer versions give the same result, inspect the version/configuration assumptions. |
| 2 · Added signal | A version pair can pass isolated tests while violating a customer-visible invariant during rollback. | Baseline the order scenario using both same-version controls and HTTP status alone. Run the unchanged fixture with the amount assertion across versions. Expect a failure on the unsafe rollback and passing results for both adjacent fixed rollout pairs. Record observed values. |
| 3 · Reuse | A common runner saves repeat work beyond one repository. | Have another developer integrate the second service from the README. Compare changes required with the incumbent approach of writing a bespoke integration job. Capture runner edits, adapter work, time and friction. If it requires product-specific branches in the runner, narrow the portability claim to the supported fixtures. |

Django closed ticket #31864 with an encoding fix and lists the fix in 3.1.1. These two publications describe the same upstream change. The historical configuration belongs only in the isolated reference fixture. A successful independent run requires both release images executing their own session code. [Django ticket #31864](https://code.djangoproject.com/ticket/31864) · [Django 3.1.1 release notes](https://docs.djangoproject.com/en/3.1/releases/3.1.1/)

**Verification record · 25 November 2026.** The plan review ran seven distinct writer/reader combinations on Windows, Python 3.10.18, using Django's database session backend and a fresh SQLite file per pair. Each release ran in its own process. The test used the PyPI release wheels, verified their published SHA-256 digests, pinned shared dependencies (asgiref 3.2.10, sqlparse 0.3.1, pytz 2020.1), and used one ephemeral test key and Django's historical transition configuration. The writer created one session containing the synthetic value `display=compact`. The reader looked up the persisted session and read that field using its own release's code.

| Writer | Reader | Observed result (one trial per pair) |
| --- | --- | --- |
| 3.0.14, 3.1.0, 3.1.1 | Same version as writer | All three returned `compact`. |
| 3.0.14 | 3.1.0 or 3.1.1 | Both returned `compact`. |
| 3.1.0 | 3.0.14 | Read raised an exception. |
| 3.1.1 | 3.0.14 | Returned `compact`. |

This establishes the fixture's discriminatory power on SQLite. Reproduction through Revenant's HTTP adapter, Linux images, PostgreSQL handoff, CLI and CI remains an open acceptance gate.

**Alternative considered.** A service-specific integration test can cover the exact order defect. Revenant must earn its overhead through reusable orchestration, controls, and replay. Pact already exposes a compatibility matrix for consumer/provider contracts. Revenant’s narrower scope is persisted business data read across actual builds of one service. The second-service trial tests whether that difference creates value. [Pact deployment checks](https://docs.pact.io/pact_broker/can_i_deploy)

## 6. Release acceptance and Kiro evidence

| Gate | Required evidence | Requirement coverage |
| --- | --- | --- |
| Runner correctness | Fresh-state order matrix, controls, two-phase fixed rollout, historical Django comparison, and a deliberately broken environment with an inconclusive verdict. | FR-01–04, FR-09, NFR-04 |
| Reviewer workflow | Clean-checkout replay, PR evidence artifact, unsuccessful and successful check summaries, and matching CLI/browser results. | FR-05–08, NFR-06 |
| Public operation | Hosted bundled run from a fresh browser, invalid-input and capacity tests, cancellation cleanup, measured runtime, and unaided usability trials. | FR-08, NFR-01–05 |
| Kiro development | Root `.kiro` history with this requirements baseline, steering used during development, a real hook invocation, and a write-up tracing a requirement through implementation and verification. Identify what Kiro contributed and what a human corrected. | FR-10 |

**Competition delivery.** Prepare an installable new project, a public licensed GitHub repository with its root `.kiro` directory, English testing instructions, a free working demo available through judging, a public YouTube video under three minutes, and the Kiro usage write-up. Disclose incorporated pre-existing work, including upstream reference fixtures. Target submission before 4 December 2026 at 2 p.m. Pacific (5 December at 3:30 a.m. IST). This SRS is a planning artifact prepared in Codex. Evidence of Kiro use must come from actual development sessions. [Kiroween rules, Project Requirements and Submission Requirements](https://kiroween.devpost.com/rules) · [Kiro spec workflow](https://kiro.dev/docs/specs/) · [Kiro hooks](https://kiro.dev/docs/hooks/)

**Demo acceptance.** Open on the $49 order, run the rollback, inspect the mismatched value, then replay the corrected rollout. Show the independent case and one Kiro-assisted change using captured evidence. This gives the panel a customer consequence for impact, an observable Kiro workflow for implementation, a single decision for design, independent evidence for the idea, and a complete sequence for presentation. [Judges’ published guidance](https://kiroween.devpost.com/updates/47909-meet-the-kiroween-judges)

**First implementation decision.** Spend the first two build days on the Django comparison and its controls. Freeze the result evaluator before running the affected and fixed pairs. If the historical environment blocks both, report the missing dependency and continue validating the runner with the order fixture. Restore the independent-evidence claim only after a recorded, replayable result supports it.

**Calendar and cut line (IST).** By 26 November, attempt both Django version pairs on the target stack. Capture Kiro evidence from the first build session. By 29 November, demonstrate the order matrix and a reproducible CI failure. By 2 December, freeze the guest demo and the adjacent fixed rollout. Use 3–4 December for a clean installation, the Kiro write-up, the video, and submission. Use the Django adapter for the second-service onboarding trial. Report any missing usability or timing evidence. Preserve both same-version controls, both cross-version cases, the approved assertions, and explicit failure reporting.

**Judging access.** Configure demo availability and artifact retention through 29 January 2027 at 1 p.m. Pacific (30 January at 2:30 a.m. IST). Test anonymous access to the live URL, the exact submitted revision, and a sample replay before submitting. [Official rules, Dates and Timing and Testing](https://kiroween.devpost.com/rules)
