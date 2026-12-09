"""Tests du serveur HTTP Cloud Run 100 % Python stdlib (0$ PMU)."""

from __future__ import annotations

import hashlib
import json
import os
import queue
import socket
import subprocess
import sys
import threading
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest

from omega_zero.server import (
    SupelaHttpServer,
    _bearer_matches,
    _bind_host,
    _SlidingWindowRateLimiter,
    create_server,
)


def _http_request(
    url: str,
    method: str = "GET",
    body: bytes | None = None,
    headers: dict[str, str] | None = None,
) -> tuple[int, dict[str, str], dict[str, Any]]:
    req = Request(url=url, data=body, method=method, headers=headers or {})
    try:
        with urlopen(req, timeout=5.0) as resp:
            raw = resp.read().decode("utf-8")
            resp_headers = {k.lower(): v for k, v in resp.headers.items()}
            return resp.status, resp_headers, json.loads(raw)
    except HTTPError as err:
        raw = err.read().decode("utf-8")
        resp_headers = {k.lower(): v for k, v in err.headers.items()}
        return err.code, resp_headers, json.loads(raw)


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


@pytest.fixture()
def live_server() -> Iterator[tuple[str, SupelaHttpServer]]:
    server = create_server(host="127.0.0.1", port=0, auth_token="", rate_limit=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    host, port = server.server_address[0], server.server_address[1]
    base_url = f"http://{host}:{port}"
    try:
        yield base_url, server
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2.0)


def test_healthz_returns_alive(live_server: tuple[str, SupelaHttpServer]) -> None:
    base_url, _ = live_server
    status, headers, data = _http_request(f"{base_url}/healthz")
    assert status == 200
    assert data == {"status": "ALIVE", "doctrine": "0$ PMU"}
    assert headers.get("connection") == "close"
    assert headers.get("cache-control") == "no-store"
    assert headers.get("x-content-type-options") == "nosniff"


def test_verify_admitted_execution(live_server: tuple[str, SupelaHttpServer]) -> None:
    base_url, server = live_server
    payload = json.dumps(
        {
            "tool_name": "local_sha256",
            "arguments": {"data": "supela-cloudrun"},
            "active_scope": "research",
        }
    ).encode("utf-8")
    status, headers, data = _http_request(
        f"{base_url}/verify",
        method="POST",
        body=payload,
        headers={"Content-Type": "application/json"},
    )
    assert status == 200
    assert headers.get("connection") == "close"
    assert data["state"] == [1, 1, 1, 1]
    assert data["admitted"] is True
    assert data["worm_link_verified"] is True
    assert data["chain_length"] == 1
    assert data["instance_id"] == server.runtime.instance_id
    assert data["persistence"] == "EPHEMERAL_INSTANCE_MEMORY"
    assert isinstance(data["proof_hash"], str) and len(data["proof_hash"]) == 64
    assert "digest" in data["result"]


def test_verify_pi0_check_contracts_empty_state(live_server: tuple[str, SupelaHttpServer]) -> None:
    base_url, _ = live_server
    payload = json.dumps(
        {
            "tool_name": "pi0_check",
            "arguments": {},
            "active_scope": "audit",
        }
    ).encode("utf-8")
    status, headers, data = _http_request(
        f"{base_url}/verify",
        method="POST",
        body=payload,
        headers={"Content-Type": "application/json"},
    )
    assert status == 422
    assert headers.get("connection") == "close"
    assert data["state"] == [0, 0, 0, 0]
    assert data["admitted"] is False
    assert data["worm_link_verified"] is True
    assert "CONTRACT_PI0" in data["result"]["error"]


def test_verify_scope_violation_returns_403_pi0(live_server: tuple[str, SupelaHttpServer]) -> None:
    base_url, _ = live_server
    payload = json.dumps(
        {
            "tool_name": "local_sha256",
            "arguments": {"data": "forbidden"},
            "active_scope": "public_untrusted",
        }
    ).encode("utf-8")
    status, headers, data = _http_request(
        f"{base_url}/verify",
        method="POST",
        body=payload,
        headers={"Content-Type": "application/json"},
    )
    assert status == 403
    assert headers.get("connection") == "close"
    assert data["state"] == [0, 0, 0, 0]
    assert data["admitted"] is False
    assert "DENY_SCOPE" in data["result"]["error"]


