// Recorded synthetic PostgreSQL rehearsals, indexed by scenario.
window.revenantRuns = {
  "order": {
    "run_id": "e6561553b07846dabc41294a60a707e4",
    "scenario": "order",
    "verdict": "incompatible",
    "started_at": "2026-11-27T06:15:05.768986+00:00",
    "finished_at": "2026-11-27T06:15:45.745805+00:00",
    "duration_ms": 39984,
    "error": null,
    "complete": true,
    "resolved_images": {
      "postgres@sha256:1eff563f6c868b9b433566e9f3cf6e5c79fbd3b95bf70ec7277d376cdbfc50d7": "sha256:1eff563f6c868b9b433566e9f3cf6e5c79fbd3b95bf70ec7277d376cdbfc50d7",
      "python@sha256:5be5aaecb962a41567bc8041f1e9e3432cb085b037fe057f9a562630b2e4b370": "sha256:5be5aaecb962a41567bc8041f1e9e3432cb085b037fe057f9a562630b2e4b370",
      "sha256:5211e09f228af58d9e53c426244d4b0d6e1c8756f0d5e6b8710843a275344fe4": "sha256:5211e09f228af58d9e53c426244d4b0d6e1c8756f0d5e6b8710843a275344fe4",
      "sha256:28b55695108383d15879f4d96efa219cd35e294d2b330b3f79c71c05d628cb08": "sha256:28b55695108383d15879f4d96efa219cd35e294d2b330b3f79c71c05d628cb08"
    },
    "cases": [
      {
        "name": "baseline_control",
        "status": "passed",
        "phase": "read",
        "code": null,
        "detail": null,
        "record_ref": "R-49",
        "stored": {
          "id": "R-49",
          "currency": "USD",
          "total_cents": 4900
        },
        "expected_status": 200,
        "observed_status": 200,
        "durations_ms": {
          "setup": 4297,
          "writer_ready": 1484,
          "write": 234,
          "snapshot": 203,
          "handoff": 2313,
          "read": 234,
          "cleanup": 1657
        },
        "cleanup_failed": [],
        "writer": {
          "reference": "sha256:5211e09f228af58d9e53c426244d4b0d6e1c8756f0d5e6b8710843a275344fe4",
          "revision": "source-c0e33f0090bf92af285c1cf96cb9731607b840f4d2f3eb8ec0b3dda9bfe77094"
        },
        "reader": {
          "reference": "sha256:5211e09f228af58d9e53c426244d4b0d6e1c8756f0d5e6b8710843a275344fe4",
          "revision": "source-c0e33f0090bf92af285c1cf96cb9731607b840f4d2f3eb8ec0b3dda9bfe77094"
        },
        "assertions": [
          {
            "field": "amount_minor",
            "expected": 4900,
            "state": "scalar",
            "observed": 4900,
            "passed": true
          },
          {
            "field": "currency",
            "expected": "USD",
            "state": "scalar",
            "observed": "USD",
            "passed": true
          },
          {
            "field": "id",
            "expected": "R-49",
            "state": "scalar",
            "observed": "R-49",
            "passed": true
          }
        ]
      },
      {
        "name": "candidate_control",
        "status": "passed",
        "phase": "read",
        "code": null,
        "detail": null,
        "record_ref": "R-49",
        "stored": {
          "id": "R-49",
          "currency": "USD",
          "amount_minor": 4900
        },
        "expected_status": 200,
        "observed_status": 200,
        "durations_ms": {
          "setup": 3750,
          "writer_ready": 1421,
          "write": 250,
          "snapshot": 235,
          "handoff": 2078,
          "read": 234,
          "cleanup": 1610
        },
        "cleanup_failed": [],
        "writer": {
          "reference": "sha256:28b55695108383d15879f4d96efa219cd35e294d2b330b3f79c71c05d628cb08",
          "revision": "source-254b0f12c46fa4acba6945a13cbc1dd36eaef2732fb87203ea45f857cd6b8eb7"
        },
        "reader": {
          "reference": "sha256:28b55695108383d15879f4d96efa219cd35e294d2b330b3f79c71c05d628cb08",
          "revision": "source-254b0f12c46fa4acba6945a13cbc1dd36eaef2732fb87203ea45f857cd6b8eb7"
        },
        "assertions": [
          {
            "field": "amount_minor",
            "expected": 4900,
            "state": "scalar",
            "observed": 4900,
            "passed": true
          },
          {
            "field": "currency",
            "expected": "USD",
            "state": "scalar",
            "observed": "USD",
            "passed": true
          },
          {
            "field": "id",
            "expected": "R-49",
            "state": "scalar",
            "observed": "R-49",
            "passed": true
          }
        ]
      },
      {
        "name": "upgrade",
        "status": "passed",
        "phase": "read",
        "code": null,
        "detail": null,
        "record_ref": "R-49",
        "stored": {
          "id": "R-49",
          "currency": "USD",
          "total_cents": 4900
        },
        "expected_status": 200,
        "observed_status": 200,
        "durations_ms": {
          "setup": 3640,
          "writer_ready": 1438,
          "write": 219,
          "snapshot": 218,
          "handoff": 2297,
          "read": 219,
          "cleanup": 1656
        },
        "cleanup_failed": [],
        "writer": {
          "reference": "sha256:5211e09f228af58d9e53c426244d4b0d6e1c8756f0d5e6b8710843a275344fe4",
          "revision": "source-c0e33f0090bf92af285c1cf96cb9731607b840f4d2f3eb8ec0b3dda9bfe77094"
        },
        "reader": {
          "reference": "sha256:28b55695108383d15879f4d96efa219cd35e294d2b330b3f79c71c05d628cb08",
          "revision": "source-254b0f12c46fa4acba6945a13cbc1dd36eaef2732fb87203ea45f857cd6b8eb7"
        },
        "assertions": [
          {
            "field": "amount_minor",
            "expected": 4900,
            "state": "scalar",
            "observed": 4900,
            "passed": true
          },
          {
            "field": "currency",
            "expected": "USD",
            "state": "scalar",
            "observed": "USD",
            "passed": true
          },
          {
            "field": "id",
            "expected": "R-49",
            "state": "scalar",
            "observed": "R-49",
            "passed": true
          }
        ]
      },
      {
        "name": "rollback",
        "status": "mismatch",
        "phase": "read",
        "code": "assertion_failed",
        "detail": null,
        "record_ref": "R-49",
        "stored": {
          "id": "R-49",
          "currency": "USD",
          "amount_minor": 4900
        },
        "expected_status": 200,
        "observed_status": 200,
        "durations_ms": {
          "setup": 3610,
          "writer_ready": 1375,
          "write": 265,
          "snapshot": 203,
          "handoff": 2188,
          "read": 219,
          "cleanup": 1718
        },
        "cleanup_failed": [],
        "writer": {
          "reference": "sha256:28b55695108383d15879f4d96efa219cd35e294d2b330b3f79c71c05d628cb08",
          "revision": "source-254b0f12c46fa4acba6945a13cbc1dd36eaef2732fb87203ea45f857cd6b8eb7"
        },
        "reader": {
          "reference": "sha256:5211e09f228af58d9e53c426244d4b0d6e1c8756f0d5e6b8710843a275344fe4",
          "revision": "source-c0e33f0090bf92af285c1cf96cb9731607b840f4d2f3eb8ec0b3dda9bfe77094"
        },
        "assertions": [
          {
            "field": "amount_minor",
            "expected": 4900,
            "state": "scalar",
            "observed": 0,
            "passed": false
          },
          {
            "field": "currency",
            "expected": "USD",
            "state": "scalar",
            "observed": "USD",
            "passed": true
          },
          {
            "field": "id",
            "expected": "R-49",
            "state": "scalar",
            "observed": "R-49",
            "passed": true
          }
        ]
      }
    ],
    "report_version": 1,
    "runner_version": "0.1.0",
    "platform": "linux/amd64",
    "schema_id": "orders-v1",
    "database_image": {
      "reference": "postgres@sha256:1eff563f6c868b9b433566e9f3cf6e5c79fbd3b95bf70ec7277d376cdbfc50d7",
      "revision": null
    },
    "fixture_digest": "sha256:709b07e7d578d24ec4c091e2963f060ff17733c7f5f526b017a2efb71bb6106a",
    "bootstrap_digest": "sha256:894d2f41bf9265839aafa7f0317e00f24d1254018399b6d461d144e706e78cc9",
    "manifest_digest": "sha256:638176083838aceaa43cf4d5a90e0e251b3f664828e9270a57345e5e2b50cf28",
    "inputs_file": "inputs-638176083838aceaa43cf4d5a90e0e251b3f664828e9270a57345e5e2b50cf28.json",
    "replay_command": "revenant replay --report order.json",
    "replay_of": null
  },
  "order-activate": {
    "run_id": "00394f107e1240459ea6aaacf7481fba",
    "scenario": "order-activate",
    "verdict": "passed",
    "started_at": "2026-11-27T06:17:19.101714+00:00",
    "finished_at": "2026-11-27T06:18:00.308190+00:00",
    "duration_ms": 41219,
    "error": null,
    "complete": true,
    "resolved_images": {
      "postgres@sha256:1eff563f6c868b9b433566e9f3cf6e5c79fbd3b95bf70ec7277d376cdbfc50d7": "sha256:1eff563f6c868b9b433566e9f3cf6e5c79fbd3b95bf70ec7277d376cdbfc50d7",
      "python@sha256:5be5aaecb962a41567bc8041f1e9e3432cb085b037fe057f9a562630b2e4b370": "sha256:5be5aaecb962a41567bc8041f1e9e3432cb085b037fe057f9a562630b2e4b370",
      "sha256:c4e6481f4a451689a662c0e5fdcb1e13e1001baffee3f264a673cf7314148bb1": "sha256:c4e6481f4a451689a662c0e5fdcb1e13e1001baffee3f264a673cf7314148bb1",
      "sha256:28b55695108383d15879f4d96efa219cd35e294d2b330b3f79c71c05d628cb08": "sha256:28b55695108383d15879f4d96efa219cd35e294d2b330b3f79c71c05d628cb08"
    },
    "cases": [
      {
        "name": "baseline_control",
        "status": "passed",
        "phase": "read",
        "code": null,
        "detail": null,
        "record_ref": "R-49",
        "stored": {
          "id": "R-49",
          "currency": "USD",
          "total_cents": 4900
        },
        "expected_status": 200,
        "observed_status": 200,
        "durations_ms": {
          "setup": 3672,
          "writer_ready": 1343,
          "write": 235,
          "snapshot": 187,
          "handoff": 1828,
          "read": 203,
          "cleanup": 1672
        },
        "cleanup_failed": [],
        "writer": {
          "reference": "sha256:c4e6481f4a451689a662c0e5fdcb1e13e1001baffee3f264a673cf7314148bb1",
          "revision": "source-096a54c7b8379164bd09a6510349489d207f94d50c59d13cf0c063ddb114b790"
        },
        "reader": {
          "reference": "sha256:c4e6481f4a451689a662c0e5fdcb1e13e1001baffee3f264a673cf7314148bb1",
          "revision": "source-096a54c7b8379164bd09a6510349489d207f94d50c59d13cf0c063ddb114b790"
        },
        "assertions": [
          {
            "field": "amount_minor",
            "expected": 4900,
            "state": "scalar",
            "observed": 4900,
            "passed": true
          },
          {
            "field": "currency",
            "expected": "USD",
            "state": "scalar",
            "observed": "USD",
            "passed": true
          },
          {
            "field": "id",
            "expected": "R-49",
            "state": "scalar",
            "observed": "R-49",
            "passed": true
          }
        ]
      },
      {
        "name": "candidate_control",
        "status": "passed",
        "phase": "read",
        "code": null,
        "detail": null,
        "record_ref": "R-49",
        "stored": {
          "id": "R-49",
          "currency": "USD",
          "amount_minor": 4900
        },
        "expected_status": 200,
        "observed_status": 200,
        "durations_ms": {
          "setup": 3594,
          "writer_ready": 1391,
          "write": 218,
          "snapshot": 219,
          "handoff": 2375,
          "read": 313,
          "cleanup": 1812
        },
        "cleanup_failed": [],
        "writer": {
          "reference": "sha256:28b55695108383d15879f4d96efa219cd35e294d2b330b3f79c71c05d628cb08",
          "revision": "source-254b0f12c46fa4acba6945a13cbc1dd36eaef2732fb87203ea45f857cd6b8eb7"
        },
        "reader": {
          "reference": "sha256:28b55695108383d15879f4d96efa219cd35e294d2b330b3f79c71c05d628cb08",
          "revision": "source-254b0f12c46fa4acba6945a13cbc1dd36eaef2732fb87203ea45f857cd6b8eb7"
        },
        "assertions": [
          {
            "field": "amount_minor",
            "expected": 4900,
            "state": "scalar",
            "observed": 4900,
            "passed": true
          },
          {
            "field": "currency",
            "expected": "USD",
            "state": "scalar",
            "observed": "USD",
            "passed": true
          },
          {
            "field": "id",
            "expected": "R-49",
            "state": "scalar",
            "observed": "R-49",
            "passed": true
          }
        ]
      },
      {
        "name": "upgrade",
        "status": "passed",
        "phase": "read",
        "code": null,
        "detail": null,
        "record_ref": "R-49",
        "stored": {
          "id": "R-49",
          "currency": "USD",
          "total_cents": 4900
        },
        "expected_status": 200,
        "observed_status": 200,
        "durations_ms": {
          "setup": 4531,
          "writer_ready": 1360,
          "write": 234,
          "snapshot": 235,
          "handoff": 1921,
          "read": 266,
          "cleanup": 1688
        },
        "cleanup_failed": [],
        "writer": {
          "reference": "sha256:c4e6481f4a451689a662c0e5fdcb1e13e1001baffee3f264a673cf7314148bb1",
          "revision": "source-096a54c7b8379164bd09a6510349489d207f94d50c59d13cf0c063ddb114b790"
        },
        "reader": {
          "reference": "sha256:28b55695108383d15879f4d96efa219cd35e294d2b330b3f79c71c05d628cb08",
          "revision": "source-254b0f12c46fa4acba6945a13cbc1dd36eaef2732fb87203ea45f857cd6b8eb7"
        },
        "assertions": [
          {
            "field": "amount_minor",
            "expected": 4900,
            "state": "scalar",
            "observed": 4900,
            "passed": true
          },
          {
            "field": "currency",
            "expected": "USD",
            "state": "scalar",
            "observed": "USD",
            "passed": true
          },
          {
            "field": "id",
            "expected": "R-49",
            "state": "scalar",
            "observed": "R-49",
            "passed": true
          }
        ]
      },
      {
        "name": "rollback",
        "status": "passed",
        "phase": "read",
        "code": null,
        "detail": null,
        "record_ref": "R-49",
        "stored": {
          "id": "R-49",
          "currency": "USD",
          "amount_minor": 4900
        },
        "expected_status": 200,
        "observed_status": 200,
        "durations_ms": {
          "setup": 4234,
          "writer_ready": 1719,
          "write": 250,
          "snapshot": 203,
          "handoff": 2719,
          "read": 312,
          "cleanup": 1969
        },
        "cleanup_failed": [],
        "writer": {
          "reference": "sha256:28b55695108383d15879f4d96efa219cd35e294d2b330b3f79c71c05d628cb08",
          "revision": "source-254b0f12c46fa4acba6945a13cbc1dd36eaef2732fb87203ea45f857cd6b8eb7"
        },
        "reader": {
          "reference": "sha256:c4e6481f4a451689a662c0e5fdcb1e13e1001baffee3f264a673cf7314148bb1",
          "revision": "source-096a54c7b8379164bd09a6510349489d207f94d50c59d13cf0c063ddb114b790"
        },
        "assertions": [
          {
            "field": "amount_minor",
            "expected": 4900,
            "state": "scalar",
            "observed": 4900,
            "passed": true
          },
          {
            "field": "currency",
            "expected": "USD",
            "state": "scalar",
            "observed": "USD",
            "passed": true
          },
          {
            "field": "id",
            "expected": "R-49",
            "state": "scalar",
            "observed": "R-49",
            "passed": true
          }
        ]
      }
    ],
    "report_version": 1,
    "runner_version": "0.1.0",
    "platform": "linux/amd64",
    "schema_id": "orders-v1",
    "database_image": {
      "reference": "postgres@sha256:1eff563f6c868b9b433566e9f3cf6e5c79fbd3b95bf70ec7277d376cdbfc50d7",
      "revision": null
    },
    "fixture_digest": "sha256:709b07e7d578d24ec4c091e2963f060ff17733c7f5f526b017a2efb71bb6106a",
    "bootstrap_digest": "sha256:894d2f41bf9265839aafa7f0317e00f24d1254018399b6d461d144e706e78cc9",
    "manifest_digest": "sha256:e9103f5366050d75aadd7bb18f30814ab4919dec772d573c63c17a34fece29a5",
    "inputs_file": "inputs-e9103f5366050d75aadd7bb18f30814ab4919dec772d573c63c17a34fece29a5.json",
    "replay_command": "revenant replay --report order-activate.json",
    "replay_of": null
  },
  "django-affected": {
    "run_id": "93ee831349364ba7a4a2899b10c5ffad",
    "scenario": "django-affected",
    "verdict": "incompatible",
    "started_at": "2026-11-27T06:13:32.381571+00:00",
    "finished_at": "2026-11-27T06:14:17.558456+00:00",
    "duration_ms": 45188,
    "error": null,
    "complete": true,
    "resolved_images": {
      "postgres@sha256:1eff563f6c868b9b433566e9f3cf6e5c79fbd3b95bf70ec7277d376cdbfc50d7": "sha256:1eff563f6c868b9b433566e9f3cf6e5c79fbd3b95bf70ec7277d376cdbfc50d7",
      "python@sha256:5be5aaecb962a41567bc8041f1e9e3432cb085b037fe057f9a562630b2e4b370": "sha256:5be5aaecb962a41567bc8041f1e9e3432cb085b037fe057f9a562630b2e4b370",
      "sha256:8188e43eedb94704beaabd559be56aadb0f9dc5646e1cd1451466767bbb2e1b7": "sha256:8188e43eedb94704beaabd559be56aadb0f9dc5646e1cd1451466767bbb2e1b7",
      "sha256:b73dba34ddbc9b5a9352123f656ff86853108108eb622e1211a3aae29399e184": "sha256:b73dba34ddbc9b5a9352123f656ff86853108108eb622e1211a3aae29399e184"
    },
    "cases": [
      {
        "name": "baseline_control",
        "status": "passed",
        "phase": "read",
        "code": null,
        "detail": null,
        "record_ref": "record-1",
        "stored": {
          "id": "record-1"
        },
        "expected_status": 200,
        "observed_status": 200,
        "durations_ms": {
          "setup": 3656,
          "writer_ready": 1672,
          "write": 203,
          "snapshot": 172,
          "handoff": 3797,
          "read": 234,
          "cleanup": 1875
        },
        "cleanup_failed": [],
        "writer": {
          "reference": "sha256:8188e43eedb94704beaabd559be56aadb0f9dc5646e1cd1451466767bbb2e1b7",
          "revision": "source-3355e9d47330a9559cb04982ddaaadfed04b301cf5db72b943b104ad0351df28"
        },
        "reader": {
          "reference": "sha256:8188e43eedb94704beaabd559be56aadb0f9dc5646e1cd1451466767bbb2e1b7",
          "revision": "source-3355e9d47330a9559cb04982ddaaadfed04b301cf5db72b943b104ad0351df28"
        },
        "assertions": [
          {
            "field": "display",
            "expected": "compact",
            "state": "scalar",
            "observed": "compact",
            "passed": true
          }
        ]
      },
      {
        "name": "candidate_control",
        "status": "passed",
        "phase": "read",
        "code": null,
        "detail": null,
        "record_ref": "record-1",
        "stored": {
          "id": "record-1"
        },
        "expected_status": 200,
        "observed_status": 200,
        "durations_ms": {
          "setup": 3828,
          "writer_ready": 1235,
          "write": 203,
          "snapshot": 172,
          "handoff": 4031,
          "read": 203,
          "cleanup": 1641
        },
        "cleanup_failed": [],
        "writer": {
          "reference": "sha256:b73dba34ddbc9b5a9352123f656ff86853108108eb622e1211a3aae29399e184",
          "revision": "source-8a0a7294768fb1dcc2c74f6f8ef3aa5bcc330b00d9ecce509cbc88643e9e8bce"
        },
        "reader": {
          "reference": "sha256:b73dba34ddbc9b5a9352123f656ff86853108108eb622e1211a3aae29399e184",
          "revision": "source-8a0a7294768fb1dcc2c74f6f8ef3aa5bcc330b00d9ecce509cbc88643e9e8bce"
        },
        "assertions": [
          {
            "field": "display",
            "expected": "compact",
            "state": "scalar",
            "observed": "compact",
            "passed": true
          }
        ]
      },
      {
        "name": "upgrade",
        "status": "passed",
        "phase": "read",
        "code": null,
        "detail": null,
        "record_ref": "record-1",
        "stored": {
          "id": "record-1"
        },
        "expected_status": 200,
        "observed_status": 200,
        "durations_ms": {
          "setup": 3422,
          "writer_ready": 1250,
          "write": 218,
          "snapshot": 188,
          "handoff": 3469,
          "read": 187,
          "cleanup": 1453
        },
        "cleanup_failed": [],
        "writer": {
          "reference": "sha256:8188e43eedb94704beaabd559be56aadb0f9dc5646e1cd1451466767bbb2e1b7",
          "revision": "source-3355e9d47330a9559cb04982ddaaadfed04b301cf5db72b943b104ad0351df28"
        },
        "reader": {
          "reference": "sha256:b73dba34ddbc9b5a9352123f656ff86853108108eb622e1211a3aae29399e184",
          "revision": "source-8a0a7294768fb1dcc2c74f6f8ef3aa5bcc330b00d9ecce509cbc88643e9e8bce"
        },
        "assertions": [
          {
            "field": "display",
            "expected": "compact",
            "state": "scalar",
            "observed": "compact",
            "passed": true
          }
        ]
      },
      {
        "name": "rollback",
        "status": "mismatch",
        "phase": "read",
        "code": "read_status",
        "detail": null,
        "record_ref": "record-1",
        "stored": {
          "id": "record-1"
        },
        "expected_status": 200,
        "observed_status": 422,
        "durations_ms": {
          "setup": 3625,
          "writer_ready": 1219,
          "write": 219,
          "snapshot": 218,
          "handoff": 4079,
          "read": 203,
          "cleanup": 1578
        },
        "cleanup_failed": [],
        "writer": {
          "reference": "sha256:b73dba34ddbc9b5a9352123f656ff86853108108eb622e1211a3aae29399e184",
          "revision": "source-8a0a7294768fb1dcc2c74f6f8ef3aa5bcc330b00d9ecce509cbc88643e9e8bce"
        },
        "reader": {
          "reference": "sha256:8188e43eedb94704beaabd559be56aadb0f9dc5646e1cd1451466767bbb2e1b7",
          "revision": "source-3355e9d47330a9559cb04982ddaaadfed04b301cf5db72b943b104ad0351df28"
        },
        "assertions": [
          {
            "field": "display",
            "expected": "compact",
            "state": "missing",
            "observed": null,
            "passed": false
          }
        ]
      }
    ],
    "report_version": 1,
    "runner_version": "0.1.0",
    "platform": "linux/amd64",
    "schema_id": "django-session-v1",
    "database_image": {
      "reference": "postgres@sha256:1eff563f6c868b9b433566e9f3cf6e5c79fbd3b95bf70ec7277d376cdbfc50d7",
      "revision": null
    },
    "fixture_digest": "sha256:876410c3944b1df13a91bed87bbb0908ad8b7e7c13c8c4344b460f3f52f7364f",
    "bootstrap_digest": "sha256:e2e90457b5051aa64bd98a1abb02b1b6652116f097f8ebee97122789e02d27e4",
    "manifest_digest": "sha256:fb46bd0d4a43c19331331e3ea30c95585ed74380688df21a3664497786a9ceb0",
    "inputs_file": "inputs-fb46bd0d4a43c19331331e3ea30c95585ed74380688df21a3664497786a9ceb0.json",
    "replay_command": "revenant replay --report django-affected.json",
    "replay_of": null
  },
  "django-fixed": {
    "run_id": "67415654e35c408a9c0a82a3c30e0f57",
    "scenario": "django-fixed",
    "verdict": "passed",
    "started_at": "2026-11-27T06:14:17.567816+00:00",
    "finished_at": "2026-11-27T06:15:05.758503+00:00",
    "duration_ms": 48187,
    "error": null,
    "complete": true,
    "resolved_images": {
      "postgres@sha256:1eff563f6c868b9b433566e9f3cf6e5c79fbd3b95bf70ec7277d376cdbfc50d7": "sha256:1eff563f6c868b9b433566e9f3cf6e5c79fbd3b95bf70ec7277d376cdbfc50d7",
      "python@sha256:5be5aaecb962a41567bc8041f1e9e3432cb085b037fe057f9a562630b2e4b370": "sha256:5be5aaecb962a41567bc8041f1e9e3432cb085b037fe057f9a562630b2e4b370",
      "sha256:8188e43eedb94704beaabd559be56aadb0f9dc5646e1cd1451466767bbb2e1b7": "sha256:8188e43eedb94704beaabd559be56aadb0f9dc5646e1cd1451466767bbb2e1b7",
      "sha256:2aff7c88a07c0b73e814517ba17206c545014a73cf31ea4c036aea51c6889305": "sha256:2aff7c88a07c0b73e814517ba17206c545014a73cf31ea4c036aea51c6889305"
    },
    "cases": [
      {
        "name": "baseline_control",
        "status": "passed",
        "phase": "read",
        "code": null,
        "detail": null,
        "record_ref": "record-1",
        "stored": {
          "id": "record-1"
        },
        "expected_status": 200,
        "observed_status": 200,
        "durations_ms": {
          "setup": 3781,
          "writer_ready": 1766,
          "write": 234,
          "snapshot": 203,
          "handoff": 4063,
          "read": 234,
          "cleanup": 1672
        },
        "cleanup_failed": [],
        "writer": {
          "reference": "sha256:8188e43eedb94704beaabd559be56aadb0f9dc5646e1cd1451466767bbb2e1b7",
          "revision": "source-3355e9d47330a9559cb04982ddaaadfed04b301cf5db72b943b104ad0351df28"
        },
        "reader": {
          "reference": "sha256:8188e43eedb94704beaabd559be56aadb0f9dc5646e1cd1451466767bbb2e1b7",
          "revision": "source-3355e9d47330a9559cb04982ddaaadfed04b301cf5db72b943b104ad0351df28"
        },
        "assertions": [
          {
            "field": "display",
            "expected": "compact",
            "state": "scalar",
            "observed": "compact",
            "passed": true
          }
        ]
      },
      {
        "name": "candidate_control",
        "status": "passed",
        "phase": "read",
        "code": null,
        "detail": null,
        "record_ref": "record-1",
        "stored": {
          "id": "record-1"
        },
        "expected_status": 200,
        "observed_status": 200,
        "durations_ms": {
          "setup": 3766,
          "writer_ready": 1609,
          "write": 250,
          "snapshot": 188,
          "handoff": 4156,
          "read": 250,
          "cleanup": 1750
        },
        "cleanup_failed": [],
        "writer": {
          "reference": "sha256:2aff7c88a07c0b73e814517ba17206c545014a73cf31ea4c036aea51c6889305",
          "revision": "source-33fc19daea40f7a99a0a27549cf424c9862a6f92dd4d134a77ed8c96374d11f3"
        },
        "reader": {
          "reference": "sha256:2aff7c88a07c0b73e814517ba17206c545014a73cf31ea4c036aea51c6889305",
          "revision": "source-33fc19daea40f7a99a0a27549cf424c9862a6f92dd4d134a77ed8c96374d11f3"
        },
        "assertions": [
          {
            "field": "display",
            "expected": "compact",
            "state": "scalar",
            "observed": "compact",
            "passed": true
          }
        ]
      },
      {
        "name": "upgrade",
        "status": "passed",
        "phase": "read",
        "code": null,
        "detail": null,
        "record_ref": "record-1",
        "stored": {
          "id": "record-1"
        },
        "expected_status": 200,
        "observed_status": 200,
        "durations_ms": {
          "setup": 3781,
          "writer_ready": 1453,
          "write": 250,
          "snapshot": 235,
          "handoff": 3953,
          "read": 250,
          "cleanup": 1656
        },
        "cleanup_failed": [],
        "writer": {
          "reference": "sha256:8188e43eedb94704beaabd559be56aadb0f9dc5646e1cd1451466767bbb2e1b7",
          "revision": "source-3355e9d47330a9559cb04982ddaaadfed04b301cf5db72b943b104ad0351df28"
        },
        "reader": {
          "reference": "sha256:2aff7c88a07c0b73e814517ba17206c545014a73cf31ea4c036aea51c6889305",
          "revision": "source-33fc19daea40f7a99a0a27549cf424c9862a6f92dd4d134a77ed8c96374d11f3"
        },
        "assertions": [
          {
            "field": "display",
            "expected": "compact",
            "state": "scalar",
            "observed": "compact",
            "passed": true
          }
        ]
      },
      {
        "name": "rollback",
        "status": "passed",
        "phase": "read",
        "code": null,
        "detail": null,
        "record_ref": "record-1",
        "stored": {
          "id": "record-1"
        },
        "expected_status": 200,
        "observed_status": 200,
        "durations_ms": {
          "setup": 3844,
          "writer_ready": 1500,
          "write": 297,
          "snapshot": 250,
          "handoff": 4234,
          "read": 234,
          "cleanup": 1750
        },
        "cleanup_failed": [],
        "writer": {
          "reference": "sha256:2aff7c88a07c0b73e814517ba17206c545014a73cf31ea4c036aea51c6889305",
          "revision": "source-33fc19daea40f7a99a0a27549cf424c9862a6f92dd4d134a77ed8c96374d11f3"
        },
        "reader": {
          "reference": "sha256:8188e43eedb94704beaabd559be56aadb0f9dc5646e1cd1451466767bbb2e1b7",
          "revision": "source-3355e9d47330a9559cb04982ddaaadfed04b301cf5db72b943b104ad0351df28"
        },
        "assertions": [
          {
            "field": "display",
            "expected": "compact",
            "state": "scalar",
            "observed": "compact",
            "passed": true
          }
        ]
      }
    ],
    "report_version": 1,
    "runner_version": "0.1.0",
    "platform": "linux/amd64",
    "schema_id": "django-session-v1",
    "database_image": {
      "reference": "postgres@sha256:1eff563f6c868b9b433566e9f3cf6e5c79fbd3b95bf70ec7277d376cdbfc50d7",
      "revision": null
    },
    "fixture_digest": "sha256:876410c3944b1df13a91bed87bbb0908ad8b7e7c13c8c4344b460f3f52f7364f",
    "bootstrap_digest": "sha256:e2e90457b5051aa64bd98a1abb02b1b6652116f097f8ebee97122789e02d27e4",
    "manifest_digest": "sha256:1ca6d57315f0ab4b8d4b836ca77af91b5f9fedcdca35d793721c2e56d7c10497",
    "inputs_file": "inputs-1ca6d57315f0ab4b8d4b836ca77af91b5f9fedcdca35d793721c2e56d7c10497.json",
    "replay_command": "revenant replay --report django-fixed.json",
    "replay_of": null
  }
};
