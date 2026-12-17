# רישיון: CC BY-NC 4.0, https://creativecommons.org/licenses/by-nc/4.0/deed.he . קרדיט: https://github.com/noamfrimet
# patterns.py - ספירות בקובץ "שאלות שלא הצלחתי והתקשיתי": דפוסים, נושאים לחזרה, וחזרות שהגיע זמנן.
# עצמאי, Python 3.8 ומעלה. קורא קובץ בפורמט הרשומות של הקובץ (כותרת "## פרק", רשומה "### מספר · תאריך · מקור").
import re, sys, json, datetime as dt
from collections import Counter, defaultdict

PATH = "שאלות שלא הצלחתי והתקשיתי.md"   # או מדביקים את טקסט הקובץ ב-TEXT
TEXT = None
TODAY = None                               # None = התאריך של היום; אפשר "2026-12-17"
MIN_TOTAL, MIN_DATES, MIN_GROUP = 15, 2, 3
FIELDS = {"קוד": "code", "סטטוס": "status", "זמן": "time", "סיבה": "reason", "סוג הטעות": "etype",
          "חזרות": "reviews", "מצב": "state"}
EMPTY = {"", "-", "–", "לא צוינה", "לא צוין", "[לא צוין]", "ממתין לסיווג"}   # ערכים שנחשבים ריקים

text = TEXT if TEXT is not None else open(PATH, encoding="utf-8").read()
today = dt.date.fromisoformat(TODAY) if TODAY else dt.date.today()
chapter, entries, bad = None, [], []
for line in text.splitlines():
    if line.startswith("## "): chapter = line[3:].strip()
    elif line.startswith("### "):
        head = [x.strip() for x in line[4:].split("·")]
        e = {"chapter": chapter, "id": head[0], "date": head[1] if len(head) > 1 else "",
             "source": head[2] if len(head) > 2 else ""}
        e.update({v: "" for v in FIELDS.values()})
        entries.append(e)
    elif entries:
        m = re.match(r"-\s*([^:]+):\s*(.*)", line)
        if m and m.group(1).strip() in FIELDS:
            entries[-1][FIELDS[m.group(1).strip()]] = m.group(2).strip()


def day(s):
    try: return dt.date.fromisoformat(s.strip()[:10])
    except ValueError: return None


def secs(s):
    m = re.match(r"^\s*(\d+):([0-5]\d)", s)
    return int(m.group(1)) * 60 + int(m.group(2)) if m else None


for e in entries:
    for k in ("code", "status", "time", "reason", "etype", "state"):
        if e[k].strip().strip("[]") in EMPTY or e[k].strip() in EMPTY: e[k] = ""   # "–" ו"לא צוינה" לא נספרים כדפוס
    m = re.match(r"\s*([\u05d0-\u05ea]+-\d+)", e["code"])
    e["code_only"] = m.group(1) if m else ""        # "ממתין לסיווג" לא נספר כקוד
    if not day(e["date"]): bad.append("%s · %s: תאריך לא בצורה YYYY-MM-DD" % (e["chapter"], e["id"]))

out = {"today": today.isoformat(), "total": len(entries), "distinct_dates": len({e["date"] for e in entries})}

# 1. דפוסים: רק כשיש מספיק נתונים
if len(entries) < MIN_TOTAL or out["distinct_dates"] < MIN_DATES:
    out["patterns"] = "אין מספיק נתונים (צריך %d רשומות לפחות, מ-%d תאריכים שונים לפחות)" % (MIN_TOTAL, MIN_DATES)
else:
    g = Counter((e["chapter"], e["code_only"]) for e in entries if e["code_only"])
    g += Counter((e["chapter"], e["etype"]) for e in entries if e["etype"])
    g += Counter((e["chapter"], e["reason"]) for e in entries if e["reason"])
    out["patterns"] = [{"group": list(k), "count": v} for k, v in g.most_common() if v >= MIN_GROUP]
    out["by_chapter"] = dict(Counter(e["chapter"] for e in entries))

# 2. נושאים לחזרה (טעות שחוזרת): 3 ומעלה מתוך 10 הרישומים האחרונים בפרק, רק "לא הצלחתי"
repeat = []
by_ch = defaultdict(list)
for e in sorted(entries, key=lambda e: e["date"]): by_ch[e["chapter"]].append(e)
for ch, es in by_ch.items():
    last = [e for e in es[-10:] if e["status"].startswith("לא הצלחתי")]
    for code, n in Counter(e["code_only"] for e in last if e["code_only"]).items():
        if n >= 3: repeat.append({"chapter": ch, "code": code, "count": n, "of_last": len(es[-10:])})
out["repeat_flags"] = repeat

# 3. שאלות ששורפות זמן: 3 שאלות לפחות מאותו קוד עם יותר מ-2 דקות
slow = Counter(e["code_only"] for e in entries if e["code_only"] and (secs(e["time"]) or 0) > 120)
out["slow_flags"] = [{"code": c, "count": n} for c, n in slow.items() if n >= 3]

# 4. חזרות: מתי החזרה הבאה, ומה נכשל פעמיים
due, failed_twice, solved = [], Counter(), 0
for e in entries:
    start = day(e["date"])
    if not start: continue
    streak, last_fail, last_ok, fails = 0, start, None, 0
    for part in [p for p in re.split(r"[;,]", e["reviews"]) if p.strip() and p.strip() not in ("-", "–")]:
        d = day(part)
        if not d: bad.append("%s · %s: חזרה בלי תאריך תקין: '%s'" % (e["chapter"], e["id"], part.strip())); continue
        if "לא הצליח" in part: streak, last_fail, fails = 0, d, fails + 1
        elif "הצליח" in part: streak, last_ok = streak + 1, d
    if fails >= 2: failed_twice[(e["chapter"], e["code_only"])] += 1
    if streak >= 2 or e["state"].startswith("פתורה"):
        solved += 1; continue
    nxt = last_fail + dt.timedelta(days=2) if streak == 0 else last_ok + dt.timedelta(days=7)
    if nxt <= today:
        due.append({"chapter": e["chapter"], "id": e["id"], "code": e["code_only"], "review": streak + 1,
                    "due": nxt.isoformat(), "late_days": (today - nxt).days})
out["due_reviews"] = sorted(due, key=lambda x: x["due"])
out["due_minutes_estimate"] = 5 * len(due)
out["failed_twice"] = [{"chapter": k[0], "code": k[1], "entries": v} for k, v in failed_twice.items()]
out["solved"] = solved
out["missing_fields"] = ["%s · %s · %s" % (e["chapter"], e["id"], e["date"]) for e in entries
                         if not e["code_only"] or not e["etype"] or not e["status"] or not e["reason"]]
out["format_problems"] = bad
sys.stdout.buffer.write(json.dumps(out, ensure_ascii=False, indent=1).encode("utf-8"))
