# רישיון: CC BY-NC 4.0, https://creativecommons.org/licenses/by-nc/4.0/deed.he . קרדיט: https://github.com/noamfrimet
# analogy_draw.py – מגריל לכל שאלה בבוחן אנלוגיות סוג קשר, תחום שונה לכל זוג, סוגי מסיחים ומיקום לתשובה הנכונה, וגם מדפיס שעה לתזמון. עצמאי: רשימות הקשרים, המסיחים והתחומים כתובות בתוכו (זהות לסעיפים "סוגי קשרים", "סוגי מסיחים" ו"תחומים להגרלה").
#
# הפעלה:
#   python analogy_draw.py quiz                                  בוחן של 6 שאלות, בלי התאמה אישית
#   python analogy_draw.py quiz --weak-relations "שם קשר;שם קשר"  סוגי קשרים שהמשתמש מתקשה בהם (משקל גבוה, לפחות 3 מתוך 6)
#   python analogy_draw.py quiz --weak-distractors "שם מסיח"     סוגי מסיחים שהמשתמש נופל בהם (יופיעו לפחות ב-3 שאלות)
#   python analogy_draw.py quiz --exclude-domains "תחום;תחום"   תחומים שלא ישמשו בסבב הזה
#   python analogy_draw.py quiz --domains "תחום;תחום"           הזוג המודגש של כל שאלה רק מהתחומים האלה (גם שם חלקי; שם שלא ברשימה משמש כמו שהוא)
#   python analogy_draw.py quiz --n 6 --seed 42                  מספר שאלות אחר / תוצאה קבועה (לבדיקות)
#   python analogy_draw.py quiz --level "בינונית"               כל השאלות ברמה אחת (קלה / בינונית / קשה). בלי הפרמטר: סדר עולה
#   python analogy_draw.py quiz --n 1 --weak-relations "8" --only-weak   תרגול ממוקד: כל השאלות מסוגי הקשרים שצוינו
#   python analogy_draw.py time                                  השעה עכשיו (לתחילת הבוחן ולסופו)
#   python analogy_draw.py elapsed 14:03:10 14:06:55             כמה זמן עבר בין שתי שעות
#   python analogy_draw.py list                                  רשימת סוגי הקשרים, המסיחים והתחומים שהסקריפט קרא
# השמות ב--weak-relations וב--weak-distractors הם השמות שבסעיפים "סוגי קשרים" ו"סוגי מסיחים" (או המספר/האות שלהם).

import argparse
import datetime
import random
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

