# -*- coding: utf-8 -*-
"""The booster-application store, the intake it backs, and the one write into
the roster.

Run: python3 site/tests/test_applications.py

Everything here runs against throwaway stores in a temp directory and opens no
socket: `mailer` is stubbed, so a run can never post an application into the
real support inbox or a real applicant onto the real board.
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))

_TMP = tempfile.mkdtemp(prefix="esb-apps-test-")
os.environ["APPS_LOG"] = os.path.join(_TMP, "applications.ndjson")
os.environ["BOOSTERS_LOG"] = os.path.join(_TMP, "boosters.ndjson")
# Make sure a stray Upstash config in the environment cannot send these writes
# at a real store — every one of these tests writes.
for _k in ("UPSTASH_REDIS_REST_URL", "UPSTASH_REDIS_REST_TOKEN"):
    os.environ.pop(_k, None)

import applications as A          # noqa: E402
import apply                      # noqa: E402
import boosters                   # noqa: E402
import data as D                  # noqa: E402

FAILED = []


def check(cond, msg):
    if not cond:
        FAILED.append(msg)
        print("  FAIL  %s" % msg)
    return cond


def reset():
    for p in (os.environ["APPS_LOG"], os.environ["BOOSTERS_LOG"]):
        open(p, "w").close()
    # Every POST here comes from the same (empty) client, so they all share one
    # rate-cap bucket. Clear it, or the cap — which is doing its job — makes
    # every test after the first few look like a store failure.
    apply._MEM_HITS.clear()


class _Mail(object):
    """A mailer stand-in. `ok` drives what send() reports; `sent` records it."""

    def __init__(self, configured=True, ok=True):
        self._configured, self._ok, self.sent = configured, ok, []

    def configured(self):
        return self._configured

    def support_addr(self):
        return "info@example.com"

    def send(self, to, subject, text, kind=""):
        self.sent.append((to, subject, kind))
        return (True, "") if self._ok else (False, "refused")


def post(body, mail):
    """One POST /api/apply with `mailer` swapped for the stub."""
    real = apply.mailer
    apply.mailer = mail
    try:
        return apply.process_application(
            json.dumps(body).encode(), lambda h, d="": "")
    finally:
        apply.mailer = real


GOOD = {"handle": "nyx", "game": 0, "rank": "Master 400 LP",
        "contact": "nyx#1234", "op": "EUW, evenings"}


# ══════════════════════════════════════════════════════════════════════════
def test_an_application_is_kept_even_when_the_mail_cannot_go_out():
    """The reason this store exists. `/api/apply` used to answer 503 when the
    mailbox was unconfigured and DISCARD the application — telling somebody who
    had just filled in a form that it failed, and leaving recruiting nothing to
    act on. The mail is the notification; the store is the record."""
    for label, mail in (("unconfigured", _Mail(configured=False)),
                        ("refusing", _Mail(ok=False))):
        reset()
        status, payload = post(GOOD, mail)
        check(status == 200,
              "a %s mailbox must not fail the application (got %s)" % (label, status))
        check(payload.get("stored") is True,
              "a %s mailbox must still store the application" % label)
        check(payload.get("mailed") is False,
              "a %s mailbox must report mailed=False, not claim it sent" % label)
        rows = A.read()
        check(len(rows) == 1, "the %s case stored %d rows, want 1" % (label, len(rows)))
        check(rows and rows[0].get("mailed") == 0,
              "a row the inbox never got must be flagged unmailed, so /ops can show it")


def test_a_sent_application_is_flagged_mailed():
    reset()
    mail = _Mail()
    status, payload = post(GOOD, mail)
    check(status == 200 and payload.get("mailed") is True, "a sent application reports mailed")
    check(len(mail.sent) == 1, "exactly one notification mail per application")
    check(mail.sent and mail.sent[0][2] == "application",
          "the notification is logged to the outbox under its own kind")
    check(A.read()[0].get("mailed") == 1, "the stored row records that it went out")


def test_the_honeypot_stores_nothing():
    """A bot is answered exactly like a success and must not reach the store —
    otherwise the queue fills with rows a human has to read."""
    reset()
    mail = _Mail()
    status, payload = post(dict(GOOD, hp="i am a bot"), mail)
    check(status == 200 and payload.get("sent") is True, "the honeypot answers as a success")
    check(A.read() == [], "the honeypot must not write a row")
    check(mail.sent == [], "the honeypot must not send a mail")


def test_an_invalid_application_stores_nothing():
    reset()
    for bad, field in ((dict(GOOD, handle=""), "handle"),
                       (dict(GOOD, rank=""), "rank"),
                       (dict(GOOD, contact="x"), "contact")):
        status, payload = post(bad, _Mail())
        check(status == 400 and payload.get("error") == field,
              "a missing %s is refused" % field)
    check(A.read() == [], "nothing invalid reaches the store")


def test_the_game_is_resolved_to_a_slug_the_roster_will_accept():
    """`promote()` needs a slug `clean_booster()` recognises, and the form sends
    an index. An out-of-range index answers the first game, never the client's
    own string — so a stored application can only name a game the site sells."""
    reset()
    post(dict(GOOD, game=2), _Mail())
    row = A.read()[0]
    slugs = {g["slug"] for g in D.GAMES}
    check(row["slug"] in slugs, "the stored slug (%r) is a real game" % row["slug"])
    check(row["game"] == D.GAMES[2]["name"], "the stored name matches the index")
    reset()
    post(dict(GOOD, game=99999), _Mail())
    check(A.read()[0]["slug"] == D.GAMES[0]["slug"], "an out-of-range index falls back to the first game")
    reset()
    post(dict(GOOD, game="league-of-legends; DROP"), _Mail())
    check(A.read()[0]["slug"] in slugs, "a junk index never becomes the slug")


def test_hired_is_reachable_only_through_promote():
    """Setting the label on its own would publish a funnel figure with nobody
    behind it — the exact gap this module closes."""
    reset()
    post(GOOD, _Mail())
    rid = A.read()[0]["id"]
    check(A.set_status(rid, "hired") is None, "set_status cannot hire")
    check(A.set_status(rid, "nonsense") is None, "an undefined status is refused")
    check(A.read()[0]["status"] == "new", "a refused move leaves the row alone")
    check(A.set_status(rid, "shortlisted") is not None, "shortlisting works")
    check(A.read()[0]["status"] == "shortlisted", "and it sticks")


def test_promote_refuses_under_the_floor_the_boosters_page_publishes():
    """D.WR_FLOOR is asserted at import for data.py's own roster and stated in
    the boosters hero. An applicant must not get onto the board under it."""
    reset()
    post(GOOD, _Mail())
    rid = A.read()[0]["id"]
    for wr in (D.WR_FLOOR - 1, 0, -5, 101, None, "high"):
        ok, why = A.promote(rid, wr)
        check(not ok and why == "win_rate", "a win rate of %r is refused" % (wr,))
    check(boosters.read() == [], "nothing reached the roster")
    ok, row = A.promote(rid, D.WR_FLOOR)
    check(ok, "exactly the floor is accepted")
    check(row.get("status") == "hired", "a promoted application is marked hired")


def test_a_promoted_applicant_lands_on_the_roster_with_their_own_facts():
    reset()
    post(dict(GOOD, game=0), _Mail())
    rid = A.read()[0]["id"]
    ok, _ = A.promote(rid, 71, region="Europe West")
    check(ok, "promote succeeded")
    board = boosters.read()
    check(len(board) == 1, "one roster row was written")
    b = board[0]
    check(b["handle"] == "nyx", "the handle carries over")
    check(b["slug"] == D.GAMES[0]["slug"], "onto the game they applied for")
    check(b["wr_n"] == 71, "with the win rate the operator verified")
    check(b.get("peak") == "Master 400 LP", "their claimed rank becomes the peak")
    check(b.get("region") == "Europe West", "and the region the operator set")


def test_an_applicant_cannot_be_hired_twice():
    reset()
    post(GOOD, _Mail())
    rid = A.read()[0]["id"]
    check(A.promote(rid, 71)[0], "first promote works")
    ok, why = A.promote(rid, 71)
    check(not ok and why == "already_hired", "a second promote is refused")
    check(len(boosters.read()) == 1, "and does not double the roster row")


def test_the_funnel_counts_a_step_not_a_stock():
    """`trials` is how many REACHED the shortlist, hired included. Counting only
    those still sitting there makes the middle figure fall every time somebody
    is hired, which is the one thing a funnel must not do."""
    reset()
    for i in range(3):
        post(dict(GOOD, handle="h%d" % i), _Mail())
    ids = [r["id"] for r in A.read()]
    for rid in ids[:2]:
        A.set_status(rid, "shortlisted")
    f = A.funnel()
    check(f == {"applications": 3, "trials": 2, "hired": 0}, "before hiring: %r" % (f,))
    A.promote(ids[0], 71)
    f = A.funnel()
    check(f["trials"] == 2, "hiring must not shrink the trials figure (got %d)" % f["trials"])
    check(f["hired"] == 1 and f["applications"] == 3, "and the ends still count: %r" % (f,))


def test_the_summary_shows_counted_beside_published():
    """VETTING's three figures are invented placeholders on a live page. The tab
    shows them next to the counted ones precisely so the gap is visible."""
    reset()
    post(GOOD, _Mail(configured=False))
    s = A.summary()
    check(s["total"] == 1 and s["open"] == 1, "totals: %r" % ({k: s[k] for k in ("total", "open")},))
    check(s["unmailed"] == 1, "an unmailed row is counted, so the banner can say the inbox is short")
    check(len(s["published"]) == 3, "all three published figures are carried for comparison")
    check(s["wr_floor"] == D.WR_FLOOR, "the Hire field is offered the floor the roster enforces")
    check(s["rows"] and "contact" in s["rows"][0], "the rows carry what recruiting has to act on")


def test_nothing_in_the_store_is_served_publicly():
    """The applications store holds PII and has no public read. `/api/apply`
    writes; everything else goes through the password-gated ops action."""
    reset()
    post(GOOD, _Mail())
    status, payload = post(GOOD, _Mail())
    check(not isinstance(payload, dict) or "rows" not in payload,
          "the write endpoint never echoes the queue back")
    check(set(payload.keys()) <= {"sent", "mailed", "stored"},
          "the write endpoint answers only with what happened: %r" % (payload,))


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        print("· %s" % t.__name__)
        t()
    print()
    if FAILED:
        print("FAILED %d check(s)" % len(FAILED))
        sys.exit(1)
    print("applications: all %d tests pass" % len(tests))
