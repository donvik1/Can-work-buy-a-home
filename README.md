# Can working people still afford a home?

Trends, gaps and outliers in 29 years of official data, covering 318 local areas in England and Wales.

**Short answer:** it is much harder than in 1997, but a little easier than in 2021. In 1997 a typical home cost 3.55 years of typical full-time pay. By 2021 it was 8.95 years. In 2025 it was 7.55.

![Years of pay needed to buy a home, 1997 to 2025](Charts/1_trend.png)

## What the data shows

### 1. Prices grew about twice as much as pay
House prices are 4.9 times their 1997 level. Pay is 2.3 times. Neither is adjusted for inflation.

![House prices and pay since 1997](Charts/2_prices_and_pay.png)

### 2. Where you work matters a lot
London needs 10.6 years of pay and the North East needs 5.0. Every region is better than in 2021 and worse than in 1997.

![Affordability by region](Charts/3_regions.png)

### 3. Affordable areas have nearly disappeared
In 1997, 255 of 289 areas cost under five years' pay. In 2025, 20 of the same 289 did.

![Spread of areas in 1997 and 2025](Charts/4_spread.png)

### 4. A few places are far outside the normal range
Kensington and Chelsea needs 25.2 years of pay. Richmond upon Thames (17.6) and Westminster (16.0) are also outliers across England and Wales. Others, such as Plymouth and Cotswold, are only unusual for their own region.

![Outliers by region](Charts/5_outliers.png)

### 5. Local pay is only part of the story
Local pay explains 43% of the variation in house prices between areas. Tower Hamlets has some of the highest pay, but its homes cost about half of what that pay would predict.

![Pay and house prices by area](Charts/6_pay_and_prices.png)

## Conclusions

Homes have become more affordable since 2021, but buying one still takes 7.55 years' pay, compared with 3.55 in 1997. The biggest change is at the cheaper end: 255 of 289 areas needed less than five years' pay in 1997, and only 20 of the same 289 do now. Local pay explains only 43% of the difference in prices between areas, so other things matter too. A useful next step would be to add mortgage rates, because the price alone doesn't show what buyers pay each month.

## Methods

- **Years of pay:** the typical (median) house price divided by typical full-time yearly pay.
- **Outliers:** more than 1.5 times the interquartile range beyond the middle half of areas.
- **Pay and prices:** a straight-line fit on log values, so results read as percentages. Where pay is 10% higher, prices are about 21% higher (95% interval 18% to 24%). Inside the same region, the figure is about 9%, so much of the link comes from differences between regions.

## Limits

- **A link is not a cause.** Higher pay may push prices up, but jobs, transport and housing supply matter too.
- **Pay is by workplace.** Many people live in one area and work in another. That matters most around London.
- **Neighbouring areas are alike,** so the 18% to 24% interval is probably too narrow.
- **Mortgage rates and deposits are not included.** A lower ratio does not always mean a home is easier to buy.
- **1997 and 1998 pay** was measured slightly differently, and 29 areas have no 1997 figure.
- **2025 pay** is provisional and may be revised.

## Run it

```
python3 -m pip install -r requirements.txt
python3 analysis.py
```

This remakes `results.md` and every chart.

## Source

Office for National Statistics, [House price to workplace-based earnings ratio](https://www.ons.gov.uk/peoplepopulationandcommunity/housing/datasets/ratioofhousepricetoworkplacebasedearningslowerquartileandmedian), 2026 release. Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Adapted from Land Registry data.

## How it was made

The code, charts and first draft of this page were made with Claude Code.
