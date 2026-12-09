"""Тестілеу: 3 түрлі деректер жиынтығында ЖИ + SAW тексеру."""
import os, core
P = "test.db"
def run(name, seed_rows, lost_idx, expect_best):
    if os.path.exists(P): os.remove(P)
    core.init(P, seed=False)
    for r in seed_rows: core.add(dict(zip(core.F, r)), P)
    pets = core.search(path=P)
    lost = [p for p in pets if p["status"] == "Жоғалған"][lost_idx]
    cands = [p for p in pets if p["status"] == "Табылған"]
    res = core.rank(lost, cands)
    best = res[0]["pet"]["description"][:25]
    print(f"[{name}] үздік: {best}… ұпай {res[0]['score']:.2f} -> {'OK' if expect_best in best else 'ҚАТЕ'}")
    assert expect_best in res[0]["pet"]["description"]
S = core.SEED
run("1-жиын (Мысық, Есіл)", S[:3], 0, "көк жағалы")
run("2-жиын (Ит, Алматы)", S[3:6], 0, "қызыл жағалы")
run("3-жиын (Тоты құс)", S[6:8], 0, "тоты")
assert core.validate({"kind": "Ит", "status": "Жоғалған", "color": "", "district": "а", "date": "2026-13-01", "description": "", "contact": "1"})
assert core.validate(dict(zip(core.F, S[0])), ) is None
print("Валидация тесті OK")

# CSV экспорт тесті
if os.path.exists(P): os.remove(P)
core.init(P, seed=False)
for r in S[:3]: core.add(dict(zip(core.F, r)), P)
n = core.export_csv(core.search(path=P), "test.csv")
assert n == 3 and open("test.csv", encoding="utf-8-sig").read().count("\n") == 4
print("CSV экспорт тесті OK"); os.remove("test.csv"); os.remove(P)
