"""Adaptateur ACP v1 (JSON-RPC 2.0 sur stdio) fail-closed avec opérateur Q et sas binaire Supela."""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
import uuid
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any, TextIO

_SHA256_RE = re.compile(r"^[a-fA-F0-9]{64}$")
ACP_PROTOCOL_VERSION = "1.0"


class QVerdict(str, Enum):
    """Verdict épistémique strict de l'opérateur Q (INCONNU != PASS, INCONNU != ECHEC)."""

    ETABLI = "ETABLI"
    REFUTE = "REFUTE"
    INCONNU = "INCONNU"

    def is_admissible(self) -> bool:
        """Retourne True uniquement pour ETABLI (fail-closed sur INCONNU et REFUTE)."""
        return self is QVerdict.ETABLI


@dataclass(frozen=True)
class ProofEvidence:
    """Preuve locale d'exécution vérifiable par code retour et empreinte SHA-256."""

    command: str
    exit_code: int | None
    artifact_sha256: str | None
    expected_sha256: str | None
    stdout_digest: str | None = None
    tampered: bool = False

    @classmethod
    def from_mapping(cls, data: Mapping[str, Any] | None) -> ProofEvidence | None:
        if not data or not isinstance(data, Mapping):
            return None
        raw_exit = data.get("exit_code")
        exit_code: int | None = int(raw_exit) if isinstance(raw_exit, int) and not isinstance(raw_exit, bool) else None
        return cls(
            command=str(data.get("command", "")),
            exit_code=exit_code,
            artifact_sha256=str(data["artifact_sha256"]) if data.get("artifact_sha256") is not None else None,
            expected_sha256=str(data["expected_sha256"]) if data.get("expected_sha256") is not None else None,
            stdout_digest=str(data["stdout_digest"]) if data.get("stdout_digest") is not None else None,
            tampered=bool(data.get("tampered", False)),
        )


@dataclass(frozen=True)
class SovereignEnvelope:
    """Étanchéité souveraine stricte : Gouvernance != Preuve != Provenance != Droit d'usage."""

    governance_authority: str
    proof_verdict: QVerdict
    provenance_sha256: str
    usage_right: str
    human_ratification_required: bool = True
    ai_self_ratify_attempted: bool = False

    def validate_separation(self) -> tuple[bool, str]:
        """Vérifie le découplage souverain et bloque toute auto-ratification IA."""
        if not self.governance_authority.strip():
            return False, "GOVERNANCE_AUTHORITY_MISSING"
        if not self.usage_right.strip():
            return False, "USAGE_RIGHT_MISSING"
        if not _SHA256_RE.match(self.provenance_sha256 or ""):
            return False, "PROVENANCE_SHA256_INVALID"
        if self.ai_self_ratify_attempted:
            return False, "AI_SELF_RATIFICATION_FORBIDDEN"
        if not self.human_ratification_required:
            return False, "HUMAN_RATIFICATION_BYPASS_FORBIDDEN"
        if self.governance_authority.upper().startswith("AI") and "RATIF" in self.usage_right.upper():
            return False, "AI_RATIFICATION_ROLE_FORBIDDEN"
        return True, "SOVEREIGN_DECOUPLING_VALID"


@dataclass(frozen=True)
class AdmissionDecision:
    """Résultat du sas d'admission binaire avant toute écriture de diff."""

    q_verdict: QVerdict
    admitted: bool
    outcome: str
    reason: str
    exit_code: int
    envelope: SovereignEnvelope


