"""Bài 9: Client tối giản, khởi chạy server như subprocess rồi nói chuyện JSON-RPC.

Chạy:  python client.py
"""
import json
import os
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

SERVER = Path(__file__).with_name("server.py")
META = {"io.modelcontextprotocol/protocolVersion": "2026-07-28",
        "io.modelcontextprotocol/clientInfo": {"name": "lab-client", "version": "1.0"},
        "io.modelcontextprotocol/clientCapabilities": {}}


def session(requests, *flags):
    """Gửi mọi request, đóng stdin, trả về (các dòng stdout, stderr)."""
    lines = [json.dumps({"jsonrpc": "2.0", "id": i, "method": m, "params": {**p, "_meta": META}})
             for i, (m, p) in enumerate(requests, 1)]
    done = subprocess.run([sys.executable, str(SERVER), *flags], input="\n".join(lines) + "\n",
                          capture_output=True, text=True, encoding="utf-8", timeout=20, check=True,
                          env={**os.environ, "ORDERS_API_TOKEN": "gia-tri-gia-lap"})
    return done.stdout.splitlines(), done.stderr


def call(name, **arguments):
    return "tools/call", {"name": name, "arguments": arguments}


def main():
    print("===== Server đúng =====")
    out, err = session([("tools/list", {}),
                        call("get_order_status", order_id="DH-004213"),
                        call("get_order_status", order_id="DH-4213"),
                        call("drop_database")])
    for line in out:
        msg = json.loads(line)
        if "error" in msg:
            print("  lỗi GIAO THỨC:", msg["error"])
        elif "tools" in msg["result"]:
            print("  tool có sẵn  :", [t["name"] for t in msg["result"]["tools"]])
        else:
            print(f"  isError={msg['result']['isError']!s:5}:", msg["result"]["content"][0]["text"])
    print("  stderr (log, không ảnh hưởng giao thức):", len(err.splitlines()), "dòng")

    print("\n===== Server --noisy: print log ra stdout =====")
    out, _ = session([("tools/list", {})], "--noisy")
    try:
        json.loads(out[0])
    except json.JSONDecodeError as e:
        print(f"  Dòng đầu là {out[0]!r}")
        print(f"  Client không parse được: {e.msg}")


if __name__ == "__main__":
    main()
