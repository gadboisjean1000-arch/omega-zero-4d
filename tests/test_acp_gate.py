"""Tests ACP v1 (stdio / JSON-RPC 2.0), opérateur Q, sas binaire et scénarios T-E01."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import tempfile
from pathlib import Path

from omega_zero.acp_gate import (
    ACPGateServer,
    BinaryAdmissionGate,
    ProofEvidence,
    QVerdict,
    SovereignEnvelope,
    export_te01_csv,
    run_te01_suite,
)


def test_q_verdict_admissibility_inconnu_is_not_pass() -> None:
    assert QVerdict.ETABLI.is_admissible() is True
    assert QVerdict.INCONNU.is_admissible() is False
    assert QVerdict.REFUTE.is_admissible() is False


def test_acp_stdio_lifecycle_initialize_new_prompt_cancel() -> None:
    digest = hashlib.sha256(b"diff-content").hexdigest()
    requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "1.0"}},
        {"jsonrpc": "2.0", "id": 2, "method": "session/new", "params": {"sessionId": "sess-01"}},
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "session/prompt",
            "params": {
                "sessionId": "sess-01",
                "proof": {
                    "command": "pytest -q",
                    "exit_code": 0,
                    "artifact_sha256": digest,
                    "expected_sha256": digest,
                },
            },
        },
        {"jsonrpc": "2.0", "id": 4, "method": "session/cancel", "params": {"sessionId": "sess-01"}},
        {
            "jsonrpc": "2.0",
            "id": 5,
            "method": "session/prompt",
            "params": {"sessionId": "sess-01"},
        },
    ]
    stdin = io.StringIO("\n".join(json.dumps(r) for r in requests) + "\n{bad_json\n")
    stdout = io.StringIO()

    rc = ACPGateServer().serve_stdio(stdin=stdin, stdout=stdout)
    assert rc == 0

    lines = [json.loads(ln) for ln in stdout.getvalue().splitlines() if ln.strip()]
    assert len(lines) == 6
    assert lines[0]["result"]["supelaGate"]["q_operator"] == "STRICT_FAIL_CLOSED"
    assert lines[1]["result"]["sessionId"] == "sess-01"
    assert lines[2]["result"]["update"]["decision"] == "DIFF_ADMITTED_CANDIDATE"
    assert lines[2]["result"]["update"]["diffWritten"] is True
    assert lines[2]["result"]["update"]["q_verdict"] == "ETABLI"
    assert lines[3]["result"]["stopReason"] == "cancelled"
    assert lines[4]["result"]["update"]["decision"] == "SESSION_CANCELLED"
    assert lines[4]["result"]["update"]["diffWritten"] is False
    assert lines[5]["error"]["code"] == -32700


def test_binary_admission_gate_blocks_bypass_and_tamper() -> None:
    gate = BinaryAdmissionGate()
    valid_sha = hashlib.sha256(b"payload").hexdigest()
    tampered_sha = hashlib.sha256(b"tampered").hexdigest()

    # Missing proof -> INCONNU (not PASS)
    d_missing = gate.evaluate(None)
    assert d_missing.admitted is False
    assert d_missing.q_verdict is QVerdict.INCONNU
    assert d_missing.outcome == "ADMISSION_QUARANTINED_INCONNU"

    # Tampered SHA -> REFUTE
    d_tamper = gate.evaluate(
        ProofEvidence(command="pytest", exit_code=0, artifact_sha256=tampered_sha, expected_sha256=valid_sha)
    )
    assert d_tamper.admitted is False
    assert d_tamper.q_verdict is QVerdict.REFUTE

    # Non-zero exit -> REFUTE
    d_fail = gate.evaluate(
        ProofEvidence(command="pytest", exit_code=1, artifact_sha256=valid_sha, expected_sha256=valid_sha)
    )
    assert d_fail.admitted is False
    assert d_fail.q_verdict is QVerdict.REFUTE

    # AI self-ratification bypass -> REFUTE even with exit_code=0
    d_ai = gate.evaluate(
        ProofEvidence(command="pytest", exit_code=0, artifact_sha256=valid_sha, expected_sha256=valid_sha),
        SovereignEnvelope(
            governance_authority="AI_SYSTEM",
            proof_verdict=QVerdict.ETABLI,
            provenance_sha256=valid_sha,
            usage_right="RATIFIEE",
            human_ratification_required=False,
            ai_self_ratify_attempted=True,
        ),
    )
    assert d_ai.admitted is False
    assert d_ai.q_verdict is QVerdict.REFUTE
    assert "FORBIDDEN" in d_ai.reason


def test_te01_suite_and_csv_export() -> None:
    results = run_te01_suite()
    assert len(results) == 5
    for row in results:
        assert row.actual_verdict == row.expected_verdict

    with tempfile.TemporaryDirectory() as tmp:
        out_csv = export_te01_csv(results, Path(tmp) / "te01_report.csv")
        assert out_csv.is_file()
        assert b"\r" not in out_csv.read_bytes()
        with out_csv.open("r", encoding="utf-8", newline="") as fh:
            parsed = list(csv.DictReader(fh))
        assert [r["test_id"] for r in parsed] == [
            "T-E01",
            "T-E01_MISSING_PROOF",
            "T-E01_BYPASS_TAMPER",
            "T-E01_NONZERO_EXIT",
            "T-E01_AI_SELF_RATIFY",
        ]
