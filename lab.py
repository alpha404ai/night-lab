"""A night worker for one trading idea. It changes one thing, tests it, keeps it only if it is better. Again and again.
The last 2 years are locked in a box. The box is opened once, at the end.

python lab.py                        20 tries on: buy after 3 red days, sell after 2 days
python lab.py --red 2 --days 5       your own idea
python lab.py --tries 200 --seed 7   a longer night
"""
import argparse, csv, random
from statistics import mean

ap = argparse.ArgumentParser()
ap.add_argument("--file", default="btc.csv")
ap.add_argument("--red", type=int, default=3, help="buy after this many red days in a row")
ap.add_argument("--days", type=int, default=2, help="sell after this many days")
ap.add_argument("--tries", type=int, default=20)
ap.add_argument("--box", type=int, default=730, help="days that stay locked")
ap.add_argument("--fee", type=float, default=0.001)
ap.add_argument("--seed", type=int, default=1)
A = ap.parse_args()
R = list(csv.DictReader(open(A.file, encoding="utf-8")))
C = [float(r["close"]) for r in R]
WARM, CUT = 200, len(C) - A.box
AVG = {n: [0.0] * n + [mean(C[i - n + 1:i + 1]) for i in range(n, len(C))] for n in (50, 100, 200)}
CHANGES = {"red": [1, 2, 3, 4, 5], "days": [1, 2, 3, 5, 7, 10, 14, 21], "above": [0, 50, 100, 200], "stop": [0, 3, 5, 8, 12], "dip": [0, 1, 2, 4]}


def test(idea, a, b):
    """$10,000 from day a to day b. Buys at the close, sells at a close, pays the fee both times."""
    money, left, paid, trades = 1e4, 0, 0.0, 0
    for i in range(a, b):
        if left:
            money *= C[i] / C[i - 1]; left -= 1
            if left == 0 or (idea["stop"] and C[i] < paid * (1 - idea["stop"] / 100)):
                money *= 1 - A.fee; left = 0
        if not left and i < b - 1:
            red = all(C[i - j] < C[i - j - 1] for j in range(idea["red"]))
            deep = C[i] / C[i - idea["red"]] - 1 <= -idea["dip"] / 100
            trend = not idea["above"] or C[i] > AVG[idea["above"]][i]
            if red and deep and trend: money *= 1 - A.fee; left = idea["days"]; paid = C[i]; trades += 1
    return money, trades


def words(x):
    return (f"buy after {x['red']} red day{'s' * (x['red'] > 1)}" + (f" that fall {x['dip']}% or more" if x["dip"] else "")
            + (f", only above the {x['above']}-day average" if x["above"] else "") + f", sell after {x['days']} days" + (f" or at -{x['stop']}%" if x["stop"] else ""))


if __name__ == "__main__":
    rnd, first = random.Random(A.seed), {"red": A.red, "days": A.days, "above": 0, "stop": 0, "dip": 0}
    best, score = dict(first), test(first, WARM, CUT)[0]
    log = [f"# Night log\n\nOld years: {R[WARM]['date']} to {R[CUT - 1]['date']}. Locked box: {R[CUT]['date']} to {R[-1]['date']}.\n", "| try | one change | $10,000 became | |", "|---|---|---|---|", f"| start | {words(first)} | ${score:,.0f} | |"]
    seen, kept = {tuple(first.values())}, 0
    for n in range(1, A.tries + 1):
        while True:
            key = rnd.choice(list(CHANGES)); new = {**best, key: rnd.choice(CHANGES[key])}
            if tuple(new.values()) not in seen: break
        seen.add(tuple(new.values()))
        money, _ = test(new, WARM, CUT)
        ok = money > score
        log.append(f"| {n} | {key}: {best[key]} to {new[key]} | ${money:,.0f} | {'KEEP' if ok else 'throw away'} |")
        if ok: best, score, kept = new, money, kept + 1
    hold = lambda a, b: 1e4 * C[b - 1] / C[a - 1] * (1 - A.fee)
    rows = [("your first idea", first), ("the best of the night", best)]
    old = [test(x, WARM, CUT) for _, x in rows]; box = [test(x, CUT, len(C)) for _, x in rows]
    print(f"{A.tries} tries, {kept} kept.\n\nfirst idea: {words(first)}\nbest idea:  {words(best)}\n")
    print(f"{'$10,000 became':<24}{'old years':>12}{'locked box':>12}{'trades in box':>15}")
    for (name, _), o, b in zip(rows, old, box): print(f"{name:<24}{'$' + format(round(o[0]), ','):>12}{'$' + format(round(b[0]), ','):>12}{b[1]:>15}")
    print(f"{'just holding':<24}{'$' + format(round(hold(WARM, CUT)), ','):>12}{'$' + format(round(hold(CUT, len(C))), ','):>12}")
    good = box[1][0] > max(1e4, box[0][0], hold(CUT, len(C)))
    verdict = "IT HELD UP. Now watch it for 30 days with no money." if good else "IT WAS LUCK."
    print("\n" + verdict)
    log += ["", f"Best: {words(best)}", "", f"In the box: first ${box[0][0]:,.0f}, best ${box[1][0]:,.0f}, holding ${hold(CUT, len(C)):,.0f}", "", f"**{verdict}**"]
    open("log.md", "w", encoding="utf-8").write("\n".join(log) + "\n")