DOMAINS = ['רפואה', 'רפואת שיניים', 'תזונה', 'פסיכולוגיה', 'ביולוגיה', 'זואולוגיה (בעלי חיים)', 'בוטניקה (צמחים)', 'חרקים', 'ציפורים', 'גידול בעלי חיים', 'רפואה וטרינרית', 'עזרה ראשונה', 'סיעוד ובתי חולים', 'אנטומיה', 'תורשה וגנטיקה', 'כושר גופני', 'שינה וחלומות', 'תרופות ובתי מרקחת', 'גאולוגיה', 'מטאורולוגיה (מזג אוויר)', 'אסטרונומיה', 'ים ושיט', 'נהרות ומקורות מים', 'מדבר', 'הרים וטיפוס', 'יערות', 'אקולוגיה וסביבה', 'אסונות טבע', 'חיי הים', 'עונות השנה', 'מערות', 'קטבים וקרחונים', 'אגמים וביצות', 'חקלאות', 'דיג', 'כורייה', 'נגרות', 'נפחות ועבודת מתכת', 'בנייה', 'אדריכלות', 'טקסטיל ותפירה', 'אופנה', 'צורפות ותכשיטים', 'קדרות', 'הדפסה וכריכת ספרים', 'מכונאות רכב', 'חשמל', 'אינסטלציה', 'תעשייה ומפעלים', 'אריזה ומחסנים', 'סנדלרות ועיבוד עור', 'אריגה ושטיחים', 'זגגות', 'דבוראות', 'ייצור נייר', 'שענות', 'בניית ספינות', 'צביעה וסיוד', 'קליעת סלים', 'בישול', 'אפייה', 'ייצור יין ומשקאות', 'מסעדנות', 'ניקיון ותחזוקת בית', 'ריהוט', 'גינון', 'מחלבה ומוצרי חלב', 'תבלינים', 'כבישה ושימורים', 'קפה ותה', 'כלי אוכל ועריכת שולחן', 'כביסה וגיהוץ', 'משפט', 'משטרה וחקירות', 'בתי סוהר', 'פוליטיקה ובחירות', 'דיפלומטיה', 'צבא', 'מלחמה עתיקה', 'שלטון מקומי', 'מיסים', 'ביטוח', 'כלכלה', 'בנקאות', 'מסחר ושווקים', 'נדל"ן', 'איגודי עובדים', 'ארגוני צדקה והתנדבות', 'בירוקרטיה ופקידות', 'חקיקה ופרלמנט', 'מכס וגבולות', 'הגירה ואזרחות', 'בורסה והשקעות', 'הנהלת חשבונות', 'חוזים והסכמים', 'כבאות והצלה', 'רווחה ושירותים חברתיים', 'דת וטקסים', 'היסטוריה עתיקה', 'ארכאולוגיה', 'מלוכה וחצר המלך', 'אבירים וימי הביניים', 'מיתולוגיה', 'חגים ומועדים', 'טקסי מעבר (לידה, חתונה, אבל)', 'מנזרים וחיי נזירות', 'עלייה לרגל', 'היסטוריה צבאית', 'מסעות ותגליות', 'תולדות המדע', 'חינוך ובית ספר', 'אוניברסיטה ומחקר', 'מתמטיקה', 'פיזיקה', 'כימיה', 'בלשנות ודקדוק', 'פילוסופיה', 'ספרייה וארכיון', 'מפות וניווט', 'מדידה ומשקלות', 'גאוגרפיה', 'סטטיסטיקה וסקרים', 'לוגיקה וויכוח', 'תרגום ושפות', 'גן ילדים', 'מבחנים וציונים', 'מוזיקה', 'תזמורת וכלי נגינה', 'תיאטרון', 'קולנוע', 'מחול', 'ציור', 'פיסול', 'צילום', 'ספרות ושירה', 'עיתונות', 'רדיו וטלוויזיה', 'קרקס', 'משחקי לוח וקלפים', 'אספנות ומוזיאונים', 'אופרה', 'פולקלור ואגדות עם', 'הומור וקומדיה', 'כתב וקליגרפיה', 'ספרות ילדים', 'תיאטרון בובות', 'פרסום ושיווק', 'עיצוב גרפי', 'ספורט קבוצתי', 'אתלטיקה', 'שחייה וספורט מים', 'אגרוף ואומנויות לחימה', 'רכיבה על סוסים', 'ציד', 'טיולים ומחנאות', 'שיט מפרשיות', 'רכיבה על אופניים', 'טניס', 'ספורט חורף', 'צלילה', 'שחמט', 'תעופה', 'רכבות', 'תחבורה ציבורית', 'דואר', 'טלפוניה ותקשורת', 'מחשבים ותוכנה', 'אינטרנט ורשתות', 'רובוטיקה', 'חלל וטילים', 'אנרגיה', 'גשרים ומנהרות', 'כבישים ותנועה', 'עגלות וכרכרות', 'לוויינים', 'אופטיקה ומכשירי ראייה', 'משפחה', 'חברות ויחסים בין אנשים', 'נימוסים והליכות', 'רגשות ומצבי רוח', 'תכונות אופי', 'תקשורת בין אנשים (שיחה, ויכוח, שכנוע)', 'עולם העבודה והמשרד', 'ניהול וארגונים', 'הורות וגידול ילדים', 'שכנים וקהילה', 'אירוח ומתנות', 'סכסוך ופיוס', 'משחקי ילדות', 'זקנה', 'מנהיגות']

