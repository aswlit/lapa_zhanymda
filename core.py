"""Лапа жанымда: деректер базасы + шешім қабылдау (SAW) + ЖИ (TF-IDF мәтін ұқсастығы). Qt-сыз."""
import sqlite3, re, math, csv, datetime as dt
from collections import Counter

DB = "lapa.db"
KINDS = ["Мысық", "Ит", "Тоты құс", "Басқа"]
STATUSES = ["Жоғалған", "Табылған"]
WEIGHTS = {"kind": 30, "color": 20, "district": 15, "date": 10, "ai": 25}
LABELS = {"kind": "Түрі", "color": "Түсі", "district": "Аудан", "date": "Уақыт", "ai": "ЖИ (сипаттама)"}

SEED = [
 ("Мысық", "Жоғалған", "Мурзик", "сұр", "Есіл", "2026-11-05", "сұр жолақты мысық, көк жағалы, құйрығы ұзын", "87011112233"),
 ("Мысық", "Табылған", "Атаусыз", "сұр", "Есіл", "2026-11-06", "көк жағалы сұр мысық, жолақтары бар, момын", "87024445566"),
 ("Мысық", "Табылған", "Атаусыз", "ақ", "Сарыарқа", "2026-10-20", "ақ мысық, көзі жасыл, жүнді", "87051112200"),
 ("Ит", "Жоғалған", "Ақтөс", "ақ", "Алматы", "2026-11-01", "ақ алабай күшігі, қызыл жағалы", "87017778899"),
 ("Ит", "Табылған", "Аян", "сары", "Алматы", "2026-11-02", "қызыл жағалы сары ретривер, достық", "87029990011"),
 ("Ит", "Табылған", "Атаусыз", "қара", "Байқоңыр", "2026-09-15", "қара үлкен овчарка, құлағы тік", "87031230000"),
 ("Тоты құс", "Жоғалған", "Кеша", "жасыл", "Есіл", "2026-11-08", "жасыл тоты құс, басы сары, сөйлейді", "87015556677"),
 ("Тоты құс", "Табылған", "Мадина", "жасыл", "Есіл", "2026-11-09", "сары басты жасыл тоты, адамнан қорықпайды", "87026667788"),
 ("Мысық", "Жоғалған", "Анель", "қызыл", "Сарыарқа", "2026-11-03", "қызыл мысық, ақ табандары бар", "87018889900"),
 ("Ит", "Жоғалған", "Қара", "қара", "Байқоңыр", "2026-11-07", "қара ит, мойнында белгі тақтайша бар", "87012223344"),
]

def conn(path=DB):
    c = sqlite3.connect(path); c.row_factory = sqlite3.Row; return c

def init(path=DB, seed=True):
    with conn(path) as c:
        c.execute("""CREATE TABLE IF NOT EXISTS pets(id INTEGER PRIMARY KEY AUTOINCREMENT,
            kind TEXT, status TEXT, name TEXT, color TEXT, district TEXT,
            date TEXT, description TEXT, contact TEXT)""")
        if seed and c.execute("SELECT COUNT(*) FROM pets").fetchone()[0] == 0:
            c.executemany("INSERT INTO pets(kind,status,name,color,district,date,description,contact) VALUES(?,?,?,?,?,?,?,?)", SEED)

def validate(d):
    """Енгізілген деректерді тексеру. Қате болса мәтін, әйтпесе None."""
    if d.get("kind") not in KINDS: return "Жануар түрін таңдаңыз"
    if d.get("status") not in STATUSES: return "Мәртебені таңдаңыз"
    for k, t in (("color", "Түсін"), ("district", "Ауданын")):
        if len((d.get(k) or "").strip()) < 2: return f"{t} көрсетіңіз"
    try: dt.date.fromisoformat(d.get("date", ""))
    except ValueError: return "Күн форматы дұрыс емес (ЖЖЖЖ-АА-КК)"
    if dt.date.fromisoformat(d["date"]) > dt.date.today(): return "Күн болашақта болмауы керек"
    if len((d.get("description") or "").strip()) < 5: return "Сипаттама кемінде 5 таңба болуы керек"
    if len(re.sub(r"\D", "", d.get("contact") or "")) < 10: return "Телефон нөмірі дұрыс емес (кемінде 10 цифр)"
    return None

F = ("kind", "status", "name", "color", "district", "date", "description", "contact")

def add(d, path=DB):
    with conn(path) as c:
        return c.execute(f"INSERT INTO pets({','.join(F)}) VALUES({','.join('?'*len(F))})", [d[k].strip() for k in F]).lastrowid

