"""Serveur HTTP 100 % stdlib (0$ PMU) pour un sas local et Cloud Run.

Le processus écoute ``127.0.0.1`` par défaut. ``HOST`` (lu par ``main``) permet
à un conteneur ou à Cloud Run de fixer ``0.0.0.0``. Ce module parle HTTP en
clair : la terminaison TLS est attendue au proxy (Cloud Run ou reverse proxy).

Si ``SUPELA_BEARER_TOKEN`` est non vide, toutes les routes sauf ``GET /healthz``
exigent ``Authorization: Bearer``. ``hmac.compare_digest`` compare des
empreintes de taille fixe. ``GET /healthz`` reste anonyme et hors quota.
"""

from __future__ import annotations

import hashlib
import hmac
import importlib.util
import json
import math
import os
import signal
import sys
import threading
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import ModuleType
from typing import TYPE_CHECKING, Any
from urllib.parse import urlparse

if TYPE_CHECKING:
    from .supela_agent_ready_engine import SupelaAgentRuntime

MAX_BODY_BYTES = 65_536
REQUEST_TIMEOUT_SECONDS = 10.0
DEFAULT_MAX_WORKERS = 32
DEFAULT_BIND_HOST = "127.0.0.1"
DEFAULT_RATE_LIMIT = 60
DEFAULT_RATE_WINDOW_SECONDS = 60.0
_MAX_TRACKED_CLIENTS = 4096