RELATIONS = [
    {"id": '1', "name": 'סוג של', "distractors": ['ב', 'ט', 'ו', 'ח', 'יב'], "min_level": 1},
    {"id": '2', "name": 'חלק ושלם', "distractors": ['ב', 'ט', 'ד', 'ח', 'יב'], "min_level": 1},
    {"id": '3', "name": 'כלי או אמצעי ופעולה', "distractors": ['א', 'ט', 'ד', 'ה', 'ח'], "min_level": 1},
    {"id": '4', "name": 'בעל תפקיד ופעולה או תוצר', "distractors": ['א', 'ה', 'ח', 'ט', 'ב'], "min_level": 1},
    {"id": '5', "name": 'מקום ומה שנמצא או נעשה בו', "distractors": ['ה', 'ט', 'ד', 'ח', 'ב'], "min_level": 1},
    {"id": '6', "name": 'גרימה', "distractors": ['א', 'ג', 'ד', 'ו', 'ט'], "min_level": 2},
    {"id": '7', "name": 'תכונה מאפיינת', "distractors": ['ג', 'א', 'י', 'ו', 'ד'], "min_level": 1},
    {"id": '8', "name": 'היעדר', "distractors": ['ג', 'ו', 'יב', 'יא', 'י'], "min_level": 1},
    {"id": '9', "name": 'דרגת עוצמה', "distractors": ['ב', 'ו', 'ד', 'יא', 'יב'], "min_level": 2},
    {"id": '10', "name": 'מצב ופעולה שמשנה אותו', "distractors": ['ג', 'א', 'ו', 'ד', 'יב'], "min_level": 1},
    {"id": '11', "name": 'פעולה ומטרתה או מושאה', "distractors": ['ד', 'א', 'ה', 'ט', 'יב'], "min_level": 1},
    {"id": '12', "name": 'תהליך ותוצר', "distractors": ['ב', 'ט', 'ד', 'ה', 'יב'], "min_level": 1},
    {"id": '13', "name": 'חומר ומוצר', "distractors": ['ב', 'ד', 'ט', 'ח', 'יב'], "min_level": 1},
    {"id": '14', "name": 'סימן, סמל או יחידת מידה', "distractors": ['ט', 'ד', 'ה', 'ח', 'יב'], "min_level": 1},
    {"id": '15', "name": 'מרצון או בכפייה', "distractors": ['ז', 'א', 'ט', 'ד', 'יב'], "min_level": 2},
    {"id": '16', "name": 'ניב ומשמעותו', "distractors": ['ג', 'י', 'א', 'ד', 'יב'], "min_level": 2},
    {"id": '17', "name": 'אמירה ומטרתה', "distractors": ['א', 'ד', 'ה', 'ט', 'יב'], "min_level": 2},
    {"id": '18', "name": 'יחס דקדוקי או צורני', "distractors": ['א', 'ב', 'י', 'ט', 'יב'], "min_level": 2},
    {"id": '19', "name": 'ניגוד או שני קצוות', "distractors": ['ט', 'ב', 'ו', 'יא', 'יב'], "min_level": 1},
    {"id": '20', "name": 'הוספה או הסרה', "distractors": ['ג', 'א', 'ט', 'ד', 'יב'], "min_level": 2},
    {"id": '21', "name": 'אותו דבר בהבדל אחד', "distractors": ['א', 'ב', 'ו', 'ט', 'יא'], "min_level": 1},
]

DISTRACTORS = {
    'א': 'כיוון הפוך',
    'ב': 'סדר מילים הפוך',
    'ג': 'ניגוד במקום זהות',
    'ד': 'קשר רופף',
    'ה': 'מתאים רק למשפט כללי מדי',
    'ו': 'הבדל בעוצמה',
    'ז': 'מרצון במקום בכפייה',
    'ח': 'אותו תחום בלי קשר תואם',
    'ט': 'קשר קרוב אחר',
    'י': 'דמיון צורני',
    'יא': 'נרדפות במקום הקשר',
    'יב': 'קשר אחר לגמרי',
}

DIFFICULTY = {1: "קלה", 2: "בינונית", 3: "קשה"}


def fail(msg):
    print("שגיאה: " + msg)
    sys.exit(1)


def load_domains():
    return list(DOMAINS)


def load_relations():
    return [dict(r, distractors=list(r["distractors"])) for r in RELATIONS], dict(DISTRACTORS)


def match_names(raw, items, key_id, key_name):
    """מחזיר את הפריטים שהמשתמש ציין, לפי מספר/אות או לפי שם (גם חלקי)."""
    if not raw:
        return []
    wanted = [w.strip() for w in re.split(r"[;\n]", raw) if w.strip()]
    found = []
    for w in wanted:
        hit = [it for it in items if it[key_id] == w or it[key_name] == w]
        if not hit:
            hit = [it for it in items if w in it[key_name] or it[key_name] in w]
        if not hit:
            print('הערה: "%s" לא נמצא ברשימה, ולכן לא נלקח בחשבון.' % w)
        for h in hit[:1]:
            if h not in found:
                found.append(h)
    return found


