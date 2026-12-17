# רישיון: CC BY-NC 4.0, https://creativecommons.org/licenses/by-nc/4.0/deed.he . קרדיט: https://github.com/noamfrimet
# schedule.py - לוח זמנים לימים הקרובים, לפי השלב, הזמינות, הקובץ האישי והמלצות החזרה.
# עצמאי, Python 3.8 ומעלה. משנים רק את REQUEST ומריצים שוב. לא עורכים את הפלט ביד.
import json, re, sys, datetime as dt

REQUEST = dict(
    start=None,                     # None = היום; אפשר "2026-12-17"
    exam_date="2027-03-01",
    stage=2,                        # שלב 0-5 (שלד הלימוד)
    time_stage=True,                # האם המשתמש כבר ב"שלב הזמן"
    availability={"ראשון": 90, "שלישי": 60, "חמישי": 90, "שבת": 240},   # דקות לכל יום בשבוע
    weak=["כמותי"],                 # תחום חלש: "מילולי" או "כמותי"; אפשר ריק
    days=7,                         # לכמה ימים בונים
    due_reviews=0,                  # מספר החזרות שהגיע זמנן (מ-patterns.py)
    focus=[],                       # נושאים לחזרה: [{"topic": "ג-9 – צורות מורכבות", "reason": "3 מתוך 4 האחרונות", "slow": False, "errors": True}]
    lessons=[],                     # שלושת הלקחים מהתחקיר האחרון
    debrief="same_day",             # "same_day" או "next_day"
)
DAYS = ["שני", "שלישי", "רביעי", "חמישי", "שישי", "שבת", "ראשון"]   # הסדר של weekday() בפייתון
SIM_MIN = 140                       # כתיבה 30 + 5 פרקים x 20 (כולל פרק בתפקיד הפיילוט) + הפסקה קצרה
DEBRIEF_MIN = 100                   # תחקיר; סימולציה ותחקיר באותו יום: בערך 4 שעות
VOCAB, REVIEW_PER_Q, BLOCK = 15, 5, 45

r = REQUEST
start = dt.date.fromisoformat(r["start"]) if r["start"] else dt.date.today()
exam = dt.date.fromisoformat(r["exam_date"])
weekly_hours = sum(r["availability"].values()) / 60
weak = [d for d in r["weak"] if d in ("מילולי", "כמותי")]
# יעד לחלוקת זמן התרגול: התחום החלש מקבל יותר, אבל התחום השני לא יורד מכ-40%
TARGET = {"מילולי": 0.5, "כמותי": 0.5}
if len(weak) == 1:
    TARGET = {weak[0]: 0.6, ("כמותי" if weak[0] == "מילולי" else "מילולי"): 0.4}
MIN_SHARE = 0.30                    # פחות מזה לתחום אחד: הערה ב-notes
practice = {"מילולי": 0, "כמותי": 0}
notes = []


def pick():
    # התחום שהכי רחוק מהיעד המצטבר; בשוויון, התחום החלש
    return min(TARGET, key=lambda d: (practice[d] / TARGET[d], d not in weak))


def domain_of(topic):
    m = re.match(r"\s*([א-ת]+)-\d+", topic)
    if not m: return None
    return "מילולי" if m.group(1) in ("אנ", "הב", "קר") else ("כמותי" if m.group(1) in ("א", "ב", "ג", "ד") else None)

rest = None
if len([m for m in r["availability"].values() if m > 0]) == 7:
    rest = min(r["availability"], key=lambda k: r["availability"][k])
    notes.append("אין יום מנוחה בזמינות: הוגדר יום %s כיום מנוחה" % rest)

days = []
for i in range(r["days"]):
    d = start + dt.timedelta(days=i)
    if d >= exam: break
    name = DAYS[d.weekday()]
    mins = 0 if name == rest else r["availability"].get(name, 0)
    days.append({"date": d.isoformat(), "day": name, "to_exam": (exam - d).days, "minutes": mins, "blocks": []})
study = [x for x in days if x["minutes"] > 0 and x["to_exam"] > 2]

