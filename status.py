#!/usr/bin/env python3
"""openvps-status: tiny uptime checker that writes status.json and a static status.html.

Python 3.8+, standard library only. License: MIT.
Usage:  python3 status.py [targets.json] [output_dir]
Exit code is 1 if any target is down (handy for cron alerts).
"""
import html
import json
import socket
import ssl
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone


def check_http(t):
    timeout = t.get("timeout", 10)
    expected = t.get("expected_status")  # list of ints, or None = any 2xx/3xx
    req = urllib.request.Request(t["url"], headers={"User-Agent": "openvps-status/1.0"})
    start = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            code = r.status
    except urllib.error.HTTPError as e:  # server answered with an error code
        code = e.code
    except (urllib.error.URLError, socket.timeout, ssl.SSLError, OSError) as e:
        return {"up": False, "latency_ms": None, "detail": type(e).__name__}
    ms = round((time.monotonic() - start) * 1000)
    ok = code in expected if expected else 200 <= code < 400
    return {"up": ok, "latency_ms": ms, "detail": f"HTTP {code}"}


def check_tcp(t):
    start = time.monotonic()
    try:
        with socket.create_connection((t["host"], t["port"]), timeout=t.get("timeout", 5)):
            pass
    except OSError as e:
        return {"up": False, "latency_ms": None, "detail": type(e).__name__}
    return {"up": True, "latency_ms": round((time.monotonic() - start) * 1000), "detail": "TCP open"}


def run(targets):
    results = []
    for t in targets:
        kind = t.get("type", "http")
        res = check_http(t) if kind == "http" else check_tcp(t) if kind == "tcp" else {
            "up": False, "latency_ms": None, "detail": f"unknown type {kind}"}
        results.append({"name": t["name"], "type": kind, **res})
    return results


def render(results, checked_at):
    rows = []
    for r in results:
        cls, label = ("up", "Operational / يعمل") if r["up"] else ("down", "Down / متوقف")
        lat = f'{r["latency_ms"]} ms' if r["latency_ms"] is not None else "-"
        rows.append(f'<tr><td>{html.escape(r["name"])}</td><td class="{cls}">{label}</td>'
                    f'<td>{lat}</td><td>{html.escape(r["detail"])}</td></tr>')
    all_up = all(r["up"] for r in results)
    banner = "All systems operational / كل الأنظمة تعمل" if all_up else "Some systems are down / بعض الأنظمة متوقفة"
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Status</title>
<style>body{{font-family:system-ui,sans-serif;max-width:720px;margin:2rem auto;padding:0 1rem}}
table{{width:100%;border-collapse:collapse}}td,th{{padding:.5rem;border-bottom:1px solid #ddd;text-align:start}}
.up{{color:#0a7d33}}.down{{color:#c0152f;font-weight:bold}}</style></head>
<body><h1>{banner}</h1><p>Last check (UTC): {checked_at}</p>
<table><tr><th>Service</th><th>State</th><th>Latency</th><th>Detail</th></tr>
{''.join(rows)}</table></body></html>
"""


def main():
    cfg_path = sys.argv[1] if len(sys.argv) > 1 else "targets.json"
    out = sys.argv[2] if len(sys.argv) > 2 else "."
    with open(cfg_path, encoding="utf-8") as f:
        targets = json.load(f)["targets"]
    checked_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    results = run(targets)
    with open(f"{out}/status.json", "w", encoding="utf-8") as f:
        json.dump({"checked_at": checked_at, "results": results}, f, ensure_ascii=False, indent=2)
    with open(f"{out}/status.html", "w", encoding="utf-8") as f:
        f.write(render(results, checked_at))
    for r in results:
        print(("UP   " if r["up"] else "DOWN ") + r["name"] + "  " + r["detail"])
    sys.exit(0 if all(r["up"] for r in results) else 1)


if __name__ == "__main__":
    main()
