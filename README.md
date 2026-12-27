# A night worker for your trading idea

![6 pages: a night worker for a trading idea](cover.png)

You sleep. It changes one thing in your idea, tests it on real Bitcoin days, keeps it only if it is better, and starts again. The last 2 years are locked in a box that opens **once**.

## Run it

You need Python. Nothing else to install, no account, no key.

```
$ python lab.py

20 tries, 9 kept.

first idea: buy after 3 red days, sell after 2 days
best idea:  buy after 2 red days, only above the 100-day average, sell after 21 days or at -3%

$10,000 became             old years  locked box  trades in box
your first idea               $9,578     $15,357             64
the best of the night       $164,959      $9,884             18
just holding                 $82,580      $4,912

IT WAS LUCK.
```

That is the real result. The best idea of the night looked like a fortune on the old years. In the box it lost money. All tries, bad ones too, are in [`log.md`](log.md).

## Change it

| You type | You get |
|---|---|
| `python lab.py --red 2 --days 5` | your own idea |
| `python lab.py --tries 200` | a longer night |
| `python lab.py --seed 7` | another night |
| `python lab.py --box 365` | lock only the last year |

## 3 rules

1. Change one thing at a time. Else you don't know what helped.
2. Write down every try. Hiding the bad ones is how people fool themselves.
3. Open the box once. After the second look it isn't a test any more.

The loop comes from [karpathy/autoresearch](https://github.com/karpathy/autoresearch). There it trains AI models, here it tests a trading idea.

Made with Claude Code by [@EnthusiastXBT](https://x.com/EnthusiastXBT).
