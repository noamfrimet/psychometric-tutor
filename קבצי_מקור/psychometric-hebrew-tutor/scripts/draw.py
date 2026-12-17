# רישיון: CC BY-NC 4.0, https://creativecommons.org/licenses/by-nc/4.0/deed.he . קרדיט: https://github.com/noamfrimet
# draw.py - הגרלות לתרגול הממוקד: מיקום התשובה הנכונה, תחום לאנלוגיות, ותחום לקטע קריאה.
# עצמאי, Python 3.8 ומעלה.
#   python draw.py positions 5          מיקום התשובה הנכונה בכל שאלה; אותו מיקום לכל היותר פעמיים
#   python draw.py analogy 6            תחום לזוג המודגש בכל שאלה; תחומים שונים ככל האפשר
#   python draw.py text                 תחום לקטע קריאה בלבד (בהבנה והסקה הכלי לא כותב שאלות)
import random, sys

ANALOGY = ["גוף, בריאות וחיים", "טבע, אדמה ושמיים", "עבודה, מלאכה ותעשייה", "מזון ובית",
           "חברה, שלטון וחוק", "דת, מסורת והיסטוריה", "חינוך, ידע ומדע", "תרבות, אמנות ובידור",
           "ספורט ופנאי", "תחבורה, תקשורת וטכנולוגיה", "אנשים ויחסים"]
TEXT = ["מדעי החיים", "רפואה ובריאות", "מדעי כדור הארץ והסביבה", "פיזיקה, כימיה ואסטרונומיה",
        "מתמטיקה ולוגיקה", "פסיכולוגיה", "סוציולוגיה ואנתרופולוגיה", "כלכלה ועסקים",
        "היסטוריה עתיקה וימי הביניים", "היסטוריה של העת החדשה", "פילוסופיה ואתיקה",
        "פילוסופיה של המדע וחקר הידע", "בלשנות ושפה", "ספרות ותאטרון", "אמנות חזותית וקולנוע",
        "מוזיקה", "ארכיטקטורה ותכנון ערים", "טכנולוגיה והנדסה", "חינוך ולמידה", "משפט, מדינה וחברה"]

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
rng = random.SystemRandom()
a = sys.argv[1:]
if len(a) == 2 and a[0] == "positions" and a[1].isdigit():
    while True:
        p = [rng.randint(1, 4) for _ in range(int(a[1]))]
        if all(p.count(x) <= 2 for x in set(p)) or int(a[1]) > 8: break
    print(" ".join(map(str, p)))
elif len(a) == 2 and a[0] == "analogy" and a[1].isdigit():
    n, out = int(a[1]), []
    while len(out) < n:
        out += rng.sample(ANALOGY, min(len(ANALOGY), n - len(out)))
    print("\n".join("%d. %s" % (i + 1, g) for i, g in enumerate(out)))
elif a == ["text"]:
    print(rng.choice(TEXT))
else:
    print("שימוש: positions <n> | analogy <n> | text")
    sys.exit(1)
