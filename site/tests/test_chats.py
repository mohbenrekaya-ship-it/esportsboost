"""The agent chat log: that every conversation through the proxy is recorded,
whole and in order, and that recording can never cost the player an answer.

Run: python3 site/tests/test_chats.py

⚠ No request ever leaves this process: `arena_agent.call` is stubbed in every
test that reaches it, and the store is a throwaway file, never Upstash.
"""

import json
import os
import sys
import tempfile

for _k in ("UPSTASH_REDIS_REST_URL", "UPSTASH_REDIS_REST_TOKEN"):
    os.environ.pop(_k, None)
os.environ["CHATS_LOG"] = os.path.join(tempfile.mkdtemp(), "chats.ndjson")
os.environ["ANTHROPIC_API_KEY"] = "sk-ant-test-not-a-real-key"

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))

import arena_agent  # noqa: E402
import chats        # noqa: E402

PASS = FAIL = 0
REAL_CALL = arena_agent.call


def check(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print("  ok   %s" % name)
    else:
        FAIL += 1
        print("  FAIL %s %s" % (name, detail))


_n = [0]


def client():
    _n[0] += 1
    d = {"x-forwarded-for": "203.0.113.%d" % _n[0], "x-vercel-ip-country": "fr"}
    return lambda k, default=None: d.get(k.lower(), default)


def post(payload, reply=None, raise_=None):
    def _c(messages, system, tools):
        if raise_:
            raise arena_agent.AgentError(raise_)
        return reply or {"content": [{"type": "text", "text": "That's $61."}],
                         "stop_reason": "end_turn"}
    arena_agent.call = _c
    try:
        return arena_agent.process(json.dumps(payload).encode(), client())
    finally:
        arena_agent.call = REAL_CALL


def fresh():
    chats.clear()


def test_a_whole_tool_turn_is_recorded_in_order():
    fresh()
    meta = {"chat": "cAAAAAA1", "agent": "checkout", "agent_name": "Nova",
            "vid": "v1", "sid": "s1"}
    # hop 1: the visitor's line, with the greeting the page drew; the model calls a tool
    post(dict(meta, greeting="Hey — I'm Nova.",
              messages=[{"role": "user", "content": "add priority"}]),
         reply={"content": [{"type": "text", "text": "On it."},
                            {"type": "tool_use", "id": "t1", "name": "add_to_cart",
                             "input": {"game": "league-of-legends", "priority": True}}],
                "stop_reason": "tool_use"})
    # hop 2: the browser posts the tool result back; the model answers
    post(dict(meta, messages=[
        {"role": "user", "content": "add priority"},
        {"role": "assistant", "content": [{"type": "tool_use", "id": "t1", "name": "add_to_cart",
                                           "input": {}}]},
        {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "t1",
                                      "content": "{\"added\":\"Iron IV → Gold IV\"}"}]}]))
    t = chats.transcript("cAAAAAA1")
    roles = [e["role"] for e in t["events"]]
    check("events are greeting, user, assistant, tool, result, assistant",
          roles == ["greeting", "user", "assistant", "tool", "result", "assistant"], roles)
    check("the visitor's line is stored verbatim", t["events"][1]["text"] == "add priority")
    check("the tool name is kept", t["events"][3]["name"] == "add_to_cart")
    check("the meta names the agent and the analytics ids",
          t["meta"]["agent"] == "checkout" and t["meta"]["vid"] == "v1" and t["meta"]["sid"] == "s1")
    check("country comes from the edge header, not the body", t["meta"]["country"] == "FR")
    s = chats.summary()
    row = s["recent"][0]
    check("the summary reads the outcome as cart", row["outcome"] == "cart", row)
    check("the summary counts one visitor message", row["user_msgs"] == 1, row)
    check("the preview is the first thing they said", row["first"] == "add priority")


