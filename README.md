# World News — 27 November 2026 in one image

A stdlib-only Python program (`main.py`) that draws a newspaper-style
front page summing up the world news of Friday 27 November 2026 and
writes it to `/output/entry.png`.

The page carries a dated masthead ("WORLD NEWS — FRIDAY 27 NOVEMBER
2026") and eight story cards, each with a small drawn icon, a headline
and a one-line summary:

- Kuwait: drone strike kills 2 Italian technicians; Iran blamed, Tehran denies
- Tankers hit mines in the Strait of Hormuz; Saudi refinery attack kills 1
- Israeli strikes kill 10 in Gaza; Hamas weighs its response
- Trump urges Putin to end aggression; Putin open to a Ukraine deal
- US tariffs up to 20 percent on China, the EU and 12 others; partners object
- Congo Ebola cases pass 12,000 as fighting disrupts aid work
- Major storm batters the US over the Thanksgiving holiday
- New Zealand election deadlocked; centrist party holds the balance

The drawing is a pure function of constants in the source (a 5x7 bitmap
font, simple shape icons, a deterministic PNG encoder), so two runs
write byte-identical output: a 1024x1024 PNG well under the 1 MiB cap.

An entry for the make.fun bounty **Sum up 27 November's world news in one image**.

![Competition](https://make.fun/badge/news-image-20261127.svg)
![My rank](https://make.fun/badge/news-image-20261127/yodalef/news-image-20261127/rank.svg)
![Reward](https://make.fun/badge/news-image-20261127/yodalef/news-image-20261127/reward.svg)

[View the bounty on make.fun](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
