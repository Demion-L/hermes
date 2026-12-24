#!/usr/bin/env python3
"""Read-only check of the HERMES MONOLITH MCP server (development tooling).

Calls only read tools on 127.0.0.1:8789 and checks that requests without the HERMES
token are rejected. Reads the token from the 0600 file outside Git and never prints it.
Does not cover the OpenAI tunnel or the ChatGPT side, TODO writes or Agent Transport.

    python3 -I scripts/ops/hermes-mcp-verify.py
"""

import json
import os
import sys
import urllib.error
import urllib.request

PORT = 8789
INSTANCE_ID = "861baf89a069"
OTHER_PORTS = (8787, 8788)  # other projects must reject the HERMES token
READ_TOOLS = ("instance_info", "get_project_status", "get_git_state", "list_todos")
TOKEN_FILE = os.path.expanduser("~/.config/hermes-transport/token")


def call(port, method, params=None, token=None):
    headers = {"content-type": "application/json"}
    if token is not None:
        headers["authorization"] = "Bearer " + token
    body = {"jsonrpc": "2.0", "id": 1, "method": method}
    if params:
        body["params"] = params
    request = urllib.request.Request(
        f"http://127.0.0.1:{port}/mcp", json.dumps(body).encode(), headers
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as error:
        return error.code, None
    except OSError as error:
        return f"unreachable ({error.__class__.__name__})", None


def main():
    with open(TOKEN_FILE) as handle:
        token = handle.read().strip()
    failures = []

    def check(name, ok, detail=""):
        print(f"{'PASS' if ok else 'FAIL'}  {name}{'  ' + detail if detail else ''}")
        if not ok:
            failures.append(name)

    for tool in READ_TOOLS:
        status, reply = call(PORT, "tools/call", {"name": tool, "arguments": {}}, token)
        result = (reply or {}).get("result")
        ok = status == 200 and result is not None and not result.get("isError")
        check(tool, ok, f"HTTP {status}")
        if ok and tool == "instance_info":
            text = "".join(c.get("text", "") for c in result.get("content", []))
            check(f"instance id is {INSTANCE_ID}", INSTANCE_ID in text)

    for label, port, sent in (
        ("no token rejected", PORT, None),
        ("wrong token rejected", PORT, "0" * 48),
        *((f"HERMES token rejected on :{p}", p, token) for p in OTHER_PORTS),
    ):
        status, _ = call(port, "tools/list", token=sent)
        check(label, status == 401, f"HTTP {status}")

    print(f"{len(failures)} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
