# רישיון: CC BY-NC 4.0, https://creativecommons.org/licenses/by-nc/4.0/deed.he . קרדיט: https://github.com/noamfrimet
import json, sys, datetime as dt

REQUEST = dict(
    today=None,               # None = take today's date from the system; or "2026-12-17"
    exam_date=None,           # "2027-04-01" or None
    start_date=None,          # day the user started studying; None = today
    weeks_if_no_date=12,      # assumption when there is no exam date (say it is an assumption)
    hours_per_week=None,      # None if the user skipped
    retaker=False,
    old_format=False,         # True if the previous exam was the old format (with English)
    current_general=None,     # latest estimate on 200-800, or None
    target_general=None,
    target_kind="כללי",       # "כללי" / "בדגש כמותי" / "בדגש מילולי"
)

# rows of the stage-length table: (name, max weeks of preparation, share of stages 1-2, stage 3, stage 4, stage 5 days, full simulations)
ROWS = [
    ("בערך חודש",       6.5,  0.45, 0.10, 0.35, 2.5, "4-6"),
    ("בערך חודשיים",    11, 0.50, 0.15, 0.30, 3.5, "6-9"),
    ("בערך 3 חודשים",   15, 0.50, 0.15, 0.30, 4.0, "10-13"),
    ("בערך 4 חודשים",   22, 0.55, 0.12, 0.28, 6.0, "12-16"),
    ("6 חודשים ומעלה",  999, 0.65, 0.10, 0.25, 7.0, "14-20"),
]
STAGE0_DAYS = 2

def d(s):
    return dt.date.fromisoformat(s) if s else None

def plan(r):
    today = d(r["today"]) or dt.date.today()
    start = d(r["start_date"]) or today
    if r["exam_date"]:
        exam = d(r["exam_date"]); source = "from date"
    else:
        exam = today + dt.timedelta(weeks=r["weeks_if_no_date"]); source = "assumed: no exam date"
    if (exam - today).days <= 0:
        return {"note": "exam date has passed: ask for the next date"}
    total_days = max((exam - start).days, 1)
    left_days = (exam - today).days
    elapsed_pct = round(100 * (total_days - left_days) / total_days)
    weeks_total = total_days / 7
    i = next(k for k, row in enumerate(ROWS) if weeks_total < row[1])
    hours = r["hours_per_week"]
    notes = []
    if hours is not None and hours < 8 and i > 0:
        i -= 1; notes.append("under 8 hours a week: using the row of one shorter period")
    name, _, s12, s3, s4, s5_days, sims = ROWS[i]
    if r["retaker"]:
        freed = max(s12 - 0.40, 0); s12 -= freed; s3 += freed / 2; s4 += freed / 2
        notes.append("retaker: stages 1-2 about 35-45%, focused on topics with mistakes")
    rest = total_days - STAGE0_DAYS - s5_days
    if rest < 7:                                         # about two weeks or less: no full plan
        out = {"today": today.isoformat(), "exam": exam.isoformat(), "weeks_left": round(left_days / 7, 1),
               "plan": "short: 1-2 days diagnostic, focused practice on known mistakes, 1-2 full simulations at most, light last days"}
        if left_days < 28: out["note"] = "less than 4 weeks: big changes are unlikely"
        return out
    norm = s12 + s3 + s4
    days = {"0": STAGE0_DAYS, "1-2": rest * s12 / norm, "3": rest * s3 / norm, "4": rest * s4 / norm, "5": s5_days}
    if name == "6 חודשים ומעלה" and days["4"] > 42:          # marathon at most 5-6 weeks
        days["1-2"] += days["4"] - 42; days["4"] = 42
    if name != "בערך חודש" and days["4"] < 14:              # marathon not under two weeks
        need = 14 - days["4"]; take = min(need, days["1-2"] - 7)
        if take > 0: days["1-2"] -= take; days["4"] += take
    # expected stage by elapsed share; marathon not before ~55% of the time
    passed = total_days - left_days; acc = 0; expected = "5"
    for k in ["0", "1-2", "3", "4", "5"]:
        acc += days[k]
        if passed < acc:
            expected = k; break
    if expected == "4" and elapsed_pct < 55:
        expected = "3"
    out = {
        "today": today.isoformat(), "exam": exam.isoformat(), "exam_source": source,
        "weeks_left": round(left_days / 7, 1), "prep_weeks_total": round(weeks_total, 1),
        "elapsed_pct": elapsed_pct, "table_row": name, "expected_stage": expected,
        "stage_weeks": {k: round(v / 7, 1) for k, v in days.items()},
    }
    per_week = 3
    if hours is not None:
        out["total_hours_left"] = round(left_days / 7 * hours)
        per_week = 1 if hours < 10 else (2 if hours <= 15 else 3)
        out["max_sims_per_week_in_marathon"] = per_week
    # how many full simulations fit: marathon weeks x weekly cap, + 1 in stage 3, + the last one in stage 5
    feasible = int(days["4"] / 7 * per_week) + 2
    lo, hi = (int(x) for x in sims.split("-"))
    if feasible < lo:
        out["full_simulations_total"] = "up to %d" % feasible
        notes.append("table range %s does not fit the hours and marathon length: at most about %d" % (sims, feasible))
    elif feasible < hi:
        out["full_simulations_total"] = "%d-%d" % (lo, feasible) if feasible > lo else str(lo)
    else:
        out["full_simulations_total"] = sims
    # honest target check
    if r["target_general"] is None:
        out["gap"] = "no target"
    elif r["target_kind"] != "כללי":
        out["gap"] = "oriented target: do not compare with a general score; explain the weights in words"
    elif r["old_format"] and r["current_general"] is not None:
        out["gap"] = "old-format general score includes English: do not compute a gap; use domain scores as a rough reference"
    elif r["current_general"] is None:
        out["gap"] = "no estimate yet: suggest a diagnostic"
    else:
        g = r["target_general"] - r["current_general"]
        out["gap"] = g if g > 0 else "at or above target"
    if left_days < 28:
        notes.append("less than 4 weeks: big changes are unlikely")
    out["notes"] = notes
    return out

sys.stdout.buffer.write(json.dumps(plan(REQUEST), ensure_ascii=False, indent=1).encode("utf-8"))
