import json
import os
from pathlib import Path
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
import threading

import pytest


ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts" / "xatom"


class Handler(BaseHTTPRequestHandler):
    last = None
    inbox_calls = 0
    loop_until_turn = False

    def log_message(self, format, *args):
        return

    def _read(self):
        length = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(length) or b"{}")

    def _send(self, payload, status=200):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        payload = self._read()
        Handler.last = ("POST", self.path, payload, self.headers.get("Authorization"))
        if self.path == "/v1/pair/complete":
            host = self.headers.get("Host") or "127.0.0.1"
            self._send({"agentToken": "secret-token", "alias": "Dot", "isDefault": True, "bridgeUrl": f"http://{host}"})
            return
        if self.path == "/v1/tools/call":
            self._send({"callId": "c1", "result": payload})
            return
        self._send({"ok": True})

    def do_GET(self):
        Handler.last = ("GET", self.path, None, self.headers.get("Authorization"))
        if self.path.startswith("/v1/inbox/next"):
            Handler.inbox_calls += 1
            if Handler.loop_until_turn and Handler.inbox_calls > 1:
                self._send({"turn": {"turnId": "t1", "text": "今天天气怎么样"}})
                return
            self._send({"turn": None})
            return
        self._send({"alias": "Dot", "sessionActive": True})


def run_cli(args, env):
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        check=False,
        capture_output=True,
        text=True,
        env=env,
        timeout=10,
    )


def test_cli_pair_hides_token_and_listen_requires_auth(tmp_path):
    server = HTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    env = {
        **dict(**{k: v for k, v in __import__("os").environ.items()}),
        "XATOM_BRIDGE_URL": f"http://127.0.0.1:{server.server_address[1]}",
        "XATOM_STATE_DIR": str(tmp_path),
    }
    try:
        paired = run_cli(["pair", "123456"], env)
        assert paired.returncode == 0, paired.stderr
        body = json.loads(paired.stdout)
        assert body["alias"] == "Dot"
        assert "agentToken" not in body
        assert (tmp_path / "agent-token").read_text(encoding="utf-8").strip() == "secret-token"

        listed = run_cli(["listen", "--once", "--timeout", "1"], env)
        assert listed.returncode == 0, listed.stderr
        assert json.loads(listed.stdout) is None
        assert Handler.last[3] == "Bearer secret-token"

        Handler.inbox_calls = 0
        Handler.loop_until_turn = True
        waited = run_cli(["listen", "--timeout", "1"], env)
        Handler.loop_until_turn = False
        assert waited.returncode == 0, waited.stderr
        assert json.loads(waited.stdout)["turnId"] == "t1"

        bad = run_cli(["call", "device", "self.get_device_status", "[]"], env)
        assert bad.returncode != 0
        assert "JSON object" in bad.stderr

        saved = dict(env)
        saved.pop("XATOM_BRIDGE_URL", None)
        listed = run_cli(["listen", "--once", "--timeout", "1"], saved)
        assert listed.returncode == 0, listed.stderr
        assert json.loads(listed.stdout) is None
    finally:
        server.shutdown()


def test_cli_defaults_to_public_bridge(tmp_path, monkeypatch):
    import importlib.machinery
    import importlib.util

    monkeypatch.delenv("XATOM_BRIDGE_URL", raising=False)
    monkeypatch.setenv("XATOM_STATE_DIR", str(tmp_path))
    loader = importlib.machinery.SourceFileLoader("xatom_cli", str(CLI))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    assert module.bridge_url() == "https://link.xatom.xyz"


@pytest.mark.parametrize(("responses", "options", "expected_error"), [
    ([503, None, 200], [], None),
    ([503, 200], ["--once"], "503"),
    ([401, 200], [], "401"),
])
def test_listen_retries_only_transient_errors(responses, options, expected_error):
    calls = []

    class PollHandler(Handler):
        def do_GET(self):
            status = responses[len(calls)]
            calls.append(status)
            if status is None:
                self.close_connection = True
            elif status == 200:
                self._send({"turn": {"turnId": "weather-turn"}})
            else:
                self._send({"message": "poll failed"}, status=status)

    with HTTPServer(("127.0.0.1", 0), PollHandler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            result = run_cli(["listen", *options], {
                **os.environ,
                "XATOM_BRIDGE_URL": f"http://127.0.0.1:{server.server_address[1]}",
                "XATOM_AGENT_TOKEN": "test-token",
            })
        finally:
            server.shutdown()
            thread.join()

    if expected_error is None:
        assert result.returncode == 0, result.stderr
        assert json.loads(result.stdout)["turnId"] == "weather-turn"
        assert calls == responses
    else:
        assert result.returncode == 2
        assert result.stderr.startswith(expected_error)
        assert calls == responses[:1]