# סימולציות: רק משלב הזמן, משלב 3 ומעלה, לא יותר מאחת ביום, במרתון לא בימים רצופים
sims_wanted = 0
if r["time_stage"] and r["stage"] >= 3:
    if r["stage"] == 3: sims_wanted = 1
    elif r["stage"] == 4: sims_wanted = 1 if weekly_hours < 10 else (2 if weekly_hours <= 15 else 3)
    elif r["stage"] == 5: sims_wanted = 1          # האחרונה: 2-4 ימים לפני הבחינה
    sims_wanted = sims_wanted * max(1, round(r["days"] / 7))
elif r["stage"] >= 3:
    notes.append("עוד לא בשלב הזמן: אין סימולציה בזמן בלוח")
need = SIM_MIN + (DEBRIEF_MIN if r["debrief"] == "same_day" else 15)
cands = [x for x in study if x["minutes"] >= need and (r["stage"] != 5 or 2 <= x["to_exam"] <= 4)]
sim_days = []
for x in sorted(cands, key=lambda x: -x["minutes"]):
    if len(sim_days) >= sims_wanted: break
    dd = dt.date.fromisoformat(x["date"])
    if any(abs((dd - dt.date.fromisoformat(s["date"])).days) < 2 for s in sim_days): continue
    sim_days.append(x)
if sims_wanted and len(sim_days) < sims_wanted:
    notes.append("אין מספיק ימים עם %d דקות לסימולציה%s: הצע פרקים בודדים בזמן" % (need, " ותחקיר" if r["debrief"] == "same_day" else ""))
for x in sim_days:
    x["blocks"].append(("סימולציה מלאה בזמן (כתיבה + 5 פרקים)", SIM_MIN))
    if r["debrief"] == "same_day":
        x["blocks"].append(("מנוחה קצרה ואז תחקיר", DEBRIEF_MIN))
    else:
        after = [y for y in study if y["date"] > x["date"] and y not in sim_days]
        if after:
            m = min(DEBRIEF_MIN, max(45, after[0]["minutes"] - VOCAB))
            after[0]["blocks"].append(("תחקיר הסימולציה" + ("" if m == DEBRIEF_MIN else " (חלק ראשון)"), m))
        else: notes.append("אין יום לימוד אחרי הסימולציה לתחקיר: בתחילת הלוח הבא")

