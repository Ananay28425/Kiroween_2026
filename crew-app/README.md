# Revenant for Kiro Crew

Review whether the previous release can still read records written by a candidate release. Compare the recorded order rollout and Django session cases, or open a Revenant JSON report from your own rehearsal. The dashboard shows what passed, what changed, and the record behind the rollback verdict.

## Install and review

The release review page follows Crew's light or dark mode and uses the host notification when a review export is prepared. The sidebar badge counts unique incompatible runs among the currently loaded local reports. Select a case in the matrix to open its writer, reader, HTTP results and record evidence.

Open two reports to see which HTTP statuses and checked values changed between the runs. Revenant checks fixture and schema identity, bootstrap digest and expected checks before displaying field changes. The comparison names the runs in display order. Inconclusive runs retain their individual case evidence.

Clone this repository and import its folder in Crew. When Crew asks whether to trust this app, review the source and grant trust for Revenant individually. The app runs locally and needs no third-party execution setting for other apps.

1. In Kiro Crew, open **App Store** and install from the local directory containing this README and `app.json`.
2. Enable **Revenant** and open it from the sidebar.
3. Use **Open one or two local reports** to inspect version 1 JSON reports from any Revenant scenario. Each panel shows its own run ID, verdict and all four cases. Expand a case to inspect the writer, reader, HTTP status, typed assertions and stored record.
4. Choose **Customer order** or **Django session** to review labeled recordings without first running Docker. Local report files are read in your browser.

To produce a report, run Revenant in its main project checkout with `python -m revenant.cli run --manifest artifacts/scenarios/order.yaml`, or use the Revenant Power in Kiro IDE. For the bundled order manifest, an incompatible result is expected. Open the JSON path printed by that run in Crew.

## Package

Use **Save release review** to download the verdict, run ID, image identities and mismatches for a pull request. Imported reports with contradictory case outcomes are rejected.

The installable files are `app.json` and `ui/dist/index.mjs`. The page uses React from the Crew host and ships with four labeled recordings. It requires no backend for report review.

From the main Revenant checkout, regenerate the page with `python tools/build_crew_app.py` when the standalone viewer or recordings change. Verify the packaged output with `python tools/build_crew_app.py --check`.
