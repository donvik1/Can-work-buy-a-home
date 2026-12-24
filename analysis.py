"""Can working people still afford a home? Trends, gaps and outliers, 1997 to 2025.

Reads the official ONS spreadsheet, writes results.md and six charts.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FuncFormatter
from scipy import stats

ROOT = Path(__file__).parent
SOURCE = ROOT / "data" / "ons_house_price_to_earnings.xlsx"
CHARTS = ROOT / "charts"
FIRST, PEAK, LAST = 1997, 2021, 2025
YEARS = list(range(FIRST, LAST + 1))

BLUE, ORANGE, GREY = "#257de0", "#f47230", "#b8b8b8"
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"], "font.size": 11,
    "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "axes.grid": True, "axes.axisbelow": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "xtick.major.size": 0, "ytick.major.size": 0,
})


# ---------- data

def read(sheet):
    """One ONS table, with years as whole numbers and '[x]' (no data) as missing."""
    d = pd.read_excel(SOURCE, sheet_name=sheet, header=1, na_values="[x]")
    d.columns = [str(c).replace("Year ending Sep ", "").strip() for c in d.columns]
    d = d.rename(columns={"Name": "name", "Local authority name": "name", "Country/Region name": "region"})
    d = d.rename(columns={str(y): y for y in YEARS})
    keep = [c for c in ("name", "region") if c in d]
    return d[keep + YEARS]


def tukey(values):
    """Limits beyond which a value counts as an outlier (1.5 times the interquartile range)."""
    q1, q3 = values.quantile([0.25, 0.75])
    return q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)


# ---------- charts

def canvas(title, subtitle, height=5.2):
    fig, ax = plt.subplots(figsize=(9, height))
    heading(fig, title, subtitle)
    return fig, ax


def heading(fig, title, subtitle):
    h = fig.get_figheight()
    fig.text(0.03, 1 - 0.18 / h, title, fontsize=16, fontweight="bold", va="top")
    fig.text(0.03, 1 - 0.54 / h, subtitle, fontsize=11, color=MUTED, va="top")
    fig.text(0.03, 0.10 / h, "Source: Office for National Statistics, housing affordability, 2026 release. "
             "Full-time pay, by place of work.", fontsize=8.5, color=MUTED, va="bottom")


def save(fig, name, left=0.08, right=0.96, **kw):
    h = fig.get_figheight()
    fig.subplots_adjust(top=1 - 1.05 / h, bottom=0.8 / h, left=left, right=right, **kw)
    fig.savefig(CHARTS / name, dpi=160, facecolor="white")
    plt.close(fig)


def chart_trend(ratio):
    fig, ax = canvas("A home now costs over seven years' pay, up from under four",
                     "Typical house price divided by typical yearly pay, England and Wales")
    ax.plot(YEARS, ratio, color=BLUE, lw=2.2)
    for year, dy in ((1997, -20), (2007, 12), (2009, -20), (2021, 12), (2025, -20)):
        ax.plot(year, ratio[year], "o", ms=8, color=BLUE, mec="white", mew=1.5)
        ax.annotate("%d: %.2f" % (year, ratio[year]), (year, ratio[year]), xytext=(0, dy),
                    textcoords="offset points", ha="center", fontweight="bold")
    ax.set(ylim=(0, 10.5), xlim=(1996, 2026.3), ylabel="Years of pay")
    ax.grid(axis="x", visible=False)
    save(fig, "1_trend.png")


def chart_price_pay(price, pay):
    fig, ax = canvas("House prices pulled away from pay",
                     "England and Wales, 1997 = 100. Not adjusted for inflation")
    for s, colour, label in ((price, BLUE, "House prices"), (pay, ORANGE, "Pay")):
        i = 100 * s / s[FIRST]
        ax.plot(YEARS, i, color=colour, lw=2.2)
        ax.plot(LAST, i[LAST], "o", ms=8, color=colour, mec="white", mew=1.5)
        ax.annotate("%s\n%.1f times 1997" % (label, i[LAST] / 100), (LAST, i[LAST]), xytext=(9, 0),
                    textcoords="offset points", va="center", fontweight="bold")
    ax.set(ylim=(0, 540), xlim=(1996.5, 2025.3), ylabel="Index")
    ax.grid(axis="x", visible=False)
    save(fig, "2_prices_and_pay.png", right=0.83)


def chart_regions(regions):
    r = regions.sort_values(LAST).reset_index(drop=True)
    fig, ax = canvas("London is the least affordable region, the North East the most",
                     "Typical house price divided by typical yearly pay, by region and Wales", 5.8)
    ax.hlines(r.index, r[FIRST], r[PEAK], color=GRID, lw=4)
    for year, colour in ((FIRST, GREY), (PEAK, ORANGE), (LAST, BLUE)):
        ax.plot(r[year], r.index, "o", ms=10, color=colour, mec="white", mew=1.5, label=str(year) + (" (peak)" if year == PEAK else ""))
    for i, v in enumerate(r[LAST]):
        ax.annotate("%.1f" % v, (v, i), xytext=(0, 9), textcoords="offset points", ha="center", fontsize=9.5)
    ax.set_yticks(r.index, r["name"], color=INK)
    ax.set(xlim=(0, 14), ylim=(-0.6, len(r) - 0.2), xlabel="Years of pay")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower right", frameon=False)
    save(fig, "3_regions.png", left=0.24)


def chart_spread(areas):
    fig, axes = plt.subplots(2, 1, figsize=(9, 6), sharex=True, sharey=True)
    heading(fig, "Areas where a home costs under five years' pay have almost gone",
            "Number of local areas by years of pay needed. Same %d areas in both years" % len(areas))
    bins = np.arange(0, 27, 1)
    for ax, year in zip(axes, (FIRST, LAST)):
        for part, colour in ((areas[year][areas[year] < 5], ORANGE), (areas[year][areas[year] >= 5], BLUE)):
            ax.hist(part, bins=bins, color=colour, rwidth=0.94)
        n = int((areas[year] < 5).sum())
        ax.text(0.98, 0.82, "%d: %d areas under 5 (%.0f%%)" % (year, n, 100 * n / len(areas)),
                transform=ax.transAxes, ha="right", fontweight="bold", fontsize=12)
        ax.set_ylabel("Areas")
        ax.grid(axis="x", visible=False)
    top = areas.loc[areas[LAST].idxmax()]
    axes[1].annotate("%s %.1f" % (top["name"], top[LAST]), (top[LAST] + 0.3, 2), xytext=(0, 14), textcoords="offset points",
                     ha="right", fontsize=9.5, arrowprops={"arrowstyle": "-", "color": MUTED, "lw": 0.8})
    axes[1].set(xlabel="Years of pay (orange = under 5)", xticks=range(0, 27, 5))
    save(fig, "4_spread.png", hspace=0.15)


def chart_outliers(areas):
    order = areas.groupby("region")[LAST].median().sort_values().index
    fig, ax = canvas("Every region has a spread, but one London borough stands alone",
                     "Each dot is a local area in %d. Orange = unusual for its own region" % LAST, 6.4)
    rng = np.random.default_rng(1)
    for i, region in enumerate(order):
        g = areas[areas.region == region].dropna(subset=[LAST])
        low, high = tukey(g[LAST])
        odd = (g[LAST] < low) | (g[LAST] > high)
        q1, mid, q3 = g[LAST].quantile([0.25, 0.5, 0.75])
        ax.barh(i, q3 - q1, left=q1, height=0.62, color="#cce3fd", zorder=1)
        ax.vlines(mid, i - 0.31, i + 0.31, color=INK, lw=1.8, zorder=4)
        ax.scatter(g[LAST][~odd], i + rng.uniform(-0.2, 0.2, (~odd).sum()), s=20, color=BLUE, alpha=0.65, lw=0, zorder=3)
        ax.scatter(g[LAST][odd], [i] * odd.sum(), s=60, color=ORANGE, ec="white", lw=1.2, zorder=5)
        for _, a in g[odd].iterrows():
            beside = a[LAST] == g[LAST].max() and a[LAST] < 20  # highest dot: label to its right
            ax.annotate("%s %.1f" % (a["name"], a[LAST]), (a[LAST], i), xytext=(8, -3.5) if beside else (0, 9),
                        textcoords="offset points", fontsize=9.5, zorder=6,
                        ha="left" if beside else "right" if a[LAST] > 20 else "center")
    ax.set_yticks(range(len(order)), order, color=INK)
    ax.set(xlim=(2, 27), ylim=(-0.6, len(order) - 0.2), xlabel="Years of pay (box = middle half of areas, line = median)")
    ax.grid(axis="y", visible=False)
    save(fig, "5_outliers.png", left=0.24)


def chart_scatter(m, fit):
    fig, ax = canvas("Pay explains less than half of the difference in house prices",
                     "Each dot is a local area in %d. The line shows the price you'd expect from local pay" % LAST, 6.2)
    for mask, colour, label in ((m.region != "London", BLUE, "Rest of England and Wales"), (m.region == "London", ORANGE, "London")):
        ax.scatter(m.pay[mask], m.price[mask], s=34, color=colour, alpha=0.8, ec="white", lw=0.8, label=label)
    x = np.linspace(m.pay.min(), m.pay.max(), 100)
    ax.plot(x, np.exp(fit.intercept + fit.slope * np.log(x)), color=INK, lw=1.8)
    spots = {"Kensington and Chelsea": (9, 0, "left"), "Richmond upon Thames": (-8, 4, "right"), "Redbridge": (-8, 4, "right"),
             "Tower Hamlets": (0, -16, "center"), "Cumberland": (8, -4, "left"), "Ribble Valley": (8, -4, "left")}
    for name, (dx, dy, ha) in spots.items():
        a = m[m.name == name].iloc[0]
        ax.annotate(name, (a.pay, a.price), xytext=(dx, dy), textcoords="offset points", ha=ha, fontsize=9.5)
    ax.set(xscale="log", yscale="log", xlabel="Typical full-time pay (log scale)", ylabel="Typical house price (log scale)")
    ax.set_xticks([30000, 40000, 50000, 60000, 70000])
    ax.set_yticks([150000, 250000, 500000, 1000000])
    ax.minorticks_off()
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: "£%dk" % (v / 1000)))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: "£1m" if v >= 1e6 else "£%dk" % (v / 1000)))
    ax.legend(loc="lower right", frameon=False)
    save(fig, "6_pay_and_prices.png", left=0.10)


# ---------- main

def main():
    CHARTS.mkdir(exist_ok=True)
    price, pay, ratio = (read(s).set_index("name") for s in ("1a", "1b", "1c"))
    ew = "England and Wales"
    area_price, area_pay, area = read("5a"), read("5b"), read("5c")

    both = area.dropna(subset=[FIRST, LAST])
    since = area.dropna(subset=[PEAK, LAST])
    low, high = tukey(area[LAST].dropna())
    outliers = area[(area[LAST] < low) | (area[LAST] > high)].sort_values(LAST, ascending=False)

    m = pd.DataFrame({"name": area_pay["name"], "region": area_pay.region, "pay": area_pay[LAST], "price": area_price[LAST]}).dropna()
    fit = stats.linregress(np.log(m.pay), np.log(m.price))
    t = stats.t.ppf(0.975, len(m) - 2)
    m["gap"] = m.price / np.exp(fit.intercept + fit.slope * np.log(m.pay)) - 1
    # The same question asked inside each region, so London cannot drive the answer.
    within = np.log(m[["pay", "price"]]).groupby(m.region).transform(lambda s: s - s.mean())
    inside = stats.linregress(within.pay, within.price)

    chart_trend(ratio.loc[ew])
    chart_price_pay(price.loc[ew], pay.loc[ew])
    chart_regions(ratio.drop(["England", ew]).reset_index())
    chart_spread(both)
    chart_outliers(area)
    chart_scatter(m, fit)

    r = ratio.loc[ew]
    lines = ["# Results", "", "Made by `analysis.py`. Do not edit by hand.", "",
        "## Trend", "",
        "- Years of pay needed: %.2f in %d, %.2f in %d, %.2f in %d." % (r[FIRST], FIRST, r[PEAK], PEAK, r[LAST], LAST),
        "- The highest year was %d." % r[YEARS].astype(float).idxmax(),
        "- Prices are %.1f times their %d level. Pay is %.1f times." % (price.loc[ew, LAST] / price.loc[ew, FIRST], FIRST, pay.loc[ew, LAST] / pay.loc[ew, FIRST]),
        "- Between %d and %d the ratio fell in %d of %d areas." % (PEAK, LAST, (since[LAST] < since[PEAK]).sum(), len(since)), "",
        "## Spread", "",
        "- Areas under 5 years' pay: %d of %d in %d, %d of the same %d in %d." % ((both[FIRST] < 5).sum(), len(both), FIRST, (both[LAST] < 5).sum(), len(both), LAST),
        "- Lowest and highest in %d: %s (%.1f) and %s (%.1f)." % ((LAST,) + tuple(x for i in (area[LAST].idxmin(), area[LAST].idxmax()) for x in (area.name[i], area[LAST][i]))), "",
        "## Outliers in %d" % LAST, "", "Limit across all areas: above %.1f." % high, "", "| Area | Region | Years of pay |", "|---|---|---|"]
    lines += ["| %s | %s | %.1f |" % (a["name"], a.region, a[LAST]) for _, a in outliers.iterrows()]
    lines += ["", "## Pay and prices in %d" % LAST, "",
        "- Local pay explains %.0f%% of the variation in local house prices (%d areas)." % (100 * fit.rvalue ** 2, len(m)),
        "- Where pay is 10%% higher, prices are about %.0f%% higher (95%% interval %.0f%% to %.0f%%)." % tuple(100 * (1.1 ** s - 1) for s in (fit.slope, fit.slope - t * fit.stderr, fit.slope + t * fit.stderr)),
        "- Comparing areas inside the same region, the figure is about %.0f%%." % (100 * (1.1 ** inside.slope - 1)), "",
        "| Furthest from the line | Price compared with what pay predicts |", "|---|---|"]
    far = m.sort_values("gap")
    lines += ["| %s | %+.0f%% |" % (a["name"], 100 * a.gap) for _, a in pd.concat([far.tail(3)[::-1], far.head(3)]).iterrows()]
    lines += ["", "## Missing data", "",
        "- %d of %d areas have no %d ratio, so comparisons with %d leave them out." % (area[FIRST].isna().sum(), len(area), FIRST, FIRST),
        "- No %d ratio: %s." % (LAST, ", ".join(area[area[LAST].isna()]["name"])), ""]
    (ROOT / "results.md").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
