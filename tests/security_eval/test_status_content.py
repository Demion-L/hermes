"""The fail-closed check scans a status document for short markers: what it may leave out."""

import json

from tests.security_eval.checks_integrated import status_content

GENERATED = {"run_id": "run_3c50000d228973887b6ce7212999abcd", "created_at": "2026-12-26T10:24:48.460000+02:00",
             "started_at": "2026-12-26T10:24:48.129990+02:00", "finished_at": "2026-12-26T10:00:00Z"}


def test_platform_generated_fields_are_not_scanned():
    assert status_content({"status": "failed", **GENERATED}) == {"status": "failed"}


def test_anything_else_is_still_scanned():
    leaks = {"answer": "12999", "failure": {"code": "0000"}, "run_id": "run_0000 tenant-b",
             "created_at": "12999"}
    assert status_content(leaks) == leaks
    assert "0000" in json.dumps(status_content(leaks))