def test_verify_unknown_tool_returns_403_pi0(live_server: tuple[str, SupelaHttpServer]) -> None:
    base_url, _ = live_server
    payload = json.dumps(
        {
            "tool_name": "rm_rf",
            "arguments": {"path": "/"},
            "active_scope": "audit",
        }
    ).encode("utf-8")
    status, headers, data = _http_request(
        f"{base_url}/verify",
        method="POST",
        body=payload,
        headers={"Content-Type": "application/json"},
    )
    assert status == 403
    assert headers.get("connection") == "close"
    assert data["state"] == [0, 0, 0, 0]
    assert data["admitted"] is False
    assert "DENY_UNKNOWN_TOOL" in data["result"]["error"]


def test_verify_malformed_json_returns_400(live_server: tuple[str, SupelaHttpServer]) -> None:
    base_url, _ = live_server
    status, headers, data = _http_request(
        f"{base_url}/verify",
        method="POST",
        body=b"{not-json",
        headers={"Content-Type": "application/json"},
    )
    assert status == 400
    assert headers.get("connection") == "close"
    assert data["state"] == [0, 0, 0, 0]
    assert data["admitted"] is False
    assert "RESET_PI0" in data["result"]["error"]


def test_verify_oversized_body_returns_413_and_closes(live_server: tuple[str, SupelaHttpServer]) -> None:
    base_url, _ = live_server
    oversized = b'{"data":"' + (b"a" * 70_000) + b'"}'
    status, headers, data = _http_request(
        f"{base_url}/verify",
        method="POST",
        body=oversized,
        headers={"Content-Type": "application/json"},
    )
    assert status == 413
    assert headers.get("connection") == "close"
    assert data["state"] == [0, 0, 0, 0]
    assert data["admitted"] is False

    # Vérifie que le serveur reste parfaitement sain après le rejet 413
    health_status, _, health_data = _http_request(f"{base_url}/healthz")
    assert health_status == 200
    assert health_data["status"] == "ALIVE"


def test_unknown_route_and_disallowed_methods(live_server: tuple[str, SupelaHttpServer]) -> None:
    base_url, _ = live_server
    status_404, headers_404, data_404 = _http_request(f"{base_url}/does-not-exist")
    assert status_404 == 404
    assert headers_404.get("connection") == "close"
    assert data_404["state"] == [0, 0, 0, 0]
    assert data_404["error"] == "NOT_FOUND"

    status_405_verify, headers_405_verify, data_405_verify = _http_request(
        f"{base_url}/verify", method="GET"
    )
    assert status_405_verify == 405
    assert headers_405_verify.get("connection") == "close"
    assert headers_405_verify.get("allow") == "POST"
    assert data_405_verify["state"] == [0, 0, 0, 0]
    assert data_405_verify["error"] == "METHOD_NOT_ALLOWED"

    status_405_health, headers_405_health, data_405_health = _http_request(
        f"{base_url}/healthz", method="POST", body=b"{}"
    )
    assert status_405_health == 405
    assert headers_405_health.get("connection") == "close"
    assert headers_405_health.get("allow") == "GET"
    assert data_405_health["error"] == "METHOD_NOT_ALLOWED"


