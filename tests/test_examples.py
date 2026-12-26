"""Run every example against a local mock that validates requests with HotAPI's live OpenAPI schema.

No API key and no credits are used. Set HOTAPI_OPENAPI to a local file to run offline.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import socket
import sqlite3
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
PY, TS = ROOT / "python", ROOT / "typescript"
SECRET = "whsec_test"
VIDEO = b"fake-mp4"


@pytest.fixture(scope="session")
def spec() -> dict:
    if local := os.environ.get("HOTAPI_OPENAPI"):
        return json.loads(Path(local).read_text(encoding="utf-8"))
    request = urllib.request.Request(
        "https://api.hotapi.ai/docs/json", headers={"User-Agent": "hotapi-examples-ci"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


@pytest.fixture
def api(spec):
    """Mock API. Records submissions and rejects any body the schema rejects."""
    posts: list[dict] = []
    final_status = {"value": "succeeded"}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args) -> None:
            pass

        def send(self, status: int, body: bytes, content_type: str = "application/json") -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def task(self, status: str) -> bytes:
            task = {
                "id": "task_test1",
                "object": "task",
                "status": status,
                "model": "test",
                "task_kind": "video.generate",
                "estimated_credits_cost": 1,
                "created_at": 1,
            }
            if status == "succeeded":
                host = self.headers["Host"]
                task["output"] = {"assets": [{"type": "video", "url": f"http://{host}/video.mp4"}]}
            if status == "failed":
                task["error"] = {"type": "api_error", "code": "x", "message": "mock failure"}
            return json.dumps(task).encode()

        def do_GET(self) -> None:
            if self.path == "/video.mp4":
                self.send(200, VIDEO, "video/mp4")
            else:
                self.send(200, self.task(final_status["value"]))

        def do_POST(self) -> None:
            raw = self.rfile.read(int(self.headers["Content-Length"]))
            path, _, query = self.path.partition("?")
            if path == "/v1/uploads":
                body = {
                    "url": "https://uploads.example.com/ref.png",
                    "expires_at": int(time.time()) + 86400,
                    "content_type": "image/png",
                    "size": len(raw),
                }
                return self.send(200, json.dumps(body).encode())
            payload = json.loads(raw)
            operation = spec["paths"].get(path, {}).get("post")
            if operation is None:
                errors = [f"unknown endpoint {path}"]
            else:
                schema = operation["requestBody"]["content"]["application/json"]["schema"]
                validator = Draft202012Validator({**schema, "components": spec.get("components", {})})
                errors = [error.message for error in validator.iter_errors(payload)]
            posts.append(
                {
                    "path": path,
                    "query": query,
                    "payload": payload,
                    "errors": errors,
                    "key": self.headers.get("Idempotency-Key"),
                }
            )
            if errors:
                error = {"type": "invalid_request_error", "code": "invalid", "message": errors[0]}
                return self.send(400, json.dumps({"error": error}).encode())
            self.send(202, self.task("queued"))

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    server.posts, server.final_status = posts, final_status
    server.url = f"http://127.0.0.1:{server.server_port}"
    yield server
    server.shutdown()
    server.server_close()


def run(script: Path, args: list[str], api, cwd: Path, **env: str) -> subprocess.CompletedProcess:
    runtime = sys.executable if script.suffix == ".py" else "node"
    return subprocess.run(
        [runtime, str(script), *args],
        cwd=cwd,
        env={**os.environ, "HOTAPI_API_KEY": "hk_test", "HOTAPI_BASE_URL": api.url, **env},
        capture_output=True,
        text=True,
        timeout=60,
    )


GENERATE = [
    (PY / "seedance_2_6_text_to_video.py", "/v1/seedance-2.6-spicy/text-to-video", [], ".mp4"),
    (PY / "seedance_2_6_flash_text_to_video.py", "/v1/seedance-2.6-flash-spicy/text-to-video", [], ".mp4"),
    (PY / "seedance_2_5_text_to_video.py", "/v1/seedance-2.5-spicy/text-to-video", [], ".mp4"),
    (PY / "seedance_2_5_reference_to_video.py", "/v1/seedance-2.5-spicy/reference-to-video", ["ref.png", "https://example.com/b.png"], ".mp4"),
    (PY / "wan_3_0_text_to_video.py", "/v1/w3.0-spicy/text-to-video", [], ".mp4"),
    (PY / "happywan_unrestricted_text_to_video.py", "/v1/happywan-unrestricted-spicy/text-to-video", [], ".mp4"),
    (PY / "minimax_h3_recast.py", "/v1/minimax-h3-recast-spicy", ["https://example.com/v.mp4", "ref.png"], ".mp4"),
    (PY / "seedream_5_5_text_to_image.py", "/v1/seedream-5.5-spicy/text-to-image", [], ".png"),
    (PY / "qwen_image_3_0_text_to_image.py", "/v1/qwen-image-3.0-spicy/text-to-image", [], ".png"),
    (PY / "flashvsr_upscale.py", "/v1/flashvsr-spicy", ["https://example.com/v.mp4"], ".mp4"),
    (TS / "seedance-2-6-text-to-video.ts", "/v1/seedance-2.6-spicy/text-to-video", [], ".mp4"),
    (TS / "seedance-2-6-flash-text-to-video.ts", "/v1/seedance-2.6-flash-spicy/text-to-video", [], ".mp4"),
    (TS / "seedance-2-5-text-to-video.ts", "/v1/seedance-2.5-spicy/text-to-video", [], ".mp4"),
    (TS / "seedance-2-5-reference-to-video.ts", "/v1/seedance-2.5-spicy/reference-to-video", ["ref.png", "https://example.com/b.png"], ".mp4"),
    (TS / "wan-3-0-text-to-video.ts", "/v1/w3.0-spicy/text-to-video", [], ".mp4"),
    (TS / "happywan-unrestricted-text-to-video.ts", "/v1/happywan-unrestricted-spicy/text-to-video", [], ".mp4"),
    (TS / "minimax-h3-recast.ts", "/v1/minimax-h3-recast-spicy", ["https://example.com/v.mp4", "ref.png"], ".mp4"),
    (TS / "seedream-5-5-text-to-image.ts", "/v1/seedream-5.5-spicy/text-to-image", [], ".png"),
    (TS / "qwen-image-3-0-text-to-image.ts", "/v1/qwen-image-3.0-spicy/text-to-image", [], ".png"),
    (TS / "flashvsr-upscale.ts", "/v1/flashvsr-spicy", ["https://example.com/v.mp4"], ".mp4"),
]
SERVERS = [PY / "webhook_server.py", TS / "webhook-server.ts"]


def test_every_example_is_covered() -> None:
    found = {*PY.glob("*.py"), *TS.glob("*.ts")}
    assert found == {case[0] for case in GENERATE} | set(SERVERS)


@pytest.mark.parametrize(("script", "path", "args", "ext"), GENERATE, ids=lambda v: getattr(v, "name", None))
def test_generate(script: Path, path: str, args: list[str], ext: str, api, tmp_path: Path) -> None:
    (tmp_path / "ref.png").write_bytes(b"png")
    result = run(script, args, api, tmp_path, JOB_ID="job-1")
    assert result.returncode == 0, result.stdout + result.stderr
    [post] = api.posts
    assert (post["path"], post["errors"], post["key"]) == (path, [], "job-1")
    if "reference-to-video" in path:
        assert post["payload"]["reference_image_urls"] == [
            "https://uploads.example.com/ref.png",
            "https://example.com/b.png",
        ]
    if "minimax-h3-recast" in path:
        assert post["payload"]["reference_image_urls"] == ["https://uploads.example.com/ref.png"]
        assert post["payload"]["video_url"] == "https://example.com/v.mp4"
    assert (tmp_path / f"{script.stem}{ext}").read_bytes() == VIDEO


@pytest.mark.parametrize("script", [case[0] for case in GENERATE], ids=lambda s: s.name)
def test_failed_task_exits_nonzero(script: Path, api, tmp_path: Path) -> None:
    api.final_status["value"] = "failed"
    result = run(script, ["https://example.com/a.mp4", "https://example.com/a.png"], api, tmp_path)
    assert result.returncode == 1
    assert "mock failure" in result.stderr
    assert not list(tmp_path.glob("*.mp4"))
    assert not list(tmp_path.glob("*.png"))


@pytest.mark.parametrize("script", [PY / "wan_3_0_text_to_video.py", TS / "wan-3-0-text-to-video.ts"], ids=lambda s: s.name)
def test_wan_sends_webhook_url(script: Path, api, tmp_path: Path) -> None:
    result = run(script, [], api, tmp_path, HOTAPI_WEBHOOK_URL="https://example.com/hooks/hotapi")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "example.com" in api.posts[0]["query"]


@pytest.mark.parametrize("script", SERVERS, ids=lambda s: s.name)
def test_webhook_server(script: Path, tmp_path: Path) -> None:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    if script.suffix == ".py":
        command = [sys.executable, "-m", "uvicorn", "webhook_server:app", "--app-dir", str(PY), "--port", str(port)]
    else:
        command = ["node", str(script)]
    database = tmp_path / "events.db"
    env = {**os.environ, "HOTAPI_WEBHOOK_SECRET": SECRET, "WEBHOOK_DB": str(database), "PORT": str(port)}
    process = subprocess.Popen(command, cwd=tmp_path, env=env)

    def deliver(body: bytes, *, secret: str = SECRET, age: int = 0, event_id: str = "evt_1") -> int:
        stamp = str(int(time.time()) - age)
        digest = hmac.new(secret.encode(), stamp.encode() + b"." + body, hashlib.sha256).hexdigest()
        request = urllib.request.Request(
            f"http://127.0.0.1:{port}/hooks/hotapi",
            data=body,
            headers={
                "Content-Type": "application/json",
                "HotAPI-Signature": f"t={stamp},v1={digest}",
                "HotAPI-Timestamp": stamp,
                "HotAPI-Event-Id": event_id,
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=5) as response:
                return response.status
        except urllib.error.HTTPError as err:
            return err.code

    try:
        for _ in range(100):
            try:
                socket.create_connection(("127.0.0.1", port), timeout=1).close()
                break
            except OSError:
                time.sleep(0.1)
        event = {"id": "evt_1", "event": "task.succeeded", "data": {"id": "task_1", "status": "succeeded"}}
        body = json.dumps(event, indent=1).encode()
        assert deliver(body, secret="whsec_wrong") == 401
        assert deliver(body, age=600) == 401
        assert deliver(body) == 200
        assert deliver(body) == 200  # a repeated delivery is acknowledged, not stored twice
        with sqlite3.connect(database) as db:
            assert db.execute("SELECT id, body FROM events").fetchall() == [("evt_1", body)]
    finally:
        process.terminate()
        process.wait(timeout=10)