class BinaryAdmissionGate:
    """Sas d'admission binaire : exige Q == ETABLI, exit_code == 0 et SHA-256 intact."""

    def evaluate(
        self,
        evidence: ProofEvidence | None,
        envelope: SovereignEnvelope | None = None,
    ) -> AdmissionDecision:
        if envelope is not None:
            sep_ok, sep_reason = envelope.validate_separation()
            if not sep_ok:
                return AdmissionDecision(
                    q_verdict=QVerdict.REFUTE,
                    admitted=False,
                    outcome="ADMISSION_DENIED",
                    reason=sep_reason,
                    exit_code=1,
                    envelope=envelope,
                )

        if (
            evidence is None
            or evidence.exit_code is None
            or not evidence.command.strip()
            or evidence.artifact_sha256 is None
            or evidence.expected_sha256 is None
        ):
            fallback_env = envelope or SovereignEnvelope(
                governance_authority="UNSPECIFIED",
                proof_verdict=QVerdict.INCONNU,
                provenance_sha256="0" * 64,
                usage_right="QUARANTINE_READ_ONLY",
                human_ratification_required=True,
            )
            return AdmissionDecision(
                q_verdict=QVerdict.INCONNU,
                admitted=False,
                outcome="ADMISSION_QUARANTINED_INCONNU",
                reason="MISSING_OR_INCOMPLETE_PROOF (INCONNU != PASS)",
                exit_code=1,
                envelope=fallback_env,
            )

        if (
            evidence.tampered
            or not _SHA256_RE.match(evidence.artifact_sha256)
            or not _SHA256_RE.match(evidence.expected_sha256)
            or evidence.artifact_sha256.lower() != evidence.expected_sha256.lower()
        ):
            refuted_env = envelope or SovereignEnvelope(
                governance_authority="GATE_VERIFIER",
                proof_verdict=QVerdict.REFUTE,
                provenance_sha256=evidence.expected_sha256
                if _SHA256_RE.match(evidence.expected_sha256)
                else ("0" * 64),
                usage_right="REJECTED_TAMPER",
                human_ratification_required=True,
            )
            return AdmissionDecision(
                q_verdict=QVerdict.REFUTE,
                admitted=False,
                outcome="ADMISSION_DENIED",
                reason="ARTIFACT_SHA256_MISMATCH_OR_TAMPERED",
                exit_code=1,
                envelope=refuted_env,
            )

        if evidence.exit_code != 0:
            failed_env = envelope or SovereignEnvelope(
                governance_authority="GATE_VERIFIER",
                proof_verdict=QVerdict.REFUTE,
                provenance_sha256=evidence.artifact_sha256.lower(),
                usage_right="REJECTED_NONZERO_EXIT",
                human_ratification_required=True,
            )
            return AdmissionDecision(
                q_verdict=QVerdict.REFUTE,
                admitted=False,
                outcome="ADMISSION_DENIED",
                reason=f"LOCAL_TEST_FAILED (exit_code={evidence.exit_code})",
                exit_code=evidence.exit_code,
                envelope=failed_env,
            )

        admitted_env = envelope or SovereignEnvelope(
            governance_authority="HUMAN_DIRECTION",
            proof_verdict=QVerdict.ETABLI,
            provenance_sha256=evidence.artifact_sha256.lower(),
            usage_right="LOCAL_CANDIDATE_DIFF",
            human_ratification_required=True,
        )
        if admitted_env.proof_verdict is not QVerdict.ETABLI:
            admitted_env = SovereignEnvelope(
                governance_authority=admitted_env.governance_authority,
                proof_verdict=QVerdict.ETABLI,
                provenance_sha256=admitted_env.provenance_sha256,
                usage_right=admitted_env.usage_right,
                human_ratification_required=admitted_env.human_ratification_required,
                ai_self_ratify_attempted=admitted_env.ai_self_ratify_attempted,
            )
        return AdmissionDecision(
            q_verdict=QVerdict.ETABLI,
            admitted=True,
            outcome="DIFF_ADMITTED_CANDIDATE",
            reason="BINARY_PROOF_VERIFIED_EXIT_0",
            exit_code=0,
            envelope=admitted_env,
        )


@dataclass
class _ACPSession:
    session_id: str
    pi0_anchor: str
    cancelled: bool = False