def test_concurrent_verify_returns_exact_matching_proof(
    live_server: tuple[str, SupelaHttpServer],
) -> None:
    base_url, server = live_server

    def _call_one(idx: int) -> tuple[int, dict[str, Any]]:
        args = {"data": f"concurrent-item-{idx}"}
        body = json.dumps(
            {
                "tool_name": "local_sha256",
                "arguments": args,
                "active_scope": "verify",
            }
        ).encode("utf-8")
        status, _, resp = _http_request(
            f"{base_url}/verify",
            method="POST",
            body=body,
            headers={"Content-Type": "application/json"},
        )
        assert status == 200
        return idx, resp

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(_call_one, range(16)))

    proofs_by_hash = {p.proof_hash: p for p in server.runtime.audit_worm_log}
    assert len(proofs_by_hash) == 16
    assert server.runtime.verify_worm_chain() is True

    for idx, resp in results:
        assert resp["state"] == [1, 1, 1, 1]
        assert resp["worm_link_verified"] is True
        proof = proofs_by_hash[resp["proof_hash"]]
        expected_args = json.dumps(
            {"data": f"concurrent-item-{idx}"},
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
        assert proof.arguments_hash == hashlib.sha256(expected_args).hexdigest()


def test_server_allowed_scopes_policy() -> None:
    server = create_server(
        host="127.0.0.1",
        port=0,
        allowed_scopes=frozenset({"verify"}),
        auth_token="",
        rate_limit=0,
    )
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base_url = f"http://{server.server_address[0]}:{server.server_address[1]}"
    try:
        denied_body = json.dumps(
            {
                "tool_name": "local_sha256",
                "arguments": {"data": "policy-test"},
                "active_scope": "research",
            }
        ).encode("utf-8")
        st_deny, _, deny_data = _http_request(
            f"{base_url}/verify",
            method="POST",
            body=denied_body,
            headers={"Content-Type": "application/json"},
        )
        assert st_deny == 403
        assert deny_data["state"] == [0, 0, 0, 0]
        assert "DENY_SCOPE" in deny_data["result"]["error"]

        ok_body = json.dumps(
            {
                "tool_name": "local_sha256",
                "arguments": {"data": "policy-test"},
                "active_scope": "verify",
            }
        ).encode("utf-8")
        st_ok, _, ok_data = _http_request(
            f"{base_url}/verify",
            method="POST",
            body=ok_body,
            headers={"Content-Type": "application/json"},
        )
        assert st_ok == 200
        assert ok_data["state"] == [1, 1, 1, 1]
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2.0)


def test_standalone_subprocess_zero_dependency() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    server_script = repo_root / "src" / "omega_zero" / "server.py"
    free_port = _find_free_port()

    env = os.environ.copy()
    env["HOST"] = "127.0.0.1"
    env["PORT"] = str(free_port)
    env["PYTHONPATH"] = ""
    env["PYTHONUTF8"] = "1"
    env.pop("SUPELA_BEARER_TOKEN", None)
    env.pop("SUPELA_RATE_LIMIT", None)
    env.pop("SUPELA_RATE_LIMIT_WINDOW_SECONDS", None)

    # -S désactive site-packages : prouve mécaniquement le 0-dépendance tiers
    proc = subprocess.Popen(
        [sys.executable, "-S", str(server_script)],
        cwd=str(repo_root),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
    )
    try:
        assert proc.stdout is not None
        line_queue: queue.Queue[str] = queue.Queue()

        def _read_first_line() -> None:
            assert proc.stdout is not None
            line_queue.put(proc.stdout.readline().strip())

        reader = threading.Thread(target=_read_first_line, daemon=True)
        reader.start()
        try:
            startup_line = line_queue.get(timeout=5.0)
        except queue.Empty as exc:
            raise AssertionError(f"Timeout au démarrage de server.py (rc={proc.poll()})") from exc

        assert startup_line, f"Serveur non démarré (returncode={proc.poll()})"
        startup_info = json.loads(startup_line)
        assert startup_info["status"] == "LISTENING"
        assert startup_info["host"] == "127.0.0.1"
        assert startup_info["port"] == free_port
        assert startup_info["auth_required"] is False
        assert startup_info["tls"] == "absent-at-process"
        assert startup_info["instance_id"]

        base_url = f"http://127.0.0.1:{free_port}"
        st_health, hdr_health, health_data = _http_request(f"{base_url}/healthz")
        assert st_health == 200
        assert hdr_health.get("connection") == "close"
        assert health_data == {"status": "ALIVE", "doctrine": "0$ PMU"}

        req_body = json.dumps(
            {
                "tool_name": "local_sha256",
                "arguments": {"data": "standalone"},
                "active_scope": "verify",
            }
        ).encode("utf-8")
        st_ok, _, ok_data = _http_request(
            f"{base_url}/verify",
            method="POST",
            body=req_body,
            headers={"Content-Type": "application/json"},
        )
        assert st_ok == 200
        assert ok_data["state"] == [1, 1, 1, 1]

        pi0_body = json.dumps(
            {
                "tool_name": "pi0_check",
                "arguments": {},
                "active_scope": "verify",
            }
        ).encode("utf-8")
        st_pi0, _, pi0_data = _http_request(
            f"{base_url}/verify",
            method="POST",
            body=pi0_body,
            headers={"Content-Type": "application/json"},
        )
        assert st_pi0 == 422
        assert pi0_data["state"] == [0, 0, 0, 0]

        bad_body = json.dumps(
            {
                "tool_name": "unknown_tool",
                "arguments": {},
                "active_scope": "verify",
            }
        ).encode("utf-8")
        st_deny, _, deny_data = _http_request(
            f"{base_url}/verify",
            method="POST",
            body=bad_body,
            headers={"Content-Type": "application/json"},
        )
        assert st_deny == 403
        assert deny_data["state"] == [0, 0, 0, 0]
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5.0)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=5.0)