def quiz(args):
    rng = random.Random(args.seed) if args.seed is not None else random.SystemRandom()
    domains = load_domains()
    relations, distractors = load_relations()
    dis_items = [{"id": k, "name": v} for k, v in distractors.items()]

    excluded = set(x.strip() for x in re.split(r"[;\n]", args.exclude_domains or "") if x.strip())

    # --domains: תחומים שהזוג המודגש חייב לבוא מהם
    forced = []
    for w in [x.strip() for x in re.split(r"[;\n]", args.domains or "") if x.strip()]:
        hit = [d for d in domains if d == w] or [d for d in domains if w in d or d in w]
        if hit:
            for h in hit:
                if h not in forced:
                    forced.append(h)
        else:
            print('הערה: "%s" לא נמצא ברשימת התחומים, ולכן משמש כמו שהוא.' % w)
            forced.append(w)
    if forced:
        rng.shuffle(forced)
        print("תחומים לזוג המודגש: " + ", ".join(forced))

    pool = [d for d in domains if d not in excluded and d not in forced]
    n = args.n
    if len(pool) < n * 5:
        print("הערה: אחרי ההחרגה נשארו רק %d תחומים, ולכן חלק מהתחומים יחזרו בסבב." % len(pool))
        pool = [d for d in domains if d not in forced]

    weak_rel = match_names(args.weak_relations, relations, "id", "name")
    weak_dis = match_names(args.weak_distractors, dis_items, "id", "name")

    # 1. סוגי קשרים: לפחות חצי מהשאלות מסוגי הקשרים החלשים, ואף סוג לא מופיע יותר מפעמיים בסבב.
    count = {}
    chosen = []
    need_weak = (n + 1) // 2 if weak_rel else 0
    if args.only_weak:
        if not weak_rel:
            fail("--only-weak דורש --weak-relations עם סוג קשר אחד לפחות.")
        need_weak = n

    def can_take(r):
        # סוג חלש יכול להופיע עד פעמיים בסבב; כל סוג אחר פעם אחת בלבד
        return count.get(r["id"], 0) < (2 if r in weak_rel else 1)

    fixed = {"קלה": 1, "בינונית": 2, "קשה": 3}.get((args.level or "").strip())
    if args.level and not fixed:
        fail('רמה לא מוכרת: "%s". אפשר: קלה, בינונית, קשה.' % args.level)

    weak_slots = set(rng.sample(range(n), need_weak)) if need_weak else set()
    for i in range(n):
        if i in weak_slots:
            opts = [r for r in weak_rel if can_take(r)] or weak_rel
            r = rng.choice(opts)
        else:
            opts = [r for r in relations if can_take(r)] or relations
            weights = [3 if r in weak_rel else 1 for r in opts]
            r = rng.choices(opts, weights=weights, k=1)[0]
        count[r["id"]] = count.get(r["id"], 0) + 1
        chosen.append(r)

    # סידור לפי רמת קושי: קשר שרמת הקושי המינימלית שלו גבוהה לא יוצב בשאלה קלה (אם אפשר).
    def slot_level(i):
        return fixed if fixed else 1 + (i * 3) // n
    rng.shuffle(chosen)
    chosen.sort(key=lambda r: r["min_level"])
    for i in range(n):
        if chosen[i]["min_level"] > slot_level(i):
            print("הערה: לא נמצא מקום מתאים לקשר \"%s\" ברמת הקושי שלו; כתוב אותו ברמה %s בכל זאת."
                  % (chosen[i]["name"], DIFFICULTY[slot_level(i)]))

    # 2. תחומים: 5 תחומים שונים לכל שאלה (זוג מרכזי + 4 תשובות), בלי חזרה בתוך הסבב.
    rng.shuffle(pool)
    dom_iter = iter(pool * 2)
    used = set()

    def next_domain():
        for d in dom_iter:
            if d not in used:
                used.add(d)
                return d
        return rng.choice(domains)

    # 3. מיקום התשובה הנכונה: כל מספר לכל היותר פעמיים בסבב.
    pos_count = {1: 0, 2: 0, 3: 0, 4: 0}

    weak_dis_ids = [d["id"] for d in weak_dis]
    # מסיח חלש נכנס רק לשאלות שסוג הקשר שלהן מתאים לו (לפי "מסיחים מתאימים")
    compatible = [i for i in range(n) if any(d in chosen[i]["distractors"] for d in weak_dis_ids)]
    weak_dis_slots = set(rng.sample(compatible, min(len(compatible), 3))) if weak_dis_ids else set()
    if weak_dis_ids and len(compatible) < 3:
        print("הערה: רק %d מהשאלות בסבב מתאימות למסיחים שבדגש." % len(compatible))

    print("בוחן אנלוגיות: %d שאלות, %s." % (n, ("כולן ברמה " + DIFFICULTY[fixed]) if fixed else "בסדר קושי עולה"))
    if weak_rel:
        print("סוגי קשרים בדגש: " + ", ".join(r["name"] for r in weak_rel))
    if weak_dis:
        print("סוגי מסיחים בדגש: " + ", ".join(d["name"] for d in weak_dis))
    print()

    for i, rel in enumerate(chosen):
        level = slot_level(i)  # בלי --level: שליש ראשון קל, שליש אמצעי בינוני, שליש אחרון קשה
        free = [p for p in (1, 2, 3, 4) if pos_count[p] < 2] or [1, 2, 3, 4]
        pos = rng.choice(free)
        pos_count[pos] += 1

        dis_pool = rel["distractors"][:]
        picks = []
        if i in weak_dis_slots:
            fit = [d for d in weak_dis_ids if d in dis_pool]
            picks.append(rng.choice(fit))
        rest = [d for d in dis_pool if d not in picks]
        rng.shuffle(rest)
        while len(picks) < 3 and rest:
            picks.append(rest.pop())
        while len(picks) < 3:  # אם לקשר יש פחות משלושה מסיחים מתאימים
            picks.append(rng.choice(list(distractors)))
        rng.shuffle(picks)

        if forced:
            stem_dom = forced[i % len(forced)]  # הסדר הוגרל למעלה; אם יש פחות תחומים משאלות, הם חוזרים
        else:
            stem_dom = next_domain()

        print("שאלה %d (רמת קושי: %s)" % (i + 1, DIFFICULTY[level]))
        print("  סוג הקשר: %s. %s" % (rel["id"], rel["name"]))
        print("  תחום הזוג המרכזי: " + stem_dom)
        k = 0
        for opt in (1, 2, 3, 4):
            if opt == pos:
                print("  תשובה (%d) – נכונה – תחום: %s" % (opt, next_domain()))
            else:
                d = picks[k]
                k += 1
                # מסיח ח ("אותו תחום בלי קשר תואם") נכתב בתחום של הזוג המרכזי
                dom = (stem_dom + " (התחום של הזוג המרכזי)") if d == 'ח' else next_domain()
                print("  תשובה (%d) – מסיח \"%s\" – תחום: %s" % (opt, distractors[d], dom))
        print()