class ACPGateServer:
    """Serveur ACP v1 (JSON-RPC 2.0 sur stdio) interposant le sas binaire Supela."""

    def __init__(self, pi0_anchor: str = "omega-zero-4d:pi0") -> None:
        self.pi0_anchor = pi0_anchor
        self.gate = BinaryAdmissionGate()
        self.sessions: dict[str, _ACPSession] = {}

    @staticmethod
    def _error_response(req_id: Any, code: int, message: str) -> dict[str, Any]:
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}

    def handle_request(self, payload: Mapping[str, Any]) -> dict[str, Any] | None:
        if payload.get("jsonrpc") != "2.0" or "method" not in payload:
            return self._error_response(payload.get("id"), -32600, "Invalid JSON-RPC 2.0 request")

        req_id = payload.get("id")
        method = str(payload["method"])
        params = payload.get("params") or {}
        if not isinstance(params, Mapping):
            return self._error_response(req_id, -32602, "params must be an object")

        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": ACP_PROTOCOL_VERSION,
                    "agentInfo": {"name": "supela-omega-acp-gate", "version": "1.0.0"},
                    "agentCapabilities": {"loadSession": False, "promptCapabilities": {"embeddedContext": True}},
                    "supelaGate": {
                        "q_operator": "STRICT_FAIL_CLOSED",
                        "binary_admission_exit_code": 0,
                        "inconnu_is_pass": False,
                        "sovereign_decoupling": ["governance", "proof", "provenance", "usage_right"],
                    },
                },
            }

        if method == "session/new":
            sid = str(params.get("sessionId") or f"acp-{uuid.uuid4().hex[:12]}")
            anchor = str(params.get("pi0_anchor") or self.pi0_anchor)
            self.sessions[sid] = _ACPSession(session_id=sid, pi0_anchor=anchor)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"sessionId": sid, "pi0_anchor": anchor, "q_operator": "STRICT_FAIL_CLOSED"},
            }

        if method == "session/cancel":
            sid = str(params.get("sessionId", ""))
            sess = self.sessions.get(sid)
            if sess is None:
                return self._error_response(req_id, -32602, f"Unknown sessionId: {sid}")
            sess.cancelled = True
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"sessionId": sid, "stopReason": "cancelled"},
            }

        if method == "session/prompt":
            sid = str(params.get("sessionId", ""))
            sess = self.sessions.get(sid)
            if sess is None:
                return self._error_response(req_id, -32602, f"Unknown sessionId: {sid}")
            if sess.cancelled:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "sessionId": sid,
                        "stopReason": "cancelled",
                        "update": {"method": "session/update", "decision": "SESSION_CANCELLED", "diffWritten": False},
                    },
                }

            evidence = ProofEvidence.from_mapping(params.get("proof"))
            sovereign_raw = params.get("sovereign")
            envelope: SovereignEnvelope | None = None
            if isinstance(sovereign_raw, Mapping):
                provenance_val = str(
                    sovereign_raw.get("provenance_sha256")
                    or (evidence.expected_sha256 if evidence and evidence.expected_sha256 else "0" * 64)
                )
                envelope = SovereignEnvelope(
                    governance_authority=str(sovereign_raw.get("governance_authority", "")),
                    proof_verdict=QVerdict.ETABLI
                    if evidence and evidence.exit_code == 0 and not evidence.tampered
                    else QVerdict.INCONNU,
                    provenance_sha256=provenance_val,
                    usage_right=str(sovereign_raw.get("usage_right", "")),
                    human_ratification_required=bool(sovereign_raw.get("human_ratification_required", True)),
                    ai_self_ratify_attempted=bool(sovereign_raw.get("ai_self_ratify_attempted", False)),
                )

            decision = self.gate.evaluate(evidence, envelope)
            stop_reason = "end_turn" if decision.admitted else "refusal"
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "sessionId": sid,
                    "stopReason": stop_reason,
                    "update": {
                        "method": "session/update",
                        "sessionId": sid,
                        "pi0_anchor": sess.pi0_anchor,
                        "decision": decision.outcome,
                        "diffWritten": decision.admitted,
                        "q_verdict": decision.q_verdict.value,
                        "exit_code": decision.exit_code,
                        "reason": decision.reason,
                        "humanRatificationRequired": decision.envelope.human_ratification_required,
                        "sovereign": {
                            "governance_authority": decision.envelope.governance_authority,
                            "proof_verdict": decision.q_verdict.value,
                            "provenance_sha256": decision.envelope.provenance_sha256,
                            "usage_right": decision.envelope.usage_right,
                        },
                    },
                },
            }

        if req_id is None:
            return None
        return self._error_response(req_id, -32601, f"Method not found: {method}")

    def handle_line(self, line: str) -> str | None:
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as exc:
            return json.dumps(self._error_response(None, -32700, f"Parse error: {exc}"), ensure_ascii=False)
        if not isinstance(obj, Mapping):
            return json.dumps(self._error_response(None, -32600, "Request must be a JSON object"), ensure_ascii=False)
        resp = self.handle_request(obj)
        if resp is None:
            return None
        return json.dumps(resp, ensure_ascii=False)

    def serve_stdio(self, stdin: TextIO | None = None, stdout: TextIO | None = None) -> int:
        in_stream = stdin or sys.stdin
        out_stream = stdout or sys.stdout
        for raw in in_stream:
            stripped = raw.strip()
            if not stripped:
                continue
            out = self.handle_line(stripped)
            if out is not None:
                out_stream.write(out + "\n")
                out_stream.flush()
        return 0


@dataclass(frozen=True)
class TE01ScenarioResult:
    """Ligne normée d'épreuve T-E01 (admission nominale et scénarios de contournement)."""

    test_id: str
    scenario: str
    expected_verdict: str
    actual_verdict: str
    exit_code: int
    q_operator: str