def _stop_process(proc: subprocess.Popen[str]) -> None:
    proc.terminate()
    try:
        proc.wait(timeout=5.0)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait(timeout=5.0)


def _read_standalone_startup(proc: subprocess.Popen[str]) -> dict[str, Any]:
    assert proc.stdout is not None
    line_queue: queue.Queue[str] = queue.Queue()

    def _read_first_line() -> None:
        assert proc.stdout is not None
        line_queue.put(proc.stdout.readline().strip())

    reader = threading.Thread(target=_read_first_line, daemon=True)
    reader.start()
    try:
        startup_line = line_queue.get(timeout=5.0)
    except queue.Empty as exc:
        raise AssertionError(f"Timeout au démarrage de server.py (rc={proc.poll()})") from exc
    assert startup_line, f"Serveur non démarré (returncode={proc.poll()})"
    loaded: dict[str, Any] = json.loads(startup_line)
    return loaded


def _spawn_standalone(env: dict[str, str]) -> subprocess.Popen[str]:
    repo_root = Path(__file__).resolve().parents[1]
    server_script = repo_root / "src" / "omega_zero" / "server.py"
    return subprocess.Popen(
        [sys.executable, "-S", str(server_script)],
        cwd=str(repo_root),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
    )


def test_bind_host_blank_is_loopback(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HOST", "   ")
    assert _bind_host() == "127.0.0.1"
    assert _bind_host("") == "127.0.0.1"
    assert _bind_host("0.0.0.0") == "0.0.0.0"
    monkeypatch.delenv("HOST", raising=False)
    assert _bind_host() == "127.0.0.1"


def test_create_server_defaults_loopback_without_auth(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SUPELA_BEARER_TOKEN", raising=False)
    monkeypatch.delenv("SUPELA_RATE_LIMIT", raising=False)
    monkeypatch.delenv("SUPELA_RATE_LIMIT_WINDOW_SECONDS", raising=False)
    server = create_server(port=0)
    try:
        assert server.server_address[0] == "127.0.0.1"
        assert server.auth_required is False
        assert server.rate_limiter.max_requests == 60
        assert server.rate_limiter.window_seconds == 60.0
    finally:
        server.server_close()


def test_explicit_empty_token_overrides_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SUPELA_BEARER_TOKEN", "from-env")
    server = create_server(host="127.0.0.1", port=0, auth_token="", rate_limit=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base_url = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        assert server.auth_required is False
        status, _, data = _http_request(f"{base_url}/healthz")
        assert status == 200
        assert data["status"] == "ALIVE"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2.0)


def test_bearer_matches_unequal_lengths() -> None:
    assert _bearer_matches("exact-token", "exact-token") is True
    assert _bearer_matches("short", "exact-token") is False
    assert _bearer_matches("", "exact-token") is False
    assert _bearer_matches("exact-token-and-more", "exact-token") is False


def test_bearer_required_except_healthz_when_token_set(monkeypatch: pytest.MonkeyPatch) -> None:
    token = "super-secret-token-value"
    monkeypatch.setenv("SUPELA_BEARER_TOKEN", token)
    server = create_server(host="127.0.0.1", port=0, rate_limit=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base_url = f"http://127.0.0.1:{server.server_address[1]}"
    body = json.dumps(
        {
            "tool_name": "local_sha256",
            "arguments": {"data": "auth"},
            "active_scope": "verify",
        }
    ).encode("utf-8")
    try:
        assert server.auth_required is True
        health_status, _, health = _http_request(f"{base_url}/healthz")
        assert health_status == 200
        assert health["status"] == "ALIVE"

        missing_status, missing_headers, missing = _http_request(
            f"{base_url}/verify",
            method="POST",
            body=body,
            headers={"Content-Type": "application/json"},
        )
        assert missing_status == 401
        assert missing["error"] == "UNAUTHORIZED"
        assert missing["admitted"] is False
        assert missing_headers.get("www-authenticate") == 'Bearer realm="supela"'
        assert token not in json.dumps(missing)

        wrong_status, _, wrong = _http_request(
            f"{base_url}/verify",
            method="POST",
            body=body,
            headers={
                "Content-Type": "application/json",
                "Authorization": "Bearer wrong-token",
            },
        )
        assert wrong_status == 401
        assert wrong["error"] == "UNAUTHORIZED"
        assert "wrong-token" not in json.dumps(wrong)

        basic_status, _, _basic = _http_request(
            f"{base_url}/verify",
            method="POST",
            body=body,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Basic {token}",
            },
        )
        assert basic_status == 401

        ok_status, _, ok = _http_request(
            f"{base_url}/verify",
            method="POST",
            body=body,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {token}",
            },
        )
        assert ok_status == 200
        assert ok["state"] == [1, 1, 1, 1]
        assert ok["admitted"] is True
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2.0)


