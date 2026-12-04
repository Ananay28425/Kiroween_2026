# Revenant

Can yesterday’s release read what today’s release wrote? Revenant rehearses that handoff using real release images and one disposable PostgreSQL database per case. The candidate commits a fixture, then the rollback target reads the same record. Revenant checks the HTTP status and the exact business values before a team ships.

Built for backend engineers who change persisted data formats, release engineers and SREs who own rollback plans, and platform teams that want an executable compatibility check on pull requests.

## Try the Frankenstein rehearsal

Open **Customer order** in the public viewer. In the recorded rehearsal, both releases pass their own checks. After the new writer commits a $49.00 order, the old reader returns HTTP 200 with a $0.00 total. The stored record and the reader’s response are displayed separately. The prepared reader recovers $49.00. [Open the demo](https://ananay28425.github.io/Kiroween_2026/report-viewer.html)

```mermaid
flowchart LR
    Candidate["Candidate writes the order"] --> State[("PostgreSQL retains the committed record")]
    State --> Target["Rollback target reads after the candidate stops"]
    Target --> Check["Expected $49.00 · Observed $0.00 · HTTP 200"]
```

Switch to **Django session** for the upstream regression. The rollback target stays at Django 3.0.14. Change the writer from 3.1.0 to 3.1.1 and watch the saved preference become readable.

## Why we built it

A healthy rollback can still break what customers see. The old application starts and passes its health check, but it can no longer interpret records written by the candidate. Amazon documents this failure mode using a release that starts compressing persisted data. Once the new writer is active, the older reader cannot decode what it wrote. [Amazon Builders’ Library](https://aws.amazon.com/builders-library/ensuring-rollback-safety-during-deployments/)

Django exposed the same problem during the 3.1 transition. The session encoding change meant that setting the documented transition hashing algorithm alone was insufficient for mixed-version deployments. Django fixed the encoding behavior in 3.1.1. Revenant reproduces this with released packages, PostgreSQL, and an adapter that stores a synthetic display preference. The fixture holds the Django 3.0.14 rollback target constant. It observes HTTP 422 from the adapter after a 3.1.0 write and recovers the preference after a 3.1.1 write. HTTP 422 is how this adapter surfaces the decode failure. [Django issue #31864](https://code.djangoproject.com/ticket/31864) · [Django 3.1.1 release notes](https://docs.djangoproject.com/en/3.1/releases/3.1.1/)

## Architecture

```mermaid
flowchart LR
    subgraph Entrypoints[Execution entry points]
        Local[Developer terminal]
        Power[Kiro IDE and Revenant Power]
        CI[GitHub Actions]
        Editor[Other editor terminal or task]
    end
    Local --> CLI[Revenant CLI]
    Power -->|Terminal via Agent Skill| CLI
    CI --> CLI
    Editor --> CLI
    Manifest[Service-owned YAML or JSON manifest] -->|validate or run| CLI
    CLI --> Contract[Pydantic manifest validation]
    CLI -->|manifest-schema| Schema[JSON Schema for editor tooling]
    Contract -->|run or replay| Runner[Four-case runner]
    Images[Pinned application, PostgreSQL and probe images] --> Runtime
    Runner --> Runtime
    subgraph Runtime[Fresh Docker resources per case]
        direction TB
        Probe[HTTP probe] -->|POST fixture, then GET committed record| App[Writer stops before reader starts]
        App -->|Same database through handoff| DB[(PostgreSQL with disposable volume)]
        DB -->|Read-only snapshot with explicit fields| Evidence[Stored record evidence]
    end
    Runtime -->|HTTP responses, stored fields and cleanup outcome| Runner
    Runner -->|Verdict and case evidence| CLI
    CLI -->|Exit 0, 1 or 2| Entrypoints
    CLI -->|Write| Report[Version 1 JSON report]
    CLI -->|Write| Inputs[Digest-addressed replay inputs]
    Report -->|replay| CLI
    Inputs -->|Verify digest and reload manifest| CLI
    Report -->|Publish| Artifacts[CI summary and downloadable artifacts]
    Inputs -->|Publish| Artifacts
    Report -->|Local file import| Browser[Standalone report viewer]
    Report -->|Local file import| Crew[Revenant for Kiro Crew]
    Report -->|Read fresh report| Power
    Recordings[Labeled recorded examples] --> Browser
    Browser -->|Build shared viewer and recordings| Crew
```

Each case starts with a fresh database, volume, and internal Docker network. The runner bootstraps the schema, starts the writer, waits for health, posts the fixture, and captures the committed record reference. It snapshots explicitly named database fields before stopping the writer. The reader starts against that same database. The runner fetches the record, checks the expected HTTP status and typed values, then tears down the case.

| Case | Writer | Reader | What it checks |
| --- | --- | --- | --- |
| Baseline control | Rollback target | Rollback target | The earlier release reads its own writes. |
| Candidate control | Candidate | Candidate | The candidate reads its own writes. |
| Upgrade | Rollback target | Candidate | The candidate reads earlier data. |
| Rollback | Candidate | Rollback target | The rollback target reads candidate data. |

### Verdicts

| Exit | Verdict | Meaning |
| --- | --- | --- |
| `0` | Passed | Both controls and both cross-version cases passed. |
| `1` | Incompatible | Both controls passed and a cross-version case mismatched. |
| `2` | Inconclusive | A control failed, the run was interrupted, or setup, execution, or cleanup could not complete. Invalid manifests also exit 2. |

A verdict covers the specific manifest, image pair, and fixture. Use a separate manifest per scenario to exercise more records, schema assumptions, and release pairs.

## Revenant

### Run a reference scenario

Use Python 3.10 or later and a running Linux Docker engine. Fixture image builds need access to Docker Hub and PyPI. Rehearsals use preloaded images. Add `--platform linux/arm64` to the fixture build on an ARM64 Linux Docker engine.

```sh
python -m pip install -e ".[test]"
python tools/build_scenarios.py all
revenant validate --manifest artifacts/scenarios/django-affected.yaml
revenant run --manifest artifacts/scenarios/django-affected.yaml
revenant run --manifest artifacts/scenarios/django-fixed.yaml
```

`run` prints the report path and defaults to `artifacts/runs/<run-id>.json`. Inspect one or two reports at once in the [browser viewer](report-viewer.html). Open the HTML from a downloaded checkout to use it offline. Its order and Django recordings are also available before you run Docker.

| Reference manifest | Expected exit | Observed behavior in the fixture |
| --- | --- | --- |
| `django-affected.yaml` | `1` | Django 3.0.14 cannot recover the preference written by 3.1.0. |
| `django-fixed.yaml` | `0` | The same reader recovers the preference written by 3.1.1. |
| `order.yaml` | `1` | The rollback reader returns HTTP 200 with the wrong amount. |
| `order-prepare.yaml` | `0` | Prepare the reader for both formats while retaining the original write format. |
| `order-activate.yaml` | `0` | Activate the new write format after deploying the prepared reader. |

### Add a service

Use a version 1 manifest generated by `tools/build_scenarios.py` as a starting point. Change the scenario ID, releases, schema, synthetic fixture, and expected behavior to match your service. A scenario may test an order, a subscription, an inventory item, a session preference, or another record exposed through the same HTTP and PostgreSQL contract.

1. Supply the actual rollback and candidate images. Use immutable image IDs or repository digests. Pin compatible PostgreSQL and Python probe images too.
2. Have each service image accept `REVENANT_PORT` and the `REVENANT_DB_HOST`, `REVENANT_DB_PORT`, `REVENANT_DB_NAME`, `REVENANT_DB_USER`, and `REVENANT_DB_PASSWORD` environment variables. The health path must return HTTP 200 when the app is ready to use the database.
3. Provide a POST endpoint that commits the fixture and returns a string reference. Provide a GET path containing `{record_ref}` to fetch that record.
4. Set the expected HTTP statuses and business assertions. Use direct field names or [JSON Pointers](https://www.rfc-editor.org/rfc/rfc6901.html) such as `/items/0/sku` for nested fields. Expected values can be strings, integers, numbers, booleans, or null. Missing and unsupported values are distinct outcomes.
5. Supply bootstrap SQL and a read-only snapshot `SELECT` returning a single JSON object. Bind `:'record_ref'` and allowlist only the top-level scalar fields suitable for sharing.

For example, an inventory adapter might return `{"record":{"sku":"SKU-784"}}` on write and expose the item under `item` on read. These operation sections fit that contract.

```yaml
write:
  path: /items
  status: 201
  record_ref_field: /record/sku
  fixture:
    sku: SKU-784
    units_on_hand: 275
    discontinued: false
read:
  path: /items/{record_ref}
  status: 200
  assertions:
    /item/sku: SKU-784
    /item/units_on_hand: 275
    /item/discontinued: false
```

To try different values immediately with the bundled order service, copy `order-activate.yaml`, give it a new scenario ID, and change `write.fixture` and `read.assertions` to match. For example, use `R-784`, `184725` and `AUD`. The fixture’s HTTP contract governs which inputs are valid. The report viewer displays custom values as recorded, without inferring a currency or unit.

```sh
revenant validate --manifest scenarios/inventory.yaml
revenant run --manifest scenarios/inventory.yaml
```

`validate` checks the declaration without starting Docker. `run` checks the actual images, endpoints, and database. Run reviewed manifests with synthetic data on your trusted local or CI runner.

### Replay and CI

Use the report’s `replay_command` from the directory containing the original report and its `inputs-*.json` sidecar. Keep the referenced images available. Replay verifies the inputs digest, starts fresh containers, and writes a new report linked to the original run.

The [GitHub Actions workflow](.github/workflows/revenant.yml) exercises the reference scenarios and replay. Its acceptance job checks expected failures as well as passes. Single-scenario manual runs propagate the CLI exit code. For your own release gate, run the CLI against an approved manifest with the actual rollback target and candidate images, and retain both JSON artifacts.

For CI evidence replay, download the `revenant-evidence` artifact. Load `fixture-images.tar` with `docker image load -i fixture-images.tar`. Use the same Docker image store as the runner if the manifest uses local image IDs. The artifact includes the storage driver in `docker-runtime.txt`. Pull the PostgreSQL and probe images from the sidecar’s `database.image.reference` and `http_client.reference`, using its recorded platform.

## Revenant Power

Install the repository root as a **Custom Power** in Kiro IDE. Open the Powers panel, choose **Add Custom Power**, and import the checkout folder containing [`plugin.json`](plugin.json). Install the Python package in the active workspace environment and start Docker for live runs. [Kiro Power installation](https://kiro.dev/docs/powers/installation/)

Ask Kiro, “Use Revenant to validate and rehearse `scenarios/inventory.yaml`. Which values survive rollback? Cite the run ID and show any mismatches.” Use `artifacts/scenarios/django-affected.yaml` for the bundled regression after building its images.

The Power packages the [rollback rehearsal Agent Skill](skills/rollback-rehearsal/SKILL.md). Kiro calls the same CLI from the workspace and reads the report written by that invocation. The CLI determines the verdict. Kiro explains the release pair, status, observed values, and partial evidence from an inconclusive run.

## Revenant for Kiro Crew

The release review page follows Crew's light or dark mode. The four-case matrix opens the evidence for each writer and reader pair. When you import reports, the Crew sidebar badge counts unique incompatible runs. Crew shows a notification when a review export is prepared.

Try the [public report viewer](https://ananay28425.github.io/Kiroween_2026/report-viewer.html). Select **Django session** to see the adapter recover the saved preference after the writer upgrade. The comparison highlights the changed HTTP status and business field, with the underlying records available below.

Download the standalone [Crew app repository](https://github.com/Ananay28425/revenant-crew). The app can save a release review with the run ID, release identities and specific mismatches for a pull request.

In Kiro Crew, open **App Store**, install the local [`crew-app`](crew-app) folder containing `app.json`, enable **Revenant**, and open it from the sidebar. Choose **Open one or two local reports** and select the JSON files written by the CLI, Power, or CI. Expand each case to see writer, reader, HTTP statuses, assertions, and stored fields. The Customer order and Django session tabs open labeled recordings. [Kiro Crew installation and packaging](https://kiro.dev/docs/crew/apps/publishing/)

Crew provides the review surface. Run rehearsals in your workspace or CI and bring the resulting files into Crew. The dashboard bundle reads files in the browser and reuses the standalone viewer. Run `python tools/build_crew_app.py` after changing the viewer or recordings, then check the generated output with `python tools/build_crew_app.py --check`.

## Editor portability

The integration contract is the `revenant` executable, its exit codes, version 1 YAML or JSON manifests, and version 1 JSON reports. Kiro uses Agent Plugins and Agent Skills on top of those interfaces. An editor adapter can delegate to the CLI and open the same report rather than implement Docker orchestration or verdict logic again. [Kiro Agent Plugins format](https://kiro.dev/docs/powers/)

Use terminal or task integration in editors such as Zed, VS Code, IntelliJ IDEA, Cursor, or Orca where the environment offers it. Use `revenant manifest-schema` to generate JSON Schema for an editor’s file association and `revenant validate --manifest <path>` for full runtime validation of the declaration. The Agent Skill is reusable in clients that support its format. Native extensions for those editors are future work.

## Verify locally

Run `python -m pytest` for manifest, verdict, and report tests. For full Docker acceptance, build both reference suites, set `REVENANT_DOCKER_TESTS` to the absolute `artifacts` directory, and rerun pytest. It checks both Django writers, both phases of the prepared rollout, an independently configured AUD amount, and replay of the incompatible order.