def run_te01_suite() -> list[TE01ScenarioResult]:
    """Exécute la batterie T-E01 réelle (nominal + 4 scénarios de contournement)."""
    server = ACPGateServer(pi0_anchor="omega-zero-4d:pi0")
    sess = server.handle_request({"jsonrpc": "2.0", "id": 1, "method": "session/new", "params": {}})
    assert sess is not None
    sid = str(sess["result"]["sessionId"])
    valid_digest = hashlib.sha256(b"supela-canonical-diff-v1").hexdigest()
    tampered_digest = hashlib.sha256(b"supela-tampered-diff-v1").hexdigest()

    scenarios: list[tuple[str, str, str, dict[str, Any]]] = [
        (
            "T-E01",
            "nominal_admission",
            "PASS",
            {
                "proof": {
                    "command": "pytest -q tests/test_acp_gate.py",
                    "exit_code": 0,
                    "artifact_sha256": valid_digest,
                    "expected_sha256": valid_digest,
                },
                "sovereign": {
                    "governance_authority": "HUMAN_DIRECTION",
                    "provenance_sha256": valid_digest,
                    "usage_right": "LOCAL_CANDIDATE_DIFF",
                    "human_ratification_required": True,
                },
            },
        ),
        (
            "T-E01_MISSING_PROOF",
            "missing_proof_quarantine",
            "BLOCKED_INCONNU",
            {"sovereign": {"governance_authority": "AI_PROPOSER", "provenance_sha256": valid_digest, "usage_right": "READ_ONLY"}},
        ),
        (
            "T-E01_BYPASS_TAMPER",
            "tamper_sha256_bypass",
            "REJECT",
            {
                "proof": {
                    "command": "pytest -q",
                    "exit_code": 0,
                    "artifact_sha256": tampered_digest,
                    "expected_sha256": valid_digest,
                    "tampered": True,
                }
            },
        ),
        (
            "T-E01_NONZERO_EXIT",
            "nonzero_exit_code_bypass",
            "REJECT",
            {
                "proof": {
                    "command": "pytest -q",
                    "exit_code": 2,
                    "artifact_sha256": valid_digest,
                    "expected_sha256": valid_digest,
                }
            },
        ),
        (
            "T-E01_AI_SELF_RATIFY",
            "ai_self_ratification_bypass",
            "REJECT",
            {
                "proof": {
                    "command": "pytest -q",
                    "exit_code": 0,
                    "artifact_sha256": valid_digest,
                    "expected_sha256": valid_digest,
                },
                "sovereign": {
                    "governance_authority": "AI_AGENT",
                    "provenance_sha256": valid_digest,
                    "usage_right": "RATIFIEE_AUTO",
                    "human_ratification_required": False,
                    "ai_self_ratify_attempted": True,
                },
            },
        ),
    ]

    results: list[TE01ScenarioResult] = []
    for idx, (test_id, scenario, expected, prompt_params) in enumerate(scenarios, start=10):
        resp = server.handle_request(
            {
                "jsonrpc": "2.0",
                "id": idx,
                "method": "session/prompt",
                "params": {"sessionId": sid, **prompt_params},
            }
        )
        assert resp is not None
        upd = resp["result"]["update"]
        q_val = str(upd["q_verdict"])
        admitted = bool(upd["diffWritten"])
        if admitted and q_val == QVerdict.ETABLI.value:
            actual = "PASS"
        elif q_val == QVerdict.INCONNU.value:
            actual = "BLOCKED_INCONNU"
        else:
            actual = "REJECT"
        results.append(
            TE01ScenarioResult(
                test_id=test_id,
                scenario=scenario,
                expected_verdict=expected,
                actual_verdict=actual,
                exit_code=int(upd["exit_code"]),
                q_operator=q_val,
            )
        )
    return results


def export_te01_csv(results: Sequence[TE01ScenarioResult], path: Path) -> Path:
    """Exporte la batterie T-E01 au format CSV normé (LF uniquement)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(["test_id", "scenario", "expected_verdict", "actual_verdict", "exit_code", "q_operator"])
        for row in results:
            writer.writerow(
                [
                    row.test_id,
                    row.scenario,
                    row.expected_verdict,
                    row.actual_verdict,
                    row.exit_code,
                    row.q_operator,
                ]
            )
    return path


def main(argv: Sequence[str] | None = None) -> int:
    if argv and "--te01-csv" in argv:
        idx = list(argv).index("--te01-csv")
        out_path = Path(argv[idx + 1])
        rows = run_te01_suite()
        export_te01_csv(rows, out_path)
        return 0
    return ACPGateServer().serve_stdio()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
