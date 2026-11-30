# Revenant

Revenant checks whether a rollback release can still read the business values a candidate writes. Each run exercises two same-version controls, an upgrade, and a rollback. Every case hands the same committed record from writer to reader in its own disposable PostgreSQL database.

## Run a rehearsal

Use Python 3.10 or later and a running Linux Docker engine. The fixture builder needs access to Docker Hub and PyPI. The rehearsal itself uses preloaded images and an internal Docker network.

```sh
python -m pip install -e ".[test]"
python tools/build_scenarios.py all
revenant run --manifest artifacts/scenarios/django-affected.yaml --report artifacts/django-affected.json
revenant run --manifest artifacts/scenarios/django-fixed.yaml --report artifacts/django-fixed.json
revenant run --manifest artifacts/scenarios/order.yaml --report artifacts/order.json
revenant replay --report artifacts/order.json
```

Use `--platform linux/arm64` when building on an ARM64 Docker engine. Keep the report and its `inputs-*.json` file together and retain the referenced Docker images. Run the report’s replay command from the report directory. Replay writes a new report linked to the original run.

| Manifest | Expected exit | Expected result |
| --- | --- | --- |
| `django-affected.yaml` | 1 | The Django 3.1.0 writer persists a session the 3.0.14 reader cannot decode. Both same-version controls pass. |
| `django-fixed.yaml` | 0 | The 3.1.1 writer uses the compatible encoding and the same old reader recovers the preference. |
| `order.yaml` | 1 | Both releases pass their controls. The rollback reader returns HTTP 200 and reports USD 0.00 for an order worth USD 49.00. |
| `order-prepare.yaml` | 0 | The prepared release can read both encodings and continues writing the original one. |
| `order-activate.yaml` | 0 | The prepared rollback target can read the newly activated encoding. |

Exit 2 means the evidence is inconclusive. The report identifies the failing phase and retains any completed cases. The Django reference fixture uses released packages and synthetic data to exercise an upstream compatibility regression. Use its historical settings inside the disposable fixture. [Django issue #31864](https://code.djangoproject.com/ticket/31864)

## Add a service

Use a generated manifest as an example. Pin the rollback target, candidate, PostgreSQL and Python probe images. The app image should start an HTTP server on `REVENANT_PORT` and use the injected `REVENANT_DB_*` settings. Return HTTP 200 on the configured health path after checking database readiness. Supply a POST operation that commits the fixture and returns a string reference, a GET path containing `{record_ref}`, and typed expected values for the read. The snapshot SQL must return a single JSON object using the `:'record_ref'` parameter. Include only explicitly approved synthetic fields. Run repository-owned manifests on your trusted local or CI runner.

## Run tests

Run `python -m pytest` for manifest, verdict, and report tests. After building all fixture images, set `REVENANT_DOCKER_TESTS` to the absolute `artifacts` directory and run the tests again to include the five Docker scenarios and replay. Docker acceptance writes the reports into that directory.

## GitHub Actions evidence

The [Revenant rehearsal workflow](.github/workflows/revenant.yml) runs the reference acceptance suite on pull requests and pushes to `main`. Its job summary shows the actual results, including the two expected incompatibilities. A manual run can select a single scenario. That mode propagates the CLI exit code to the job, including exit 1 for an incompatible pair and exit 2 when the evidence is inconclusive.

Download the `revenant-evidence` artifact from the run. Match the Docker image store used by the run, as shown by the storage driver in `docker-runtime.txt`. Docker can assign different local IDs in its classic and containerd image stores. Load the exact application images with `docker image load -i fixture-images.tar`. Pull PostgreSQL and Python by the pinned references under `database.image.reference` and `http_client.reference` in the matching `inputs-*.json` file. Use the platform recorded in that file, then run the report’s replay command from the extracted directory.

For your own service, keep the required check and its approved manifest under reviewer control. Pass the actual rollback image and the candidate built from the reviewed checkout. This repository’s acceptance workflow checks the bundled scenarios.
