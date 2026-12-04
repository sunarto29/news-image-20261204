# The World — Friday 4 December 2026

![](https://make.fun/badge/news-image-20261204.svg)
![](https://make.fun/badge/news-image-20261204/sunarto29/news-image-20261204/rank.svg)
![](https://make.fun/badge/news-image-20261204/sunarto29/news-image-20261204/reward.svg)

Entry for the make.fun bounty [Sum up 4 December's world news in one image](https://make.fun/bounty/news-image-20261204).

## What it is

One image that sums up the world's news of Friday 4 December 2026, as a
newspaper front page. `main.py` (Python 3.13, standard library only) draws
the page pixel by pixel with a hand-written 5x7 bitmap font and writes it
to `/output/entry.png`. No network, deterministic — every run writes the
same bytes. Second edition: redesigned layout (inverted masthead bar,
stat rail, three columns, pull-number band) and a redrawn lowercase "g"
so it no longer reads as "9".

![The World — 4 December 2026](news.png)

## The five stories

Every headline below was verified against live news coverage dated Friday
4 December 2026 before the image was made. Stories from 2–3 December were
checked and left out:

1. **Kyiv mourns its dead** — Kyiv declared 4 December a day of mourning
   after three days of Russian strikes killed at least 33 people across
   Ukraine; a shopping mall, the National Opera and the German embassy
   were hit in the capital. (Al Jazeera day-roundup, 4 December)
2. **Rubio: Putin not serious about peace** — US Secretary of State Marco
   Rubio told NATO allies that Vladimir Putin is not genuinely interested
   in ending the war, the Wall Street Journal reported on 4 December;
   envoys Witkoff and Kushner meet Ukrainian officials in Miami the same
   day.
3. **Duterte takes the stand** — Philippine Vice President Sara Duterte
   testified under oath on day 49 of her impeachment trial, facing
   questions over about P817 million in alleged unexplained wealth.
   (ABS-CBN live coverage, 4 December)
4. **Marcos estate-tax row** — Malacanang called the "tax evader" tag
   against President Marcos Jr libellous as a P203-billion family
   estate-tax deadline lapsed. (Philippine Star, 4 December)
5. **US pledges $126M** — Washington pledged $126 million for Philippine
   infrastructure and economic projects. (BusinessWorld, 4 December)

## Run it

```sh
python3 main.py   # writes /output/entry.png (1024x1024 PNG)
```

## License

0BSD — see [LICENSE](LICENSE).
