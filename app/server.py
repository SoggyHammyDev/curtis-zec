import json
import os
from base64 import b64encode
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import URLError
from urllib.request import Request, urlopen


APP_VERSION = os.environ.get("APP_VERSION", "0.1.0")
APP_CHANNEL = os.environ.get("APP_CHANNEL", "DEV")
NETWORK_HOST_HINT = os.environ.get("NETWORK_HOST_HINT", "127.0.0.1")
POOL_STATE_FILE = os.environ.get("POOL_STATE_FILE", "/data/ui/state/axezec_pool_state.json")
STRATUM_PORT = os.environ.get("STRATUM_PORT", "3052")
RPC_HOST = os.environ.get("ZEC_RPC_HOST", "zcashd")
RPC_PORT = os.environ.get("ZEC_RPC_PORT", "8232")
RPC_USER = os.environ.get("ZEC_RPC_USER", "zec")
RPC_PASS = os.environ.get("ZEC_RPC_PASS", "")


def rpc_call(method, params=None):
    payload = json.dumps(
        {
            "jsonrpc": "1.0",
            "id": "axezec",
            "method": method,
            "params": params or [],
        }
    ).encode("utf-8")
    auth = b64encode(f"{RPC_USER}:{RPC_PASS}".encode("utf-8")).decode("ascii")
    request = Request(
        f"http://{RPC_HOST}:{RPC_PORT}",
        data=payload,
        headers={
            "Authorization": f"Basic {auth}",
            "Content-Type": "text/plain",
        },
        method="POST",
    )

    with urlopen(request, timeout=5) as response:
        body = json.loads(response.read().decode("utf-8"))
    if body.get("error"):
        raise RuntimeError(body["error"])
    return body.get("result")


def load_pool_state():
    try:
        with open(POOL_STATE_FILE, "r", encoding="utf-8") as handle:
            return json.load(handle)
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return {
            "status": "missing",
            "hashrate": "stub",
            "workers": "0",
            "best_share": "n/a",
            "note": "Pool state file not available",
        }


def load_sync_state():
    try:
        chain = rpc_call("getblockchaininfo")
        mining = rpc_call("getmininginfo")
        progress = float(chain.get("verificationprogress", 0.0))
        blocks = chain.get("blocks", 0)
        headers = chain.get("headers", blocks)
        return {
            "ok": True,
            "progress": max(0.0, min(progress, 1.0)),
            "text": f"{progress * 100:.2f}%",
            "subtext": f"{blocks}/{headers} blocks",
            "difficulty": mining.get("difficulty"),
            "networksolps": mining.get("networksolps"),
            "chain": chain.get("chain", "main"),
        }
    except (URLError, RuntimeError, ValueError, OSError):
        return {
            "ok": False,
            "progress": 0.0,
            "text": "Node unreachable",
            "subtext": "Waiting for zcashd",
            "difficulty": None,
            "networksolps": None,
            "chain": "unknown",
        }


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def send_json(self, payload, status=200):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_text(self, payload, status=200):
        body = payload.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/about":
            self.send_json(
                {
                    "name": "AxeZEC",
                    "version": APP_VERSION,
                    "channel": APP_CHANNEL,
                    "status": "ok",
                    "note": "Minimal Umbrel status app for the AxeZEC scaffold",
                }
            )
            return

        if self.path == "/api/widget/sync":
            sync_state = load_sync_state()
            self.send_json(
                {
                    "type": "text-with-progress",
                    "title": "ZEC sync",
                    "text": sync_state["text"],
                    "progressLabel": sync_state["subtext"],
                    "progress": sync_state["progress"],
                }
            )
            return

        if self.path == "/api/widget/pool":
            pool_state = load_pool_state()
            self.send_json(
                {
                    "type": "three-stats",
                    "items": [
                        {
                            "title": "Hashrate",
                            "text": str(pool_state.get("hashrate", "stub")),
                            "subtext": "pool",
                        },
                        {
                            "title": "Workers",
                            "text": str(pool_state.get("workers", "0")),
                        },
                        {
                            "title": "Best Share",
                            "text": str(pool_state.get("best_share", "n/a")),
                        },
                    ],
                }
            )
            return

        if self.path == "/api/status":
            self.send_json(
                {
                    "sync": load_sync_state(),
                    "pool": load_pool_state(),
                    "plannedMinerUrl": f"stratum+tcp://{NETWORK_HOST_HINT}:{STRATUM_PORT}",
                }
            )
            return

        self.send_text(
            """
<!doctype html>
<html>
  <head>
    <meta charset=\"utf-8\">
    <title>AxeZEC</title>
    <style>
      body { font-family: monospace; margin: 2rem; background: #111; color: #f3f3f3; }
      h1 { margin-bottom: 0.25rem; }
      p { max-width: 60rem; line-height: 1.5; }
      code { color: #f8c04b; }
    </style>
  </head>
  <body>
    <h1>AxeZEC</h1>
    <p>Zcash node + Umbrel solo-mining scaffold.</p>
    <p>JSON status: <code>/api/status</code></p>
  </body>
</html>
            """.strip()
        )


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", 3000), Handler)
    server.serve_forever()