# Open Doors: a partner desk

> **Which partners should you approach first?** The biggest, not the fastest growing. A year later they had 2.5 times the shops.

**Which five companies should a partnerships intern at BiteSpeed approach first, what should the first message say, and what terms are worth agreeing?** This project answers that with four years of public counts of the tools that online shops use.

**[Walk through the doors](https://harshpaswanpro.github.io/open-doors-partner-desk/)** (works on a phone too)

![Tour of the 3D doors](assets/tour.gif)

## The short version

- BiteSpeed helps online shops message, call and support their buyers. Its best partners are companies those shops already use for something else, such as payments, reviews or loyalty points.
- I followed 46 tools from November 2022 to November 2026. That left 34 possible partners. Nine others sell what BiteSpeed sells, so they are treated as rivals.
- **Approach these five first:** Judge.me (18,230 shop sites in India), Razorpay (8,955), GoAffPro (2,048), Smile (1,203) and Swym Wishlist Plus (978).
- **Pick by size, not by speed.** I stood in three past Novembers, picked five partners, and looked again a year later. The biggest of each kind had 74,497 shop sites. The fastest growing had 30,141.
- **Fast growth is often a counting change.** Judge.me went from 8,551 to 14,882 in two months. The scanner probably got better at spotting it, so the desk says to check that number before quoting it.

![Shop sites reached by four ways of choosing partners](assets/picks.png)

| Way of choosing | All partners, 3 tests | Without Judge.me and Razorpay |
|---|---:|---:|
| Biggest of each kind | **74,497** | **22,305** |
| Gained the most shops | 52,204 | 15,159 |
| Fastest growing | 30,141 | 7,600 |
| Any five kinds, average | 16,349 | 9,558 |
| Best possible | 74,654 | 22,632 |

Two giants could have decided the result alone, so the last column leaves them out. Size still wins.

## Three places to visit

| Place | What you do there |
|---|---|
| **The doors** | You have five meetings. Choose a door, choose your opening line, then agree terms. The door opens only when both sides turn a key. |
| **Past years** | Pick five partners in 2023, 2024 or 2025, run the year and see how large they became. |
| **How sure?** | See where the counts are weak, including for BiteSpeed itself. |

The other side of each deal is played by the page. It does not speak for the real company.

## Made for the person doing the outreach

| File | What it holds |
|---|---|
| [playbook/partner_pipeline.xlsx](playbook/partner_pipeline.xlsx) | All 34 partners with a joint offer, a first question, a stage, a next step date, a deal calculator and a live summary |
| [playbook/OUTREACH.md](playbook/OUTREACH.md) | The first message, a 20 minute call plan, answers to common pushback and what to report each week |

## The deal desk

A partner's shops are turned into expected sign-ups, then into money for both sides. It also gives the **walk-away share**: the highest share of the monthly fee you can give and still not lose money.

| Partner | Highest share over 12 months |
|---|---:|
| Judge.me | 67% |
| Razorpay | 64% |
| GoAffPro | 46% |
| Smile | 28% |
| Swym Wishlist Plus | 19% |

At a 20% share, a partner needs about 1,000 shop sites to repay the setup work. **The prices and reply rates behind this are placeholders in [config.yml](config.yml), not BiteSpeed's figures.** Replace them before using any answer.

## Run it

```
pip install -e ".[dev]"
opendoors shortlist                      # who to approach first, and what to check
opendoors test                           # pick in the past, look a year later
opendoors deal razorpay --share 0.3      # what each side would earn
opendoors report                         # rebuild the results, chart, page and workbook
opendoors fetch                          # get the latest counts from HTTP Archive
pytest -q
```

To add a partner, add one line to [data/partners.csv](data/partners.csv) and run `opendoors fetch`.

## How the list is made

1. HTTP Archive visits millions of websites every month and records the tools it recognises on each one. I use the sites that are popular with Chrome users in India.
2. Each count is the middle value of three months. In August 2024, 23 of 34 tools fell together. That was the scan, not the market, and one odd month cannot change the list.
3. A fall of 35% or a rise of 60% inside two months is flagged as a likely counting change.
4. Tools that compete with BiteSpeed are removed. The biggest tool of each kind is kept, so five meetings do not go to five review apps.

## What this cannot tell you

- **The counts are a floor.** The scanner sees BiteSpeed on only 5 sites in India, while BiteSpeed's website says 6,000+ brands worldwide. A small number can mean the scanner does not know a tool well.
- "India" means sites visited by people in India. Some of those shops are based elsewhere.
- A shop that uses two tools is counted for both. The data does not show which shops overlap, so totals are not numbers of different shops.
- Size wins the test partly because large tools tend to stay large. The test does not show that a large company will say yes.
- I decided who is a partner and who is a rival by reading what each tool sells. Nobody was contacted.

## Data

Monthly technology counts from the [HTTP Archive](https://httparchive.org) technology report. Facts about BiteSpeed come from [bitespeed.co](https://www.bitespeed.co).

This is an independent student project, built with AI assistance. It is not connected with BiteSpeed or any company named here.

**[See all my projects](https://harshpaswanpro.github.io/)** in one room.
