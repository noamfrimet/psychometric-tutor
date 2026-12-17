# רישיון: CC BY-NC 4.0, https://creativecommons.org/licenses/by-nc/4.0/deed.he . קרדיט: https://github.com/noamfrimet
# simulation.py - ניתוח סימולציה: בדיקה מול המפתח, ניתוח לפי סוג, זמנים, ציונים משוקללים ואומדן.
# עצמאי, Python 3.8 ומעלה. הטבלאות לא כתובות בתוכו: הן שונות מבחינה לבחינה, והמשתמש מביא אותן.
# הרצה ראשונה: domain_scores=None. הרצה שנייה: עם הציונים (50-150) שהמשתמש קרא בטבלה של אותה בחינה.
import json, re, sys

REQUEST = dict(
    exam="",                  # שם הבחינה כפי שהמשתמש קורא לה
    official=True,            # בחינה של המרכז הארצי (True) או סימולציה של קורס או אתר (False)
    timed=True,               # האם נעשתה בזמן (רק משלב הזמן)
    chapters=[                # לפי סדר הפתרון, בלי פרק הפיילוט
        dict(domain="מילולי", answers="", key="",          # ספרות 1-4; "0" = לא ענה
             guessed=[], not_reached=[], concentration=[],  # מספרי שאלות: ניחוש, לא הגיע, טעות ריכוז
             minutes_left=None,                             # דקות שנשארו בסוף הפרק
             times="",                                      # לא חובה: "1=0:40, 2=1:35, 5=4:30, 3=5:20"
             types={}),                                     # למשל {"אנלוגיות": (1, 6), "הבנה והסקה": (7, 17)}; סוג בשני מקומות: {"שאלות ובעיות": [(1, 8), (13, 20)]}
    ],
    domain_scores=None,       # {"מילולי": __, "כמותי": __}
    table="",                 # לא חובה: טבלת ההמרה של אותה בחינה, "101-106=510-535; 106.5-112=536-560"
)
EXPECTED_LEN = {"מילולי": 23, "כמותי": 20}
PACE = {"מילולי": 52, "כמותי": 60}       # שניות לשאלה בממוצע: 20 דקות לפרק


def ranges(v):
    # טווח אחד (lo, hi), או רשימה של טווחים לסוג שמופיע בשני מקומות בפרק
    if len(v) == 2 and all(isinstance(x, int) for x in v): return [tuple(v)]
    return [tuple(x) for x in v]


def qs_of(v):
    return sorted({q for lo, hi in ranges(v) for q in range(lo, hi + 1)})


def check_chapter(c):
    p = []
    a, k = c["answers"], c["key"]
    if len(a) != len(k): p.append("אורך התשובות (%d) שונה מאורך המפתח (%d)" % (len(a), len(k)))
    if c["domain"] in EXPECTED_LEN and len(k) != EXPECTED_LEN[c["domain"]]:
        p.append("במפתח %d תשובות, צפוי %d: לבדוק את ההעתקה" % (len(k), EXPECTED_LEN[c["domain"]]))
    if set(a) - set("01234"): p.append("בתשובות יש תווים שאינם 0-4")
    if set(k) - set("1234"): p.append("במפתח יש תווים שאינם 1-4")
    for q in c["guessed"] + c["not_reached"] + c["concentration"]:
        if not 1 <= q <= len(k): p.append("מספר שאלה %d מחוץ לטווח" % q)
    for t, v in c["types"].items():
        try: rs = ranges(v)
        except (TypeError, ValueError): p.append("טווח לא תקין לסוג '%s'" % t); continue
        for lo, hi in rs:
            if not 1 <= lo <= hi <= len(k): p.append("טווח לא תקין לסוג '%s'" % t)
    return p


def shifts(a, k):
    # רצף של 5 תשובות לפחות שזהה למפתח בהזזה של שורה, ורובו שגוי במקום שבו סומן
    out = []
    for d, name in ((1, "הבאה"), (-1, "הקודמת")):
        run = []
        for i in range(len(a) + 1):
            if i < len(a) and 0 <= i + d < len(k) and a[i] != "0" and a[i] == k[i + d]:
                run.append(i); continue
            if len(run) >= 5 and sum(a[j] != k[j] for j in run) >= 4:
                out.append("ייתכן שהסימון זז בשורה: תשובות %d-%d זהות למפתח של השאלה %s" % (run[0] + 1, run[-1] + 1, name))
            run = []
    return out


