# רישיון: CC BY-NC 4.0, https://creativecommons.org/licenses/by-nc/4.0/deed.he . קרדיט: https://github.com/noamfrimet
# הגרלת נושא לקטע קריאה: מגריל נושא שעוד לא הוגרל מתוך reading_topics.md.
# גם: שעה נוכחית (--now), זמן שעבר (--start/--end), וספירת מילים וקצב קריאה (--count).
"""
שימוש:
  python reading_draw.py --used "3,17,45"
      מגריל נושא אחד שהמספר שלו לא ברשימה "נושאים שהוגרלו – קטע קריאה".
      אפשר לתת ב---used מספרים מופרדים בפסיקים, או נתיב לקובץ טקסט
      (למשל קובץ הפרופיל) שבו כתובה השורה "נושאים שהוגרלו – קטע קריאה: 3, 17, 45".
      גם השורה הישנה "נושאים שכבר שימשו: ..." נקראת.
      קובץ בלי שורת רשימה: אזהרה, והרשימה נחשבת ריקה. טקסט בסוגריים לא נקרא כמספר.
  python reading_draw.py --used "3,17,45" --n 2
      מגריל שני נושאים משני תחומים שונים (לשני קטעים קצרים).
  python reading_draw.py --topics "נתיב/reading_topics.md" --used ""
      אם קובץ הנושאים לא נמצא ליד הסקריפט.
  python reading_draw.py --now
      מדפיס את התאריך והשעה עכשיו.
  python reading_draw.py --count "קטע.txt" --start "14:02:10" --end "14:04:40"
      סופר מילים בקובץ טקסט, ואם ניתנו שעות, מחשב מילים בדקה.
  python reading_draw.py --start "14:05:00" --end "14:11:40"
      מחשב כמה זמן עבר בין שתי שעות.

קוד יציאה: 0 הצלחה, 2 אין מספיק נושאים פנויים, 1 שגיאה.
"""
import argparse
import datetime
import os
import random
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_TOPICS = os.path.join(HERE, "reading_topics.md")
if not os.path.isfile(DEFAULT_TOPICS):
    DEFAULT_TOPICS = os.path.join(HERE, "..", "references", "reading_topics.md")
LIST_NAMES = ("נושאים שהוגרלו – קטע קריאה", "נושאים שהוגרלו - קטע קריאה",
              "נושאים שכבר שימשו")


def load_topics(path):
    """מחזיר רשימה של (מספר, נושא, תחום) מתוך קובץ הנושאים."""
    topics, field = [], ""
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line.startswith("#"):
                field = line.lstrip("#").strip()
                continue
            m = re.match(r"^(\d+)\.\s+(.+)$", line)
            if m:
                topics.append((int(m.group(1)), m.group(2).strip(), field))
    return topics


def parse_used(value):
    """מקבל מחרוזת מספרים או נתיב לקובץ, ומחזיר קבוצה של מספרי נושאים."""
    if not value:
        return set()
    text = value
    if os.path.isfile(value):
        with open(value, encoding="utf-8") as f:
            content = f.read()
        parts = []
        for line in content.splitlines():
            if any(name in line for name in LIST_NAMES) and ":" in line:
                parts.append(line.split(":", 1)[1])
        if not parts:
            # אין שורת רשימה: לא קוראים מספרים אחרים מהקובץ (תאריכים, ציונים)
            print("אזהרה: בקובץ אין שורה 'נושאים שהוגרלו – קטע קריאה'. "
                  "הרשימה נחשבת ריקה.")
            return set()
        text = " ".join(parts)
    # טקסט בסוגריים (הערות כמו "(סבב 2)") לא נחשב למספרי נושאים
    text = re.sub(r"\([^)]*\)|\[[^\]]*\]", " ", text)
    return {int(n) for n in re.findall(r"\d+", text)}


def to_seconds(clock):
    parts = [int(p) for p in clock.strip().split(":")]
    while len(parts) < 3:
        parts.append(0)
    return parts[0] * 3600 + parts[1] * 60 + parts[2]


def elapsed(start, end):
    sec = to_seconds(end) - to_seconds(start)
    if sec <= 0:
        sec += 24 * 3600  # חצה את חצות
    return sec


def count_words(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    # מספרי שורות כמו (5) או 5 בתחילת שורה לא נספרים כמילים
    text = re.sub(r"(?m)^\s*\(?\d{1,2}\)?\s", " ", text)
    return len(re.findall(r"[^\W\d_]+(?:[\"'׳״\-־][^\W\d_]+)*|\d+", text))


def main():
    p = argparse.ArgumentParser(description="הגרלת נושא לקטע קריאה")
    p.add_argument("--topics", default=DEFAULT_TOPICS, help="נתיב לקובץ הנושאים")
    p.add_argument("--used", default="", help="מספרי הנושאים שכבר הוגרלו, או נתיב לקובץ")
    p.add_argument("--n", type=int, default=1, help="כמה נושאים להגריל (1 או 2)")
    p.add_argument("--now", action="store_true", help="הדפסת התאריך והשעה עכשיו")
    p.add_argument("--count", help="ספירת מילים בקובץ טקסט")
    p.add_argument("--start", help="שעת התחלה HH:MM:SS")
    p.add_argument("--end", help="שעת סיום HH:MM:SS")
    a = p.parse_args()

    if a.now:
        print(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        return 0

    if a.count:
        words = count_words(a.count)
        print(f"מילים: {words}")
        if a.start and a.end:
            sec = elapsed(a.start, a.end)
            print(f"זמן: {sec // 60}:{sec % 60:02d} דקות")
            print(f"קצב: {round(words / (sec / 60))} מילים בדקה")
        return 0

    if a.start and a.end:
        sec = elapsed(a.start, a.end)
        print(f"זמן: {sec // 60}:{sec % 60:02d} דקות")
        return 0

    if not os.path.isfile(a.topics):
        print(f"שגיאה: קובץ הנושאים לא נמצא: {a.topics}")
        return 1
    topics = load_topics(a.topics)
    if not topics:
        print("שגיאה: לא נמצאו נושאים ממוספרים בקובץ.")
        return 1
    used = parse_used(a.used)
    free = [t for t in topics if t[0] not in used]
    rng = random.SystemRandom()
    picked = []
    while len(picked) < a.n:
        options = [t for t in free if t not in picked
                   and all(t[2] != q[2] for q in picked)]
        if not options:
            print(f"אין מספיק נושאים פנויים: הוגרלו {len(topics) - len(free)} "
                  f"מתוך {len(topics)}. אפשר להתחיל סבב חדש "
                  "(לרוקן את הרשימה 'נושאים שהוגרלו – קטע קריאה').")
            return 2
        picked.append(rng.choice(options))
    for num, topic, field in picked:
        print(f"נושא מספר {num}: {topic}")
        print(f"תחום: {field}")
    print(f"נשארו {len(free) - len(picked)} נושאים פנויים מתוך {len(topics)}.")
    print("להוסיף לרשימה: " + ", ".join(str(t[0]) for t in picked))
    return 0


if __name__ == "__main__":
    sys.exit(main())
