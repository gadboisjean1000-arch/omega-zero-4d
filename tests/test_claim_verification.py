from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_claim_verification_report_matches_executed_proofs() -> None:
    completed = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "verify_claims.py"), "--check"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode == 0, completed.stdout + completed.stderr
