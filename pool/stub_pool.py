import json
import os
import time
from base64 import b64encode
from urllib.error import URLError
from urllib.request import Request, urlopen


POOL_STATE_FILE = os.environ.get("POOL_STATE_FILE", "/data/ui/state/axezec_pool_state.json")
RPC_HOST = os.environ.get("ZEC_RPC_HOST", "zcashd")
RPC_PORT = os.environ.get("ZEC_RPC_PORT", "8232")
RPC_USER = os.environ.get("ZEC_RPC_USER", "zec")
RPC_PASS = os.environ.get("ZEC_RPC_PASS", "")
STRATUM_PORT = os.environ.get("AXEZEC_STRATUM_PORT", "3052")


def rpc_call(method):
    payload = json.dumps(
        {
            "jsonrpc": "1.0",
            "id": "axezec-pool",
            "method": method,
            "params": [],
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


def write_state(payload):
    os.makedirs(os.path.dirname(POOL_STATE_FILE), exist_ok=True)
    tmp_file = f"{POOL_STATE_FILE}.tmp"
    with open(tmp_file, "w", encoding="utf-8") as handle:
        json.dump(payload, handle)
    os.replace(tmp_file, POOL_STATE_FILE)


while True:
    try:
        chain = rpc_call("getblockchaininfo")
        mining = rpc_call("getmininginfo")
        synced = bool(chain.get("initialblockdownload") is False)
        payload = {
            "status": "ready-for-equihash-pool" if synced else "waiting-for-zcashd-sync",
            "hashrate": "stub",
            "workers": "0",
            "best_share": "n/a",
            "chain": chain.get("chain", "main"),
            "networksolps": mining.get("networksolps"),
            "stratum_port": STRATUM_PORT,
            "note": "Replace stub_pool.py with a real Equihash stratum/job service",
        }
    except (URLError, RuntimeError, ValueError, OSError):
        payload = {
            "status": "waiting-for-zcashd",
            "hashrate": "stub",
            "workers": "0",
            "best_share": "n/a",
            "stratum_port": STRATUM_PORT,
            "note": "zcashd RPC not ready yet",
        }

    write_state(payload)
    time.sleep(15)