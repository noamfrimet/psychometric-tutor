# רישיון: CC BY-NC 4.0, https://creativecommons.org/licenses/by-nc/4.0/deed.he . קרדיט: https://github.com/noamfrimet
# rules_check.py - תבנית לבדיקת שאלת כללים וסידורים. מעתיקים לתיקיית העבודה ומתאימים את ITEMS, SLOTS, RULES ו-OPTIONS לשאלה.
import itertools, json, sys

ITEMS = ["א", "ב", "ג", "ד"]          # what is placed
SLOTS = [1, 2, 3, 4]                  # days, places, groups...
def RULES(p):                         # p: item -> slot ; True if all rules hold
    return (p["א"] < p["ב"]           # א before ב
            and abs(p["ג"] - p["ד"]) != 1   # ג and ד not on adjacent days
            and p["ד"] != 1)          # ד not on day 1

legal = [dict(zip(ITEMS, perm)) for perm in itertools.permutations(SLOTS, len(ITEMS))
         if RULES(dict(zip(ITEMS, perm)))]

OPTIONS = {                           # each option: a test on one arrangement
 1: lambda p: p["ב"] == 2,
 2: lambda p: p["ב"] == 1,
 3: lambda p: p["א"] == 4,
 4: lambda p: p["ג"] == 1,
}
KIND = "possible"                     # or "must" / "impossible"
res = {}
for k, f in OPTIONS.items():
    hits = sum(1 for p in legal if f(p))
    res[k] = {"possible": hits > 0, "must": hits == len(legal), "impossible": hits == 0}[KIND]
sys.stdout.buffer.write(json.dumps({"legal_count": len(legal),
    "answers_meeting_kind": [k for k, v in res.items() if v]}, ensure_ascii=False).encode("utf-8"))
