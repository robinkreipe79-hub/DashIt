#!/usr/bin/env python3
"""API smoke test for dashit serve (run against a live server).

Usage: python tools/test_actions_api.py [port]
Starts expecting the product-status example on 127.0.0.1:<port>.
"""
import json
import sys
import urllib.request

BASE = "http://127.0.0.1:%s" % (sys.argv[1] if len(sys.argv) > 1 else "8793")
fails = []


def check(name, cond, detail=""):
    print("%-38s %s%s" % (name, "OK" if cond else "FAIL", (" — " + str(detail)[:120]) if detail and not cond else ""))
    if not cond:
        fails.append(name)


def get(path):
    with urllib.request.urlopen(BASE + path) as r:
        return r.status, json.loads(r.read().decode("utf-8"))


def post(path, payload):
    req = urllib.request.Request(BASE + path, data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8"))


# 1) state readable
code, st = get("/api/state")
check("GET /api/state", code == 200 and "product" in st, st)

# 2) actions listing carries no commands
code, acts = get("/api/actions")
check("GET /api/actions sanitized",
      code == 200 and all("command" not in a for a in acts), acts)

# 3) state_cycle twice: Geplant -> Läuft -> Fertig
code, r1 = post("/api/run", {"action": "cycle-status"})
check("run cycle-status #1", code == 200 and r1.get("value") == "Läuft", r1)
code, r2 = post("/api/run", {"action": "cycle-status"})
check("run cycle-status #2", code == 200 and r2.get("value") == "Fertig", r2)
code, st = get("/api/state")
check("state persisted", st.get("product", {}).get("status") == "Fertig", st)

# 4) run action with subprocess output
code, rr = post("/api/run", {"action": "run-report"})
check("run run-report", code == 200 and rr.get("ok") is True and "orders" in rr.get("stdout_tail", ""), rr)

# 5) state_set via API merge
code, ms = post("/api/state", {"product.priority": "Hoch"})
check("POST /api/state merge", code == 200 and ms.get("ok") is True, ms)
code, st = get("/api/state")
check("merge persisted", st.get("product", {}).get("priority") == "Hoch", st)

# 6) unknown action -> 404
code, un = post("/api/run", {"action": "nope"})
check("unknown action -> 404", code == 404, (code, un))

# 7) homepage serves the build
with urllib.request.urlopen(BASE + "/") as r:
    body = r.read().decode("utf-8")
check("GET / serves HTML", 'data-action="cycle-status"' in body and "dashit" in body)

# 8) local-only guard: foreign Host / Origin / content-type must be rejected
import http.client


def raw(method, path, headers, body=b"{}"):
    c = http.client.HTTPConnection("127.0.0.1", int(BASE.rsplit(":", 1)[1]), timeout=5)
    c.putrequest(method, path, skip_host=True, skip_accept_encoding=True)
    for k, v in headers.items():
        c.putheader(k, v)
    c.endheaders(body)
    r = c.getresponse()
    r.read()
    c.close()
    return r.status


check("foreign Host -> 403", raw("GET", "/api/state", {"Host": "evil.example"}) == 403)
check("foreign Origin -> 403",
      raw("GET", "/api/state", {"Host": "127.0.0.1", "Origin": "http://evil.example"}) == 403)
check("text/plain POST -> 415",
      raw("POST", "/api/run", {"Host": "127.0.0.1",
                               "Content-Type": "text/plain"}, b'{"action":"cycle-status"}') == 415)
check("browser-same-origin GET ok",
      raw("GET", "/api/state", {"Host": "127.0.0.1",
                                "Origin": BASE}) == 200)

# restore initial state for a reproducible repo
post("/api/state", {"product": {"status": "Geplant", "priority": "Normal"}})
code, st = get("/api/state")
check("state restored", st.get("product", {}).get("status") == "Geplant", st)

print("\n%s" % ("ALL GREEN" if not fails else "FAILURES: %s" % ", ".join(fails)))
sys.exit(1 if fails else 0)