def now(_args):
    t = datetime.datetime.now()
    print(t.strftime("%H:%M:%S"))


def parse_t(s):
    for fmt in ("%H:%M:%S", "%H:%M"):
        try:
            return datetime.datetime.strptime(s, fmt)
        except ValueError:
            pass
    fail('השעה "%s" לא בפורמט שעות:דקות:שניות.' % s)


def elapsed(args):
    a, b = parse_t(args.start), parse_t(args.end)
    sec = int((b - a).total_seconds())
    if sec < 0:
        sec += 24 * 3600
    print("עברו %d דקות ו-%d שניות (%d שניות)." % (sec // 60, sec % 60, sec))
    if args.limit:
        lim = int(round(float(args.limit) * 60))
        diff = sec - lim
        if diff > 0:
            print("חריגה של %d דקות ו-%d שניות מהזמן שהוגדר (%s דקות)." % (diff // 60, diff % 60, args.limit))
        else:
            print("בתוך הזמן שהוגדר (%s דקות), נשארו %d דקות ו-%d שניות." % (args.limit, (-diff) // 60, (-diff) % 60))


def show_list(_args):
    relations, distractors = load_relations()
    domains = load_domains()
    print("סוגי קשרים (%d):" % len(relations))
    for r in relations:
        print("  %s. %s  | מסיחים: %s" % (r["id"], r["name"], ", ".join(r["distractors"])))
    print("סוגי מסיחים (%d):" % len(distractors))
    for k, v in distractors.items():
        print("  %s. %s" % (k, v))
    print("תחומים: %d" % len(domains))


def main():
    p = argparse.ArgumentParser(description="הגרלה לבוחן אנלוגיות")
    sub = p.add_subparsers(dest="cmd")
    q = sub.add_parser("quiz")
    q.add_argument("--n", type=int, default=6)
    q.add_argument("--weak-relations", default="")
    q.add_argument("--weak-distractors", default="")
    q.add_argument("--exclude-domains", default="")
    q.add_argument("--domains", default="")
    q.add_argument("--seed", type=int, default=None)
    q.add_argument("--level", default="")
    q.add_argument("--only-weak", action="store_true")
    q.set_defaults(func=quiz)
    t = sub.add_parser("time")
    t.set_defaults(func=now)
    e = sub.add_parser("elapsed")
    e.add_argument("start")
    e.add_argument("end")
    e.add_argument("--limit", default=None, help="הזמן שהוגדר, בדקות")
    e.set_defaults(func=elapsed)
    l = sub.add_parser("list")
    l.set_defaults(func=show_list)
    args = p.parse_args()
    if not args.cmd:
        p.print_help()
        return
    args.func(args)


if __name__ == "__main__":
    main()