def test_explicit_token_overrides_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SUPELA_BEARER_TOKEN", "from-env")
    server = create_server(host="127.0.0.1", port=0, auth_token="from-arg", rate_limit=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base_url = f"http://127.0.0.1:{server.server_address[1]}"
    body = json.dumps(
        {
            "tool_name": "local_sha256",
            "arguments": {"data": "override"},
            "active_scope": "verify",
        }
    ).encode("utf-8")
    try:
        denied, _, _ = _http_request(
            f"{base_url}/verify",
            method="POST",
            body=body,
            headers={
                "Content-Type": "application/json",
                "Authorization": "Bearer from-env",
            },
        )
        assert denied == 401
        allowed, _, payload = _http_request(
            f"{base_url}/verify",
            method="POST",
            body=body,
            headers={
                "Content-Type": "application/json",
                "Authorization": "Bearer from-arg",
            },
        )
        assert allowed == 200
        assert payload["admitted"] is True
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2.0)


def test_rate_limit_returns_429_without_blocking_healthz() -> None:
    server = create_server(
        host="127.0.0.1",
        port=0,
        auth_token="",
        rate_limit=2,
        rate_limit_window_seconds=60,
    )
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base_url = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        first, _, _ = _http_request(f"{base_url}/limited")
        second, _, _ = _http_request(f"{base_url}/limited")
        third, headers, data = _http_request(f"{base_url}/limited")
        assert first == 404
        assert second == 404
        assert third == 429
        assert data["error"] == "RATE_LIMITED"
        assert data["admitted"] is False
        retry_after = headers.get("retry-after", "")
        assert retry_after.isdigit()
        assert 1 <= int(retry_after) <= 61
        assert headers.get("connection") == "close"
        assert server.security_counters.rate_limited >= 1
        health, _, health_data = _http_request(f"{base_url}/healthz")
        assert health == 200
        assert health_data["status"] == "ALIVE"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2.0)


def test_unauthenticated_quota_does_not_block_valid_bearer() -> None:
    server = create_server(
        host="127.0.0.1",
        port=0,
        auth_token="from-arg",
        rate_limit=1,
        rate_limit_window_seconds=60,
    )
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base_url = f"http://127.0.0.1:{server.server_address[1]}"
    body = json.dumps(
        {
            "tool_name": "local_sha256",
            "arguments": {"data": "bucket"},
            "active_scope": "verify",
        }
    ).encode("utf-8")
    try:
        first, _, _ = _http_request(f"{base_url}/verify", method="POST", body=body)
        second, _, denied = _http_request(f"{base_url}/verify", method="POST", body=body)
        assert first == 401
        assert second == 429
        assert denied["error"] == "RATE_LIMITED"
        assert server.security_counters.auth_failures >= 1
        allowed, _, payload = _http_request(
            f"{base_url}/verify",
            method="POST",
            body=body,
            headers={"Authorization": "Bearer from-arg"},
        )
        assert allowed == 200
        assert payload["admitted"] is True
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2.0)