def test_history_resent_each_turn_is_not_duplicated():
    fresh()
    meta = {"chat": "cBBBBBB1", "agent": "chat:valorant"}
    post(dict(meta, messages=[{"role": "user", "content": "silver 2 to gold 1?"}]))
    post(dict(meta, messages=[{"role": "user", "content": "silver 2 to gold 1?"},
                              {"role": "assistant", "content": "That's $61."},
                              {"role": "user", "content": "and duo?"}]))
    users = [e["text"] for e in chats.transcript("cBBBBBB1")["events"] if e["role"] == "user"]
    check("each line once, in order", users == ["silver 2 to gold 1?", "and duo?"], users)


def test_a_refused_turn_is_logged_as_an_error():
    fresh()
    status, _ = post({"chat": "cCCCCCC1", "agent": "checkout",
                      "messages": [{"role": "user", "content": "hi"}]}, raise_="upstream_500")
    t = chats.transcript("cCCCCCC1")
    check("the player still got an answer status", status == 502)
    check("the line they typed is kept", t["events"][0]["text"] == "hi")
    check("the failure is recorded", t["events"][-1]["role"] == "error")


def test_a_broken_store_never_breaks_the_chat():
    fresh()
    real = chats.record
    chats.record = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("disk gone"))
    try:
        status, payload = post({"chat": "cDDDDDD1", "agent": "checkout",
                                "messages": [{"role": "user", "content": "hi"}]})
    finally:
        chats.record = real
    check("the reply still comes back", status == 200 and payload["content"][0]["text"])


def test_no_chat_id_still_groups_the_turns():
    fresh()
    h = client()
    for line in ("one", "two"):
        arena_agent.call = lambda m, s, t: {"content": [{"type": "text", "text": "ok"}],
                                            "stop_reason": "end_turn"}
        arena_agent.process(json.dumps({"agent": "checkout",
                                        "messages": [{"role": "user", "content": line}]}).encode(), h)
    arena_agent.call = REAL_CALL
    s = chats.summary()
    check("one conversation, not two", s["total"] == 1, s["total"])


def test_bad_ids_are_refused_not_trusted():
    check("a path is not an id", chats.clean_id("../../etc/passwd") == "")
    check("a short id is refused", chats.clean_id("abc") == "")
    check("an odd agent becomes unknown", chats.clean_agent("<script>") == "unknown")


def test_the_upsell_chips_are_logged_without_a_model_call():
    fresh()
    called = []
    arena_agent.call = lambda *a: called.append(1)
    old = os.environ.pop("ANTHROPIC_API_KEY")
    try:
        status, payload = arena_agent.process(json.dumps({
            "log_only": True, "chat": "cEEEEEE1", "agent": "checkout",
            "greeting": "Hey — I'm Nova.", "said": "Add Priority order (+$9)",
            "reply": "Done — Priority order is on your order."}).encode(), client())
    finally:
        os.environ["ANTHROPIC_API_KEY"] = old
        arena_agent.call = REAL_CALL
    ev = chats.transcript("cEEEEEE1")["events"]
    check("works with no key, and spends nothing", status == 200 and not called)
    check("greeting, the chip, the page's reply",
          [e["role"] for e in ev] == ["greeting", "user", "assistant"], ev)
    check("the reply is marked as the page's, not the model's", ev[-1].get("name") == "page")
    check("the summary reads it as an extra taken",
          chats.summary()["recent"][0]["outcome"] == "extra")


def test_retention_cap_on_the_summary_is_respected():
    fresh()
    for i in range(5):
        chats.record("cFFFFF%02d" % i, "checkout", [chats.event("user", "x%d" % i, at=1_000_000 + i)], now=1_000_000 + i)
    s = chats.summary(days=365, now=1_000_010)
    check("newest first", s["recent"][0]["id"] == "cFFFFF04")
    check("all five listed", s["total"] == 5)


def main():
    print("agent chat log")
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            print("\n%s" % name[5:].replace("_", " "))
            fn()
    print("\n%d passed, %d failed" % (PASS, FAIL))
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
