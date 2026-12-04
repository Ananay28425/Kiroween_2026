---
name: rollback-rehearsal
description: Validate or run a Revenant rollback rehearsal for a reviewed service manifest, replay a report, and explain the observed compatibility evidence.
---

Use the user's workspace and a manifest approved for execution. The manifest defines the service, images, fixture, HTTP operations and expected values. If the user names a service without a usable manifest, help identify the missing inputs using the Add a service section of the README. Use a bundled example when the user asks for one.

If the user supplies a report and only asks for review, open that report directly. Include its run ID and state that the evidence is from an existing run. Use the same decision format below after reading the file.

1. Ensure Revenant is available in the active Python environment. Install it from its checkout with `python -m pip install -e .` if needed. For bundled examples, build any missing manifests and fixture images using the README.
2. Validate with `python -m revenant.cli validate --manifest "<path>"`. Use `python -m revenant.cli manifest-schema` to inspect the manifest shape if needed. Then run `python -m revenant.cli run --manifest "<path>"` using the same manifest. Let the CLI choose a fresh report path and wait for it.
3. Read **only the report path printed by this invocation**. Exit 0 means passed, 1 means incompatible and 2 means inconclusive. If there is no report, explain the command error. Recorded examples cannot establish the outcome of an attempted live run.
4. Cite the run ID and report path. Check both same-version controls and both cross-version cases. Describe any mismatch using its case, exact field or JSON Pointer, expected and observed value, assertion state and HTTP status. Preserve distinct values such as zero, false, null and missing. Use units only when the manifest or user defines them. For an inconclusive result, explain the failing phase or preflight error and note any available partial evidence.
5. For the synthetic order example, choose `artifacts/scenarios/order.yaml`. If asked about the two-stage fix, run `order-prepare.yaml` and `order-activate.yaml` separately. For Django, compare `django-affected.yaml` and `django-fixed.yaml`. A passing result covers the specific inputs and recorded image versions.
6. To replay, use `python -m revenant.cli replay --report "<path>"` with the original report and its inputs sidecar.

To inspect the evidence visually, open `report-viewer.html` or Revenant for Kiro Crew and use **Open one or two local reports**. Match the displayed run IDs with the terminal output.

## Release decision

Lead with the verdict and run ID. State whether this fixture passed all four cases, exposed an incompatibility, or needs investigation. For each failed check, name its writer and reader, show expected and observed evidence, and give the report path. For a failure during setup, execution, or cleanup, surface the reported cause and identify the case if available. Keep the conclusion scoped to the rehearsed fixture and images.