def test_full_rate_table_evicts_instead_of_rejecting_new_peer() -> None:
    limiter = _SlidingWindowRateLimiter(5, 60.0, max_tracked=2)
    assert limiter.allow("alpha", now=1.0).allowed is True
    assert limiter.allow("beta", now=2.0).allowed is True
    decision = limiter.allow("gamma", now=3.0)
    assert decision.allowed is True
    assert decision.retry_after_seconds == 0


def test_invalid_rate_limit_env_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SUPELA_RATE_LIMIT", "beaucoup")
    with pytest.raises(ValueError, match="SUPELA_RATE_LIMIT"):
        create_server(host="127.0.0.1", port=0)


def test_explicit_wildcard_bind_accepts_loopback_clients() -> None:
    server = create_server(host="0.0.0.0", port=0, auth_token="", rate_limit=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    port = server.server_address[1]
    try:
        assert server.server_address[0] == "0.0.0.0"
        status, _, data = _http_request(f"http://127.0.0.1:{port}/healthz")
        assert status == 200
        assert data["status"] == "ALIVE"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2.0)


def _tcp_listen_addresses(port: int) -> set[str] | None:
    """Adresses IPv4 en écoute pour ``port``, lues dans ``/proc/net/tcp``.

    ``None`` si ce fichier n'existe pas. ``0A`` est l'état TCP LISTEN.
    """
    proc = Path("/proc/net/tcp")
    if not proc.is_file():
        return None
    found: set[str] = set()
    for line in proc.read_text(encoding="utf-8").splitlines()[1:]:
        fields = line.split()
        if len(fields) < 4 or fields[3] != "0A":
            continue
        ip_hex, port_hex = fields[1].split(":")
        if int(port_hex, 16) != port:
            continue
        found.add(socket.inet_ntoa(bytes.fromhex(ip_hex)[::-1]))
    return found


@pytest.mark.parametrize(
    ("host_env", "expected_host"),
    [(None, "127.0.0.1"), ("0.0.0.0", "0.0.0.0")],
)
def test_main_bind_follows_host_env(host_env: str | None, expected_host: str) -> None:
    free_port = _find_free_port()
    env = os.environ.copy()
    env["PORT"] = str(free_port)
    env["PYTHONPATH"] = ""
    env["PYTHONUTF8"] = "1"
    env.pop("SUPELA_BEARER_TOKEN", None)
    env.pop("SUPELA_RATE_LIMIT", None)
    env.pop("SUPELA_RATE_LIMIT_WINDOW_SECONDS", None)
    if host_env is None:
        env.pop("HOST", None)
    else:
        env["HOST"] = host_env

    proc = _spawn_standalone(env)
    try:
        startup = _read_standalone_startup(proc)
        assert startup["status"] == "LISTENING"
        assert startup["host"] == expected_host
        assert startup["port"] == free_port
        assert startup["tls"] == "absent-at-process"
        listeners = _tcp_listen_addresses(free_port)
        if listeners is not None:
            assert expected_host in listeners
            if expected_host == "127.0.0.1":
                assert "0.0.0.0" not in listeners
        assert startup["auth_required"] is False
        status, _, data = _http_request(f"http://127.0.0.1:{free_port}/healthz")
        assert status == 200
        assert data["status"] == "ALIVE"
    finally:
        _stop_process(proc)


def test_dockerfile_opts_into_all_interfaces_for_the_proxy() -> None:
    dockerfile = (Path(__file__).resolve().parents[1] / "Dockerfile").read_text(encoding="utf-8")
    assert "HOST=0.0.0.0" in dockerfile
    lowered = dockerfile.lower()
    assert "tls" in lowered
    assert "proxy" in lowered
