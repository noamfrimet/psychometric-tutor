# רישיון: CC BY-NC 4.0, https://creativecommons.org/licenses/by-nc/4.0/deed.he . קרדיט: https://github.com/noamfrimet
"""quant.py – כלי עזר לחלק החשיבה הכמותית: בדיקת תוצאה מול ארבע תשובות, הגרלת מיקום לתשובה הנכונה, ומדידת זמן.
עצמאי. עובד עם Python 3.8 ומעלה, בלי ספריות נוספות. ביטויים עם משתנים נבדקים בהצבת מספרים.

שימוש:
  python quant.py time
      מדפיס את השעה עכשיו (לתחילת סבב ולסופו).
  python quant.py elapsed 14:02:10 14:19:45
      מחשב כמה זמן עבר בין שתי שעות.
  python quant.py positions 5
      מגריל מיקום (1-4) לתשובה הנכונה בכל אחת מ-5 שאלות. בסבב של עד 8 שאלות אותו מיקום לא חוזר
      יותר מפעמיים. בסבב ארוך יותר: לא יותר מרבע מהשאלות (מעוגל למעלה).
  python quant.py check "התוצאה" "תשובה1" "תשובה2" "תשובה3" "תשובה4" [--vars x,y] [--cond "x>0; y>0"] [--int]
      משווה את התוצאה שחישבת לכל אחת מארבע התשובות. התוצאה והתשובות יכולות להיות מספרים
      (3/4, 2*sqrt(3), 6√5, 33⅓, 12.5, 25%) או ביטויים במשתנים (x^2-1, (x+1)(x-1), 2xy, 2πr).
      --vars: שמות המשתנים. --cond: תנאים על המשתנים (חיובי, שלילי וכו'). --int: המשתנים שלמים.
      הפלט: אילו תשובות שוות לתוצאה. אם אף תשובה לא שווה, או שיותר מאחת שווה, הפלט אומר את זה.
      תשובה שהסקריפט לא הצליח לקרוא מסומנת "לא נקרא – כתוב מחדש", ולא נספרת כ"שונה".
  python quant.py must "טענה1" "טענה2" "טענה3" "טענה4" --vars x,y [--cond "x<y; y<0"] [--int]
      לשאלות "בהכרח": בודק כל טענה על אלפי ערכים שמקיימים את התנאים (כולל 0, 1, -1, שברים ומשתנים שווים),
      ומדפיס לכל טענה אם היא התקיימה בכל הערכים, או דוגמה נגדית. טענה כותבים כביטוי אמת, למשל "x/y>1",
      "even(x*y)" (זוגי), "isint(x**2)" (שלם). פלט "בכל הערכים" הוא חיפוש, לא הוכחה: את הנימוק כותבים בהסבר.

כתיבת ביטויים: חזקה ^ או **, שורש sqrt(..) או √, פאי pi או π, כפל * (אפשר גם בלי: 2x, xy, 6√5, x(x+1)), חילוק /.
שבר מעורב: 33⅓ (גם ½, ⅔, ¼, ¾). אחוז: 25% נקרא כ-0.25. שארית: 8^6 % 10 (כשאחרי % בא מספר, זו שארית).
אחוז ממשתנה: 20%*x. פונקציות: sqrt, abs, min, max, Fraction, isint, even.
תנאים (--cond): מפרידים ב-; או בפסיק (פסיק בתוך סוגריים לא מפריד). אפשר גם לכתוב --cond כמה פעמים.
"""

import sys, random, re, math, datetime, itertools
from fractions import Fraction

try:  # עברית תקינה גם בחלון פקודות של Windows
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def now():
    return datetime.datetime.now().strftime("%H:%M:%S")


def parse_time(s):
    parts = [int(p) for p in s.split(":")]
    while len(parts) < 3:
        parts.append(0)
    return parts[0] * 3600 + parts[1] * 60 + parts[2]