others = [x for x in study if x not in sim_days]
# חזרות שהגיע זמנן: 5 דקות לשאלה, עד 40 דקות ביום, מהיום הראשון
left_q = r["due_reviews"]
for x in others:
    if left_q <= 0: break
    q = min(left_q, 8, max(1, (x["minutes"] - VOCAB) // REVIEW_PER_Q))
    x["blocks"].append(("חזרה על %d שאלות מהקובץ" % q, q * REVIEW_PER_Q)); left_q -= q
if left_q > 0: notes.append("%d חזרות לא נכנסו ללוח" % left_q)

# נושאים לחזרה: בלי זמן קודם; תרגול בזמן רק בשלב הזמן, ביום אחר; ביום שבו נשאר הכי הרבה זמן
def free(x): return x["minutes"] - VOCAB - sum(b[1] for b in x["blocks"])
for f in r["focus"]:
    if not others: break
    x = max(others, key=free)
    fd = domain_of(f["topic"])
    if f.get("errors", True) or not r["time_stage"]:
        x["blocks"].append(("%s: חזרה על השיטה + 8-10 שאלות, בלי זמן (%s)" % (f["topic"], f.get("reason", "")), 40))
        if fd: practice[fd] += 40
    else: x = None
    if f.get("slow") and r["time_stage"]:
        later = [y for y in others if y is not x and (x is None or y["date"] > x["date"])]
        if later:
            max(later, key=free)["blocks"].append(("%s: 8-10 שאלות עם זמן ליד כל שאלה (%s)" % (f["topic"], f.get("reason", "")), 30))
            if fd: practice[fd] += 30
        else: notes.append("%s: התרגול בזמן יבוא בלוח הבא" % f["topic"])

# כתיבה ופרקים לפי השלב
if r["stage"] == 0 and others:
    # אבחון: כל פרק בלי זמן ועם בדיקה מקבל בלוק משלו, ביום הראשון שיש בו מספיק זמן (אפשר גם באותו יום)
    for task, m in (("אבחון: פרק מילולי בלי זמן, ובדיקה (או בחינה מלאה בלי זמן)", 60),
                    ("אבחון: פרק כמותי בלי זמן, ובדיקה", 60), ("מטלת כתיבה ראשונה", 30)):
        fit = [y for y in others if free(y) >= m]
        if fit: fit[0]["blocks"].append((task, m))
        else: notes.append("%s: אין יום עם %d דקות פנויות; לפצל לשני ימים או להעביר ללוח הבא" % (task, m))
    notes.append("שלב 0: חוץ מהאבחון, הכתיבה ואוצר המילים אין בלוקי תרגול, עד שיודעים מה חלש")
elif 1 <= r["stage"] <= 3 and others:
    e = max(others, key=free)
    if free(e) < 30: notes.append("אין יום עם 30 דקות פנויות למטלת כתיבה")
    else: e["blocks"].append(("מטלת כתיבה" + (" בזמן (30 דקות)" if r["time_stage"] else ""), 30))
for x in days:
    if x["to_exam"] == 1 or x["minutes"] == 0:
        x["blocks"] = [] if x["minutes"] == 0 or x["to_exam"] == 1 else x["blocks"]
        if x["to_exam"] == 1: x["blocks"] = [("יום לפני הבחינה: לא לומדים", 0)]
        continue
    if x["to_exam"] == 2:
        x["blocks"] = [("חזרה קלה על הלקחים, בלי חומר חדש", min(45, x["minutes"]))]; continue
    if x not in sim_days or x["minutes"] - sum(b[1] for b in x["blocks"]) >= VOCAB:   # ביום סימולציה רק אם נשאר זמן
        x["blocks"].insert(0, ("אוצר מילים" + (" (רק חזרה)" if r["stage"] >= 4 else ""), min(VOCAB, x["minutes"])))
    left = x["minutes"] - sum(b[1] for b in x["blocks"])
    if left < 0: notes.append("%s: המשימות חורגות מהזמן הפנוי; קודם חזרות, אחר כך נושאים לחזרה" % x["date"]); left = 0
    if x in sim_days or r["stage"] == 0: continue
    # כל בלוק תרגול הולך לתחום שהכי רחוק מהיעד המצטבר, כך שגם התחום החזק מקבל בלוקים מלאים
    if r["time_stage"] and r["stage"] >= 2 and left >= 40:
        dom = pick(); practice[dom] += 40
        x["blocks"].append(("פרק %s בזמן (20 דקות) ובדיקה" % dom, 40)); left -= 40
    while left >= 15:
        b = min(BLOCK, left); dom = pick(); practice[dom] += b
        x["blocks"].append(("תרגול %s%s" % (dom, "" if r["time_stage"] else ", בלי זמן"), b))
        left -= b
total = sum(practice.values())
share = {d: round(100 * m / total) for d, m in practice.items()} if total else {}
if others and r["stage"] > 0 and total:
    for d, m in practice.items():
        if m < MIN_SHARE * total:
            notes.append("תחום %s קיבל רק %d%% מזמן התרגול (פחות מ-30%%): להוסיף לו זמן, או להגיד למשתמש" % (d, share[d]))
    if len(weak) == 1 and practice[weak[0]] < max(practice.values()):
        notes.append("התחום החלש קיבל פחות זמן תרגול")
out = {"lessons": r["lessons"], "weekly_hours": round(weekly_hours, 1),
       "schedule": [dict(x, blocks=x["blocks"]) for x in days if x["blocks"]],
       "practice_minutes": practice, "practice_share_pct": share, "target_share_pct": {d: round(100 * v) for d, v in TARGET.items()},
       "notes": notes}
sys.stdout.buffer.write(json.dumps(out, ensure_ascii=False, indent=1).encode("utf-8"))