def update(pid, d, path=DB):
    with conn(path) as c:
        c.execute(f"UPDATE pets SET {','.join(k+'=?' for k in F)} WHERE id=?", [d[k].strip() for k in F] + [pid])

def delete(pid, path=DB):
    with conn(path) as c: c.execute("DELETE FROM pets WHERE id=?", (pid,))

def search(q="", status="", path=DB):
    sql, p = "SELECT * FROM pets WHERE 1=1", []
    if status: sql += " AND status=?"; p.append(status)
    if q:
        sql += " AND (name||' '||kind||' '||color||' '||district||' '||description) LIKE ?"; p.append(f"%{q}%")
    with conn(path) as c: return [dict(r) for r in c.execute(sql + " ORDER BY date DESC, id DESC", p)]

# ---------- ЖИ: таңбалар триграммасы бойынша TF-IDF + косинустық ұқсастық ----------
def _grams(t):
    t = " " + re.sub(r"\W+", " ", t.lower()) + " "
    return Counter(t[i:i+3] for i in range(len(t) - 2))

def _vec(g, idf): return {k: v * idf.get(k, 1.0) for k, v in g.items()}

def _cos(a, b):
    num = sum(v * b.get(k, 0) for k, v in a.items())
    den = math.sqrt(sum(v*v for v in a.values())) * math.sqrt(sum(v*v for v in b.values()))
    return num / den if den else 0.0

def ai_similarity(t1, t2, corpus):
    """0..1 аралығындағы мәтін ұқсастығы. corpus — IDF есептеу үшін барлық сипаттамалар."""
    docs = [_grams(x) for x in corpus + [t1, t2]]
    idf = {g: math.log((1 + len(docs)) / (1 + sum(1 for d in docs if g in d))) + 1 for d in docs for g in d}
    return _cos(_vec(_grams(t1), idf), _vec(_grams(t2), idf))

def _words(t): return {w for w in re.findall(r"\w+", t.lower()) if len(w) > 2}

# ---------- Шешім қабылдау: өлшенген қосынды әдісі (SAW) ----------
def rank(lost, candidates, weights=None, corpus=None):
    w = weights or WEIGHTS
    corpus = corpus or [lost["description"]] + [c["description"] for c in candidates]
    total_w = sum(w.values()) or 1
    out = []
    for c in candidates:
        days = abs((dt.date.fromisoformat(c["date"]) - dt.date.fromisoformat(lost["date"])).days)
        part = {
            "kind": 1.0 if c["kind"] == lost["kind"] else 0.0,
            "color": 1.0 if c["color"].strip().lower() == lost["color"].strip().lower() else 0.0,
            "district": 1.0 if c["district"].strip().lower() == lost["district"].strip().lower() else 0.0,
            "date": 1 / (1 + days / 7),
            "ai": ai_similarity(lost["description"], c["description"], corpus),
        }
        score = sum(w[k] * part[k] for k in part) / total_w
        common = sorted(_words(lost["description"]) & _words(c["description"]))
        out.append({"pet": c, "score": score, "parts": part, "days": days, "common": common})
    return sorted(out, key=lambda r: -r["score"])

def explain(r):
    """ЖИ шешімінің түсіндірмесі және шектеулері."""
    p, s = r["parts"], []
    s.append(f"Түрі {'сәйкес' if p['kind'] else 'сәйкес емес'}, түсі {'сәйкес' if p['color'] else 'басқа'}, "
             f"аудан {'бірдей' if p['district'] else 'басқа'}, айырмашылық {r['days']} күн.")
    s.append(f"Сипаттама ұқсастығы: {p['ai']*100:.0f}%" + (f" (ортақ сөздер: {', '.join(r['common'])})." if r["common"] else "."))
    if p["ai"] < 0.2: s.append("Шектеу: мәтін ұқсастығы төмен, ЖИ нәтижесіне сенімділік аз — қолмен тексеріңіз.")
    return " ".join(s)


# ---------- CSV экспорт (Excel-де ашуға болады: ; бөлгіш, UTF-8 BOM) ----------
CSV_HEAD = ["№", "Түрі", "Мәртебе", "Аты", "Түсі", "Аудан", "Күні", "Сипаттама", "Байланыс"]

def export_csv(rows, path):
    """Берілген хабарландыру тізімін CSV файлына жазады. Жазылған жол санын қайтарады."""
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(CSV_HEAD)
        for r in rows:
            w.writerow([r["id"]] + [r[k] for k in F])
    return len(rows)