def times(s, c):
    total, order, prev = {}, [], 0
    for part in s.split(","):
        if not part.strip(): continue
        m = re.match(r"^\s*(\d+)\s*=\s*(\d+):([0-5]\d)\s*$", part)
        if not m: return {"error": "רישום זמן לא תקין: '%s'. הצורה: 4=3:25" % part.strip()}
        n, t = int(m.group(1)), int(m.group(2)) * 60 + int(m.group(3))
        if t < prev: return {"error": "הזמן של שאלה %d קטן מהזמן שלפניו: הרישום חייב להיות לפי סדר הפתרון" % n}
        if n not in total: total[n] = 0; order.append(n)
        total[n] += t - prev; prev = t
    if not order: return {}
    avg = prev / len(order)
    res = {"per_question": {n: "%d:%02d" % (total[n] // 60, total[n] % 60) for n in sorted(order)},
           "slow": [n for n in sorted(order) if total[n] > 1.5 * avg or total[n] > 120],
           "total": "%d:%02d" % (prev // 60, prev % 60), "avg_sec": round(avg),
           "pace_sec": PACE.get(c["domain"])}
    res["missing"] = [q for q in range(1, len(c["key"]) + 1) if q not in total]
    by_type = {}
    for t, v in c["types"].items():
        qs = [q for q in qs_of(v) if q in total]
        if qs: by_type[t] = {"sec": sum(total[q] for q in qs), "avg_sec": round(sum(total[q] for q in qs) / len(qs))}
    res["by_type"] = by_type
    return res


def analyze(c):
    a, k = c["answers"], c["key"]
    n = min(len(a), len(k))
    r = {"n": len(k), "correct": 0, "blank": [], "wrong_solved": [], "wrong_guessed": [],
         "right_guessed": [], "not_reached_lost": [], "concentration_lost": []}
    for i in range(n):
        q, ok = i + 1, a[i] == k[i]
        r["correct"] += ok
        if a[i] == "0": r["blank"].append(q)
        if not ok and q in c["concentration"]: r["concentration_lost"].append(q)
        if q in c["not_reached"]:
            if not ok: r["not_reached_lost"].append(q)
        elif q in c["guessed"]:
            (r["right_guessed"] if ok else r["wrong_guessed"]).append(q)
        elif not ok:
            r["wrong_solved"].append(q)
    by_type = {}
    for t, v in c["types"].items():
        qs = [q for q in qs_of(v) if q not in c["not_reached"] and q <= n]   # שאלות שלא הגיע אליהן לא מעידות על קושי
        if len(qs) < 9:
            by_type[t] = {"all": "%d/%d" % (sum(a[q - 1] == k[q - 1] for q in qs), len(qs))}; continue
        third = len(qs) // 3
        parts = {"first": qs[:third], "middle": qs[third:len(qs) - third], "last": qs[len(qs) - third:]}
        by_type[t] = {p: "%d/%d" % (sum(a[q - 1] == k[q - 1] for q in v), len(v)) for p, v in parts.items() if v}
    r["by_type"] = by_type
    r["minutes_left"] = c["minutes_left"]
    r["shift_warnings"] = shifts(a, k)
    if c.get("times"): r["times"] = times(c["times"], c)
    return r


def main_issue(res, chapters):
    if not any(c["guessed"] or c["not_reached"] for c in chapters):
        return "אין סימוני ניחוש או 'לא הגעתי': אי אפשר להפריד בין זמן לדיוק"
    time_lost = sum(len(r["not_reached_lost"]) + len(r["wrong_guessed"]) for r in res)
    acc_lost = sum(len(r["wrong_solved"]) for r in res)
    if time_lost == acc_lost == 0: return "לא הלכו נקודות"
    if time_lost > acc_lost: return "יותר נקודות הלכו על שאלות שלא הגיע אליהן או ניחש (מרמז על זמן)"
    if acc_lost > time_lost: return "יותר נקודות הלכו על שאלות שפתר בביטחון (מרמז על דיוק)"
    return "שוויון: גם זמן וגם דיוק"


def num(x):
    return ("%.2f" % x).rstrip("0").rstrip(".")


def span(s):
    p = [float(t) for t in re.findall(r"\d+(?:\.\d+)?", s)]
    if len(p) not in (1, 2): raise ValueError("טווח לא תקין בטבלה: '%s'" % s)
    return min(p), max(p)


def read_table(s, problems):
    rows = []
    for part in s.split(";"):
        if not part.strip(): continue
        if part.count("=") != 1: problems.append("שורה לא תקינה בטבלה: '%s'" % part.strip()); continue
        x, y = part.split("=")
        try: rows.append(span(x) + span(y))
        except ValueError as e: problems.append(str(e))
    rows.sort()
    for p, q in zip(rows, rows[1:]):
        if q[0] <= p[1] or q[2] <= p[3]:
            problems.append("הטווחים %s ו-%s חופפים או לא עולים: כנראה טעות בהעתקת הטבלה" % (num(p[0]), num(q[0])))
    for lo, hi, g1, g2 in rows:
        if lo < 50 or hi > 150 or g1 < 200 or g2 > 800:
            problems.append("ערך מחוץ לגבולות (50-150 או 200-800) בשורה %s-%s" % (num(lo), num(hi)))
        if lo == 50 and g1 != 200: problems.append("משוקלל 50 אמור להתאים ל-200: לבדוק את ההעתקה")
        if hi == 150 and g2 != 800: problems.append("משוקלל 150 אמור להתאים ל-800: לבדוק את ההעתקה")
    return rows


def lookup(x, rows):
    for lo, hi, g1, g2 in rows:
        if lo <= x <= hi:
            return "%s-%s" % (num(g1), num(g2)) if g1 != g2 else num(g1)
    below = [r for r in rows if r[1] < x]
    above = [r for r in rows if r[0] > x]
    if below and above and above[0][0] - below[-1][1] <= 0.5:   # בין שתי שורות: מציגים את שתיהן, לא מעגלים
        b, u = below[-1], above[0]
        return "בין שתי שורות: %s-%s או %s-%s" % (num(b[2]), num(b[3]), num(u[2]), num(u[3]))
    return "אין שורה מתאימה בטבלה שנמסרה"


r = REQUEST
out = {"exam": r["exam"], "official": r["official"], "timed": r["timed"], "problems": [], "chapters": [], "raw": {}, "raw_without_concentration": {}}
for i, c in enumerate(r["chapters"], 1):
    for key, dflt in (("guessed", []), ("not_reached", []), ("concentration", []), ("types", {}), ("minutes_left", None), ("times", "")):
        c.setdefault(key, dflt)
    out["problems"] += ["פרק %d: %s" % (i, x) for x in check_chapter(c)]
    res = analyze(c); res["chapter"] = i; res["domain"] = c["domain"]
    if "times" in res and "error" in res["times"]: out["problems"].append("פרק %d: %s" % (i, res["times"]["error"]))
    out["chapters"].append(res)
    d = c["domain"]
    out["raw"][d] = out["raw"].get(d, 0) + res["correct"]
    out["raw_without_concentration"][d] = out["raw_without_concentration"].get(d, 0) + res["correct"] + len(res["concentration_lost"])
if out["chapters"]: out["main_issue"] = main_issue(out["chapters"], r["chapters"])
out["percent"] = {d: round(100 * cnt / sum(len(c["key"]) for c in r["chapters"] if c["domain"] == d) ) for d, cnt in out["raw"].items()
                  if sum(len(c["key"]) for c in r["chapters"] if c["domain"] == d)}
full = all(sum(1 for c in r["chapters"] if c["domain"] == d) == 2 for d in ("מילולי", "כמותי"))
if not full: out["note_estimate"] = "אין שני פרקים מכל תחום: אין אומדן ציון, רק אחוז נכונות"
ds = r["domain_scores"]
if ds:
    for d, v in ds.items():
        if not 50 <= v <= 150: out["problems"].append("ציון %s %s מחוץ ל-50-150: לבדוק את השורה בטבלה" % (d, num(v)))
    if "מילולי" in ds and "כמותי" in ds and full:
        V, Q = ds["מילולי"], ds["כמותי"]
        w = {"דו-תחומי": (V + Q) / 2, "דגש מילולי": (3 * V + Q) / 4, "דגש כמותי": (3 * Q + V) / 4}   # מדויק, בלי עיגול
        out["weighted"] = {k2: num(v2) for k2, v2 in w.items()}
        if r["table"]:
            rows = read_table(r["table"], out["problems"])
            if rows: out["general_range"] = {k2: lookup(v2, rows) for k2, v2 in w.items()}
        else:
            out["general_range"] = "בלי טבלת ההמרה של אותה בחינה אין טווח לציון הכללי"
out["note"] = "אומדן בלבד, לא ציון רשמי. האומדן לא כולל את מטלת הכתיבה."
if not r["timed"]: out["note"] += " הבחינה נעשתה בלי זמן, ולכן האומדן גבוה מהמצב בתנאי בחינה."
if not r["official"]: out["note"] += " לא של המרכז הארצי."
sys.stdout.buffer.write(json.dumps(out, ensure_ascii=False, indent=1).encode("utf-8"))