def _load_engine() -> ModuleType:
    """Charge le moteur local sans déclencher __init__.py (zéro dépendance externe)."""
    if __package__:
        from . import supela_agent_ready_engine

        return supela_agent_ready_engine

    module_name = "_supela_agent_ready_engine"
    existing = sys.modules.get(module_name)
    if existing is not None:
        return existing

    engine_path = Path(__file__).with_name("supela_agent_ready_engine.py")
    spec = importlib.util.spec_from_file_location(module_name, engine_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Impossible de charger le moteur Agent Ready : {engine_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


def _reject_json_constant(token: str) -> Any:
    raise ValueError(f"Constante JSON non standard refusée : {token}")


def _bind_host(raw: str | None = None) -> str:
    """Hôte d'écoute. Chaîne vide ou absente : boucle locale."""
    if raw is None:
        raw = os.environ.get("HOST", "")
    return raw.strip() or DEFAULT_BIND_HOST


def _bearer_matches(presented: str, expected: str) -> bool:
    """Compare deux jetons par empreintes de taille fixe.

    ``hmac.compare_digest`` est à temps constant sur ces empreintes. Le temps
    de hachage du jeton présenté suit la longueur choisie par l'appelant. Le
    jeton attendu est toujours haché en entier. Aucune mesure ne prétend
    couvrir d'autres canaux temporels.
    """
    presented_digest = hashlib.sha256(presented.encode("utf-8")).digest()
    expected_digest = hashlib.sha256(expected.encode("utf-8")).digest()
    return hmac.compare_digest(presented_digest, expected_digest)


def _extract_bearer(header: str | None) -> str:
    if header is None:
        return ""
    scheme, separator, credential = header.strip().partition(" ")
    if separator == "" or scheme.lower() != "bearer":
        return ""
    return credential.strip()


def _parse_non_negative_int(raw: str, name: str) -> int:
    try:
        value = int(raw)
    except ValueError as exc:
        raise ValueError(f"{name} doit être un entier >= 0.") from exc
    if value < 0:
        raise ValueError(f"{name} doit être un entier >= 0.")
    return value


def _parse_positive_float(raw: str, name: str) -> float:
    try:
        value = float(raw)
    except ValueError as exc:
        raise ValueError(f"{name} doit être un nombre > 0.") from exc
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} doit être un nombre > 0.")
    return value


def _resolve_auth_token(explicit: str | None) -> str | None:
    """Jeton effectif. ``None`` ou chaîne vide : authentification désactivée.

    Un argument explicite (y compris ``""``) l'emporte sur l'environnement,
    afin que les tests et les appelants ne héritent pas d'un jeton ambiant.
    """
    if explicit is not None:
        token = explicit.strip()
        return token or None
    token = os.environ.get("SUPELA_BEARER_TOKEN", "").strip()
    return token or None


def _resolve_rate_limit(explicit: int | None) -> int:
    if explicit is not None:
        if explicit < 0:
            raise ValueError("rate_limit doit être un entier >= 0.")
        return explicit
    raw = os.environ.get("SUPELA_RATE_LIMIT")
    if raw is None or raw.strip() == "":
        return DEFAULT_RATE_LIMIT
    return _parse_non_negative_int(raw.strip(), "SUPELA_RATE_LIMIT")


def _resolve_rate_window(explicit: float | None) -> float:
    if explicit is not None:
        return _parse_positive_float(str(explicit), "rate_limit_window_seconds")
    raw = os.environ.get("SUPELA_RATE_LIMIT_WINDOW_SECONDS")
    if raw is None or raw.strip() == "":
        return DEFAULT_RATE_WINDOW_SECONDS
    return _parse_positive_float(raw.strip(), "SUPELA_RATE_LIMIT_WINDOW_SECONDS")


class _RateDecision:
    """Résultat d'un passage dans le limiteur. Aucun jeton n'y figure."""

    __slots__ = ("allowed", "retry_after_seconds")

    def __init__(self, allowed: bool, retry_after_seconds: int) -> None:
        self.allowed = allowed
        self.retry_after_seconds = retry_after_seconds


class _SecurityCounters:
    """Compteurs de refus. Ils ne stockent ni jeton ni en-tête Authorization."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.rate_limited = 0
        self.auth_failures = 0

    def record(self, event: str) -> None:
        with self._lock:
            if event == "RATE_LIMITED":
                self.rate_limited += 1
            elif event == "UNAUTHORIZED":
                self.auth_failures += 1


class _SlidingWindowRateLimiter:
    """Compteur en mémoire par clé, non partagé entre processus.

    Une table pleine évince l'entrée la moins récente au lieu de refuser
    tout nouvel interlocuteur.
    """

    def __init__(
        self,
        max_requests: int,
        window_seconds: float,
        *,
        max_tracked: int = _MAX_TRACKED_CLIENTS,
    ) -> None:
        if max_requests < 0:
            raise ValueError("rate_limit doit être un entier >= 0.")
        if not math.isfinite(window_seconds) or window_seconds <= 0:
            raise ValueError("rate_limit_window_seconds doit être > 0.")
        if max_tracked < 1:
            raise ValueError("max_tracked doit être >= 1.")
        self._max_requests = max_requests
        self._window_seconds = window_seconds
        self._max_tracked = max_tracked
        self._hits: dict[str, list[float]] = {}
        self._lock = threading.Lock()

    @property
    def max_requests(self) -> int:
        return self._max_requests

    @property
    def window_seconds(self) -> float:
        return self._window_seconds

    def allow(self, key: str, now: float | None = None) -> _RateDecision:
        if self._max_requests == 0:
            return _RateDecision(True, 0)
        moment = time.monotonic() if now is None else now
        cutoff = moment - self._window_seconds
        with self._lock:
            kept = [stamp for stamp in self._hits.get(key, []) if stamp > cutoff]
            if key not in self._hits:
                self._drop_stale_unlocked(cutoff)
                if len(self._hits) >= self._max_tracked:
                    self._evict_least_recent_unlocked()
            if len(kept) >= self._max_requests:
                self._hits[key] = kept
                oldest = min(kept)
                remaining = (oldest + self._window_seconds) - moment
                retry_after = max(1, math.ceil(remaining))
                return _RateDecision(False, retry_after)
            kept.append(moment)
            self._hits[key] = kept
            return _RateDecision(True, 0)

    def _drop_stale_unlocked(self, cutoff: float) -> None:
        stale = [
            client
            for client, stamps in self._hits.items()
            if not any(stamp > cutoff for stamp in stamps)
        ]
        for client in stale:
            del self._hits[client]

    def _evict_least_recent_unlocked(self) -> None:
        if not self._hits:
            return
        oldest = min(
            self._hits,
            key=lambda client: self._hits[client][-1] if self._hits[client] else float("-inf"),
        )
        del self._hits[oldest]


class SupelaHttpServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True
    runtime: Any
    auth_required: bool
    rate_limiter: _SlidingWindowRateLimiter
    security_counters: _SecurityCounters

    def __init__(
        self,
        server_address: tuple[str, int],
        request_handler_class: type[BaseHTTPRequestHandler],
        *,
        max_workers: int = DEFAULT_MAX_WORKERS,
    ) -> None:
        if max_workers < 1:
            raise ValueError("max_workers doit être >= 1.")
        self._worker_slots = threading.BoundedSemaphore(max_workers)
        super().__init__(server_address, request_handler_class)

    def process_request(self, request: Any, client_address: Any) -> None:
        if not self._worker_slots.acquire(blocking=False):
            self.shutdown_request(request)
            return

        def _worker() -> None:
            try:
                self.process_request_thread(request, client_address)
            finally:
                self._worker_slots.release()

        thread = threading.Thread(target=_worker, daemon=True)
        thread.start()


def _make_handler(
    runtime: Any,
    allowed_scopes: frozenset[str] | None,
    *,
    auth_token: str | None,
    rate_limiter: _SlidingWindowRateLimiter,
    security_counters: _SecurityCounters,
) -> type[BaseHTTPRequestHandler]:
    class SupelaAgentRequestHandler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"
        timeout = REQUEST_TIMEOUT_SECONDS

        def log_message(self, format: str, *args: Any) -> None:
            return

        def _peer_key(self) -> str:
            address = self.client_address
            if isinstance(address, tuple) and len(address) >= 1:
                return str(address[0])
            return "unknown"

        def _authorized(self) -> bool:
            if auth_token is None:
                return True
            presented = _extract_bearer(self.headers.get("Authorization"))
            return _bearer_matches(presented, auth_token)

        def _record_denial(self, event: str) -> None:
            security_counters.record(event)
            # stderr seulement : stdout est le journal de démarrage JSON.
            # Ni le jeton ni l'en-tête Authorization ne sont écrits.
            line = json.dumps(
                {"event": event, "peer": self._peer_key()},
                ensure_ascii=False,
                separators=(",", ":"),
            )
            print(line, file=sys.stderr, flush=True)

        def _guard(self, *, allow_anonymous: bool) -> bool:
            # /healthz ne consomme pas le quota et ne demande pas de jeton.
            if allow_anonymous:
                return True
            bucket = "auth" if self._authorized() else "anon"
            decision = rate_limiter.allow(f"{self._peer_key()}|{bucket}")
            if not decision.allowed:
                self._record_denial("RATE_LIMITED")
                self._send_json(
                    HTTPStatus.TOO_MANY_REQUESTS,
                    {
                        "state": [0, 0, 0, 0],
                        "admitted": False,
                        "error": "RATE_LIMITED",
                        "doctrine": "0$ PMU",
                    },
                    extra_headers={"Retry-After": str(decision.retry_after_seconds)},
                )
                return False
            if bucket == "auth":
                return True
            self._record_denial("UNAUTHORIZED")
            self._send_json(
                HTTPStatus.UNAUTHORIZED,
                {
                    "state": [0, 0, 0, 0],
                    "admitted": False,
                    "error": "UNAUTHORIZED",
                    "doctrine": "0$ PMU",
                },
                extra_headers={"WWW-Authenticate": 'Bearer realm="supela"'},
            )
            return False

        def _send_json(
            self,
            status: HTTPStatus,
            payload: dict[str, Any],
            extra_headers: dict[str, str] | None = None,
        ) -> None:
            raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
            self.close_connection = True
            self.send_response(int(status))
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Connection", "close")
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            if extra_headers:
                for key, value in extra_headers.items():
                    self.send_header(key, value)
            self.end_headers()
            self.wfile.write(raw)

        def _read_json_body(self) -> tuple[dict[str, Any] | None, tuple[HTTPStatus, dict[str, Any]] | None]:
            raw_len = self.headers.get("Content-Length")
            if raw_len is None:
                return None, (
                    HTTPStatus.BAD_REQUEST,
                    {
                        "state": [0, 0, 0, 0],
                        "admitted": False,
                        "result": {"error": "Payload JSON invalide (RESET_PI0)"},
                        "doctrine": "0$ PMU",
                    },
                )
            try:
                content_length = int(raw_len)
            except ValueError:
                return None, (
                    HTTPStatus.BAD_REQUEST,
                    {
                        "state": [0, 0, 0, 0],
                        "admitted": False,
                        "result": {"error": "En-tête Content-Length invalide (RESET_PI0)"},
                        "doctrine": "0$ PMU",
                    },
                )
            if content_length < 0:
                return None, (
                    HTTPStatus.BAD_REQUEST,
                    {
                        "state": [0, 0, 0, 0],
                        "admitted": False,
                        "result": {"error": "En-tête Content-Length négatif (RESET_PI0)"},
                        "doctrine": "0$ PMU",
                    },
                )
            if content_length > MAX_BODY_BYTES:
                return None, (
                    HTTPStatus.REQUEST_ENTITY_TOO_LARGE,
                    {
                        "state": [0, 0, 0, 0],
                        "admitted": False,
                        "result": {"error": "Payload trop volumineux (RESET_PI0)"},
                        "doctrine": "0$ PMU",
                    },
                )

            raw_body = self.rfile.read(content_length) if content_length > 0 else b""
            try:
                decoded = raw_body.decode("utf-8")
                parsed = json.loads(decoded, parse_constant=_reject_json_constant)
            except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
                return None, (
                    HTTPStatus.BAD_REQUEST,
                    {
                        "state": [0, 0, 0, 0],
                        "admitted": False,
                        "result": {"error": "Payload JSON invalide (RESET_PI0)"},
                        "doctrine": "0$ PMU",
                    },
                )
            if not isinstance(parsed, dict):
                return None, (
                    HTTPStatus.BAD_REQUEST,
                    {
                        "state": [0, 0, 0, 0],
                        "admitted": False,
                        "result": {"error": "Payload JSON invalide (RESET_PI0)"},
                        "doctrine": "0$ PMU",
                    },
                )
            return parsed, None

        def _handle_verify(self) -> None:
            payload, error_response = self._read_json_body()
            if error_response is not None or payload is None:
                assert error_response is not None
                self._send_json(error_response[0], error_response[1])
                return

            tool_name = payload.get("tool_name", "")
            arguments = payload.get("arguments", {})
            active_scope = payload.get("active_scope", "")

            if allowed_scopes is not None and (
                not isinstance(active_scope, str) or active_scope not in allowed_scopes
            ):
                self._send_json(
                    HTTPStatus.FORBIDDEN,
                    {
                        "state": [0, 0, 0, 0],
                        "admitted": False,
                        "result": {
                            "error": f"Périmètre '{active_scope}' refusé par la politique serveur (DENY_SCOPE)"
                        },
                        "instance_id": runtime.instance_id,
                        "persistence": "EPHEMERAL_INSTANCE_MEMORY",
                        "doctrine": "0$ PMU",
                    },
                )
                return

            receipt = runtime.execute_agent_call_with_proof(tool_name, arguments, active_scope)
            admitted = receipt.state == (1, 1, 1, 1)
            if admitted:
                status = HTTPStatus.OK
            else:
                error_msg = str(receipt.result.get("error", ""))
                if "DENY_INVALID_ARGS" in error_msg:
                    status = HTTPStatus.BAD_REQUEST
                elif "DENY_UNKNOWN_TOOL" in error_msg or "DENY_SCOPE" in error_msg:
                    status = HTTPStatus.FORBIDDEN
                elif "CONTRACT_PI0" in error_msg:
                    status = HTTPStatus.UNPROCESSABLE_ENTITY
                else:
                    status = HTTPStatus.INTERNAL_SERVER_ERROR

            self._send_json(
                status,
                {
                    "state": list(receipt.state),
                    "admitted": admitted,
                    "result": receipt.result,
                    "proof_hash": receipt.proof.proof_hash,
                    "prev_proof_hash": receipt.proof.prev_proof_hash,
                    "worm_link_verified": receipt.worm_link_verified,
                    "chain_length": receipt.chain_length,
                    "instance_id": runtime.instance_id,
                    "persistence": "EPHEMERAL_INSTANCE_MEMORY",
                    "doctrine": "0$ PMU",
                },
            )

        def _method_not_allowed(self, allow: str) -> None:
            self._send_json(
                HTTPStatus.METHOD_NOT_ALLOWED,
                {
                    "state": [0, 0, 0, 0],
                    "admitted": False,
                    "error": "METHOD_NOT_ALLOWED",
                    "doctrine": "0$ PMU",
                },
                extra_headers={"Allow": allow},
            )

        def _not_found(self) -> None:
            self._send_json(
                HTTPStatus.NOT_FOUND,
                {
                    "state": [0, 0, 0, 0],
                    "admitted": False,
                    "error": "NOT_FOUND",
                    "doctrine": "0$ PMU",
                },
            )

        def do_GET(self) -> None:
            path = urlparse(self.path).path
            if path == "/healthz":
                if not self._guard(allow_anonymous=True):
                    return
                self._send_json(HTTPStatus.OK, {"status": "ALIVE", "doctrine": "0$ PMU"})
                return
            if not self._guard(allow_anonymous=False):
                return
            if path == "/verify":
                self._method_not_allowed("POST")
                return
            self._not_found()

        def do_POST(self) -> None:
            if not self._guard(allow_anonymous=False):
                return
            path = urlparse(self.path).path
            if path == "/verify":
                self._handle_verify()
                return
            if path == "/healthz":
                self._method_not_allowed("GET")
                return
            self._not_found()

        def _handle_disallowed_method(self) -> None:
            if not self._guard(allow_anonymous=False):
                return
            path = urlparse(self.path).path
            if path == "/healthz":
                self._method_not_allowed("GET")
                return
            if path == "/verify":
                self._method_not_allowed("POST")
                return
            self._not_found()

        def do_PUT(self) -> None:
            self._handle_disallowed_method()

        def do_DELETE(self) -> None:
            self._handle_disallowed_method()

        def do_PATCH(self) -> None:
            self._handle_disallowed_method()

        def do_OPTIONS(self) -> None:
            self._handle_disallowed_method()

    return SupelaAgentRequestHandler


def create_server(
    host: str = DEFAULT_BIND_HOST,
    port: int = 8080,
    runtime: SupelaAgentRuntime | None = None,
    *,
    allowed_scopes: frozenset[str] | None = None,
    max_workers: int = DEFAULT_MAX_WORKERS,
    auth_token: str | None = None,
    rate_limit: int | None = None,
    rate_limit_window_seconds: float | None = None,
) -> SupelaHttpServer:
    """Instancie le serveur HTTP stdlib.

    ``host`` vaut ``127.0.0.1`` sauf argument explicite. ``main`` lit ``HOST``.
    Le TLS n'est pas terminé dans ce processus.
    """
    resolved_token = _resolve_auth_token(auth_token)
    limiter = _SlidingWindowRateLimiter(
        _resolve_rate_limit(rate_limit),
        _resolve_rate_window(rate_limit_window_seconds),
    )
    counters = _SecurityCounters()

    if runtime is None:
        engine = _load_engine()
        active_runtime: Any = engine.build_default_runtime()
    else:
        active_runtime = runtime

    resolved_scopes = allowed_scopes
    if resolved_scopes is None:
        raw_scopes = os.environ.get("SUPELA_ALLOWED_SCOPES", "")
        parsed = frozenset(s.strip() for s in raw_scopes.split(",") if s.strip())
        resolved_scopes = parsed if parsed else None

    server = SupelaHttpServer(
        (host, port),
        _make_handler(
            active_runtime,
            resolved_scopes,
            auth_token=resolved_token,
            rate_limiter=limiter,
            security_counters=counters,
        ),
        max_workers=max_workers,
    )
    server.runtime = active_runtime
    server.auth_required = resolved_token is not None
    server.rate_limiter = limiter
    server.security_counters = counters
    return server


def main() -> int:
    host = _bind_host()
    port = int(os.environ.get("PORT", "8080"))
    server = create_server(host=host, port=port)
    bound_port = server.server_address[1]

    def _request_shutdown(_signum: int, _frame: Any) -> None:
        threading.Thread(target=server.shutdown, daemon=True).start()

    if threading.current_thread() is threading.main_thread():
        for sig_name in ("SIGINT", "SIGTERM"):
            sig = getattr(signal, sig_name, None)
            if sig is not None:
                signal.signal(sig, _request_shutdown)

    print(
        json.dumps(
            {
                "status": "LISTENING",
                "host": host,
                "port": bound_port,
                "auth_required": server.auth_required,
                "tls": "absent-at-process",
                "instance_id": server.runtime.instance_id,
                "doctrine": "0$ PMU",
            },
            ensure_ascii=False,
        ),
        flush=True,
    )
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
