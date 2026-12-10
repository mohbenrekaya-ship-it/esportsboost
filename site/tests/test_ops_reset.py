"""/ops Reset stats: it needs the token AND the typed phrase, it wipes the
analytics events and the agent chats, and it keeps every other store.

Run: python3 site/tests/test_ops_reset.py
Throwaway file stores only — never Upstash.
"""
import json
import os
import sys
import tempfile

for _k in ("UPSTASH_REDIS_REST_URL", "UPSTASH_REDIS_REST_TOKEN",
           "KV_REST_API_URL", "KV_REST_API_TOKEN"):
    os.environ.pop(_k, None)
_d = tempfile.mkdtemp()
for name in ("ANALYTICS", "CHATS", "ORDERS", "CARTS", "MAILLOG"):
    os.environ[name + "_LOG"] = os.path.join(_d, name.lower() + ".ndjson")
os.environ["OPS_PASSWORD"] = "a-throwaway-test-password"

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import analytics  # noqa: E402
import chats      # noqa: E402
import maillog    # noqa: E402
import orders     # noqa: E402
import ops        # noqa: E402

FAIL = 0


def check(name, cond):
    global FAIL
    print(("  ok   " if cond else "  FAIL ") + name)
    FAIL += 0 if cond else 1


def call(**body):
    return ops.process_ops(json.dumps(body).encode())


def main():
    print("ops reset stats")
    with open(analytics.log_path(), "w") as f:
        f.write(json.dumps({"t": 1, "e": "page_view"}) + "\n")
    chats.record("cRESET001", "checkout", [chats.event("user", "hi")])
    maillog.record("a@b.c", "kept", text="kept")
    token = call(action="login", password="a-throwaway-test-password")[1]["token"]

    s, _ = call(action="reset_stats", confirm="RESET")
    check("no token, no reset", s == 401)
    s, _ = call(action="reset_stats", token=token, confirm="reset please")
    check("the wrong phrase is refused", s == 400)
    check("and nothing was wiped", analytics.count() == 1 and chats.summary(365)["total"] == 1)

    s, p = call(action="reset_stats", token=token, confirm="RESET")
    check("the phrase resets", s == 200)
    check("it reports what it wiped", p["wiped"] == {"events": 1, "chats": 1})
    check("analytics is at 0", analytics.count() == 0)
    check("chats are at 0", chats.summary(365)["total"] == 0)
    check("the outbox is untouched", maillog.count() == 1)

    with open(orders.log_path(), "w") as f:
        f.write(json.dumps({"order_id": "ESB-TEST01", "total": 2}) + "\n")
    s, _ = call(action="reset_stats", token=token, confirm="RESET")
    check("a plain reset keeps orders", orders.count() == 1)
    s, _ = call(action="reset_stats", token=token, confirm="RESET", orders=True,
                confirm_orders="yes")
    check("deleting orders needs its own phrase", s == 400 and orders.count() == 1)
    s, p = call(action="reset_stats", token=token, confirm="RESET", orders=True,
                confirm_orders="DELETE ORDERS")
    check("with both phrases orders are emptied",
          s == 200 and p["wiped"]["orders"] == 1 and orders.count() == 0)
    print("\n%s" % ("ALL CHECKS PASSED" if not FAIL else "%d FAILED" % FAIL))
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