def elapsed(a, b):
    d = parse_time(b) - parse_time(a)
    if d < 0:
        d += 24 * 3600
    return "%d:%02d (דקות:שניות), %d שניות" % (d // 60, d % 60, d)


def positions(n):
    out = []
    counts = {1: 0, 2: 0, 3: 0, 4: 0}
    limit = max(2, -(-n // 4))  # עד 8 שאלות: לכל היותר פעמיים לכל מיקום
    for _ in range(n):
        options = [p for p in (1, 2, 3, 4) if counts[p] < limit and (not out or p != out[-1] or random.random() < 0.25)]
        if not options:
            options = [p for p in (1, 2, 3, 4) if counts[p] < limit] or [1, 2, 3, 4]
        p = random.choice(options)
        counts[p] += 1
        out.append(p)
    return out


def isint(v):
    return abs(v - round(v)) < 1e-9


def even(v):
    return isint(v) and round(v) % 2 == 0


SAFE = {"sqrt": math.sqrt, "pi": math.pi, "abs": abs, "min": min, "max": max,
        "Fraction": Fraction, "isint": isint, "even": even}
FUNCS = {k for k, v in SAFE.items() if callable(v)}
KEYWORDS = {"and", "or", "not", "True", "False"}
FRACS = {"½": "1/2", "⅓": "1/3", "⅔": "2/3", "¼": "1/4", "¾": "3/4"}
TOKEN = re.compile(r"\s+|\d+\.\d+|\d+|\.\d+|[A-Za-z_][A-Za-z_0-9]*|\*\*|//|==|!=|<=|>=|[-+*/%(),<>]")


class ParseError(Exception):
    pass


def split_name(name, known):
    # שם לא מוכר מפורק לשמות מוכרים ולאותיות בודדות: xy -> x y, pir -> pi r
    parts, i = [], 0
    names = sorted((k for k in known if k not in KEYWORDS), key=len, reverse=True)
    while i < len(name):
        if name[i].isdigit():
            j = i
            while j < len(name) and name[j].isdigit():
                j += 1
            parts.append(name[i:j]); i = j
            continue
        for k in names:
            if name.startswith(k, i):
                parts.append(k); i += len(k)
                break
        else:
            parts.append(name[i]); i += 1
    return parts


def normalize(expr, varnames=()):
    e = expr.strip().replace("^", "**").replace("×", "*").replace("·", "*").replace("÷", "/")
    e = e.replace("π", "pi").replace("−", "-").replace("–", "-")
    for ch, fr in FRACS.items():
        e = re.sub(r"(\d+)\s*" + ch, r"(\1+" + fr + ")", e)  # 33⅓ -> (33+1/3)
        e = e.replace(ch, "(" + fr + ")")
    e = re.sub(r"√\s*(\d+(?:\.\d+)?|[A-Za-z])", r"sqrt(\1)", e)  # √5 -> sqrt(5), √x -> sqrt(x)
    e = e.replace("√", "sqrt")  # √(...) -> sqrt(...)
    # אחוז רק כשאין אחריו מספר, שם או סוגריים; "a % b" = שארית
    e = re.sub(r"(\d+(?:\.\d+)?|\))\s*%(?!\s*[\w(])",
               lambda m: ")/100" if m.group(1) == ")" else "(%s/100)" % m.group(1), e)
    known = set(SAFE) | set(varnames) | KEYWORDS
    toks, pos = [], 0
    while pos < len(e):
        m = TOKEN.match(e, pos)
        if not m:
            raise ParseError("תו לא מוכר: %r" % e[pos])
        t = m.group(); pos = m.end()
        if t.isspace():
            continue
        if (t[0].isalpha() or t[0] == "_") and t not in known:
            toks.extend(split_name(t, known))
        else:
            toks.append(t)

    def is_name(t):
        return t[0].isalpha() or t[0] == "_"

    def ends_value(t):
        return t == ")" or t[0].isdigit() or t[0] == "." or (is_name(t) and t not in FUNCS and t not in KEYWORDS)

    def starts_value(t):
        return t == "(" or t[0].isdigit() or t[0] == "." or (is_name(t) and t not in KEYWORDS)

    out = []
    for t in toks:  # כפל סמוי: 2x, xy, 6 sqrt(5), x(x+1), )(
        if out and ends_value(out[-1]) and starts_value(t):
            out.append("*")
        out.append(t)
    return " ".join(out)


def num_eval(expr, env):
    names = dict(SAFE)
    names.update(env)
    try:
        code = compile(normalize(expr, env.keys()), "<expr>", "eval")
    except SyntaxError as ex:
        raise ParseError("כתיב לא תקין: %s" % ex.msg)
    try:
        return eval(code, {"__builtins__": {}}, names)
    except (NameError, TypeError) as ex:
        raise ParseError(str(ex))


def split_conds(texts):
    # מפריד ב-; או בפסיק שלא בתוך סוגריים. --cond יכול להופיע כמה פעמים.
    out = []
    for s in texts:
        depth, cur = 0, ""
        for ch in s:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
            if ch == ";" or (ch == "," and depth == 0):
                out.append(cur); cur = ""
            else:
                cur += ch
        out.append(cur)
    return [c.strip() for c in out if c.strip()]


def conds_readable(conds, varnames):
    ok = True
    for c in conds:
        try:
            compile(normalize(c, varnames), "<cond>", "eval")
        except (SyntaxError, ParseError) as ex:
            print("התנאי \"%s\" לא נקרא – כתוב אותו מחדש (%s)." % (c, ex))
            ok = False
    return ok


def cond_ok(conds, env):
    for c in conds:
        try:
            if not num_eval(c, env):
                return False
        except Exception:
            return False
    return True


def sample_points(varnames, conds, as_int, k=12):
    pts = []
    tries = 0
    while len(pts) < k and tries < 20000:
        tries += 1
        env = {}
        for v in varnames:
            if as_int:
                env[v] = random.randint(-12, 12)
            else:
                env[v] = random.choice([random.uniform(-9, 9), random.randint(-9, 9) + 0.5, random.uniform(0.1, 3)])
        if cond_ok(conds, env):
            pts.append(env)
    return pts


def equal_numeric(a, b):
    try:
        a = complex(a); b = complex(b)
    except Exception:
        return False
    return abs(a - b) <= 1e-9 * max(1.0, abs(a), abs(b))


SKIP = (ZeroDivisionError, ValueError, OverflowError)  # ערך שלא מוגדר בהצבה הזאת (חילוק באפס, שורש של שלילי)


def summary(results):
    unread = [i + 1 for i, r in enumerate(results) if r is None]
    equal = [i + 1 for i, r in enumerate(results) if r]
    if unread:
        print("סיכום: תשובות %s לא נקראו – כתוב אותן מחדש בכתיב של הסקריפט (למשל 6*sqrt(5)) והרץ שוב. "
              "אל תסיק מזה שהן שונות. שוות עד עכשיו: %s." % (unread, equal or "אין"))
    elif len(equal) == 1:
        print("סיכום: בדיוק תשובה אחת שווה לתוצאה – תשובה (%d)." % equal[0])
    elif not equal:
        print("סיכום: אף תשובה לא שווה לתוצאה. אל תבחר את הקרובה ביותר. חזור לנוסח הנעול ולחישוב.")
    else:
        print("סיכום: %d תשובות שוות לתוצאה: %s. השאלה או ההעתקה בעייתית." % (len(equal), equal))


def check(target, options, varnames, conds, as_int):
    results = []
    if not varnames:
        try:
            t = num_eval(target, {})
        except Exception as ex:
            print("התוצאה \"%s\" לא נקראה – כתוב אותה מחדש (%s)." % (target, ex))
            return
        print("התוצאה שחושבה: %s ≈ %.6g" % (target, float(t)))
        for i, o in enumerate(options, 1):
            try:
                v = num_eval(o, {})
                same = equal_numeric(t, v)
                results.append(same)
                print("  תשובה (%d): %s ≈ %.6g  %s" % (i, o, float(v), "← שווה" if same else ""))
            except Exception as ex:
                results.append(None)
                print("  תשובה (%d): %s  [לא נקרא – כתוב מחדש: %s]" % (i, o, ex))
    else:
        if not conds_readable(conds, varnames):
            return
        pts = sample_points(varnames, conds, as_int)
        if len(pts) < 3:
            print("לא נמצאו מספיק ערכים שמקיימים את התנאים. בדוק את --cond.")
            return
        try:
            for env in pts:
                try:
                    num_eval(target, env)
                except SKIP:
                    pass
        except ParseError as ex:
            print("התוצאה \"%s\" לא נקראה – כתוב אותה מחדש (%s)." % (target, ex))
            return
        for i, o in enumerate(options, 1):
            same, bad, err, used = True, None, None, 0
            for env in pts:
                try:
                    if not equal_numeric(num_eval(target, env), num_eval(o, env)):
                        same = False; bad = env; break
                    used += 1
                except SKIP:
                    continue
                except ParseError as ex:
                    err = ex; break
            if err is not None:
                results.append(None)
                print("  תשובה (%d): %s  [לא נקרא – כתוב מחדש: %s]" % (i, o, err))
            elif same and used == 0:
                results.append(None)
                print("  תשובה (%d): %s  [לא נבדק: אין הצבה שבה הביטוי מוגדר]" % (i, o))
            else:
                results.append(same)
                extra = "← שווה (נבדק ב-%d הצבות)" % used if same else "(שונה, למשל ב-%s)" % bad
                print("  תשובה (%d): %s  %s" % (i, o, extra))
    summary(results)


def must_points(varnames, conds, as_int):
    special = [0, 1, -1, 2, -2, 3, -3, 0.5, -0.5, 0.25, -0.25, 1.5, -1.5, 10, -10, 100, -100]
    if as_int:
        special = [v for v in special if v == int(v)] + list(range(-12, 13))
    pts = []
    for combo in itertools.product(special, repeat=len(varnames)):
        env = dict(zip(varnames, combo))
        if cond_ok(conds, env):
            pts.append(env)
    for _ in range(20000):
        env = {}
        for v in varnames:
            env[v] = random.randint(-30, 30) if as_int else random.choice(
                [random.uniform(-20, 20), random.uniform(-1, 1), random.randint(-20, 20)])
        if cond_ok(conds, env):
            pts.append(env)
    return pts


def must(claims, varnames, conds, as_int):
    if not conds_readable(conds, varnames):
        return
    pts = must_points(varnames, conds, as_int)
    if not pts:
        print("לא נמצאו ערכים שמקיימים את התנאים. בדוק את --cond.")
        return
    print("נבדקו %d הצבות שמקיימות את התנאים." % len(pts))
    always, unread = [], []
    for i, c in enumerate(claims, 1):
        bad, err = None, None
        for env in pts:
            try:
                if not num_eval(c, env):
                    bad = env; break
            except SKIP:
                continue
            except ParseError as ex:
                err = ex; break
        if err is not None:
            unread.append(i)
            print("  טענה (%d): %s  [לא נקראה – כתוב מחדש: %s]" % (i, c, err))
        elif bad is None:
            always.append(i)
            print("  טענה (%d): %s  ← התקיימה בכל ההצבות" % (i, c))
        else:
            print("  טענה (%d): %s  ← לא בהכרח. דוגמה נגדית: %s" % (i, c, bad))
    if unread:
        print("סיכום: טענות %s לא נקראו – כתוב אותן מחדש והרץ שוב. התקיימו תמיד עד עכשיו: %s." % (unread, always or "אין"))
    elif len(always) == 1:
        print("סיכום: רק טענה (%d) התקיימה בכל ההצבות. עכשיו נמק אותה." % always[0])
    elif not always:
        print("סיכום: אף טענה לא מתקיימת תמיד. בדוק את התנאים בנוסח הנעול (מנגנון 3 סעיף 4).")
    else:
        print("סיכום: כמה טענות התקיימו תמיד: %s. בדוק את הנוסח או את ניסוח הטענות." % always)


def parse_flags(rest):
    varnames, conds, as_int = [], [], False
    i = 0
    while i < len(rest):
        if rest[i] == "--vars" and i + 1 < len(rest):
            varnames = [v.strip() for v in rest[i + 1].split(",") if v.strip()]; i += 2
        elif rest[i] == "--cond" and i + 1 < len(rest):
            conds.append(rest[i + 1]); i += 2
        elif rest[i] == "--int":
            as_int = True; i += 1
        else:
            i += 1
    return varnames, split_conds(conds), as_int


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return
    cmd = argv[1]
    if cmd == "time":
        print(now())
    elif cmd == "elapsed" and len(argv) >= 4:
        print(elapsed(argv[2], argv[3]))
    elif cmd == "positions":
        n = int(argv[2]) if len(argv) > 2 else 5
        ps = positions(n)
        for i, p in enumerate(ps, 1):
            print("שאלה %d: התשובה הנכונה במקום (%d)" % (i, p))
    elif cmd == "check" and len(argv) >= 7:
        varnames, conds, as_int = parse_flags(argv[7:])
        check(argv[2], argv[3:7], varnames, conds, as_int)
    elif cmd == "must" and len(argv) >= 6:
        varnames, conds, as_int = parse_flags(argv[6:])
        must(argv[2:6], varnames, conds, as_int)
    else:
        print("פקודה לא מוכרת. אפשרויות: time, elapsed, positions, check, must. בלי פקודה מודפסות ההוראות.")


if __name__ == "__main__":
    main(sys.argv)
