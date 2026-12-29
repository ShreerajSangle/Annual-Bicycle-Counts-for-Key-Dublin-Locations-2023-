"""The three charts used in the README and brief."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

COLOURS = {"Weekday": "#257de0", "Saturday": "#f47230", "Sunday": "#00b894"}
INK, MUTED, GRID, EMPTY = "#191919", "#666666", "#e4e4e4", "#e9e9e9"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 11,
        "text.color": INK,
        "axes.edgecolor": GRID,
        "axes.labelcolor": MUTED,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "xtick.color": MUTED,
        "ytick.color": INK,
        "xtick.major.size": 0,
        "ytick.major.size": 0,
        "svg.hashsalt": "cycle-counts",
    }
)


def _finish(fig, title, subtitle, path):
    fig.text(0.02, 0.975, title, fontsize=14, fontweight="bold", va="top")
    fig.text(0.02, 0.975 - 0.42 / fig.get_figheight(), subtitle, fontsize=11, color=MUTED, va="top")
    fig.savefig(path, dpi=200, facecolor="white")
    plt.close(fig)


def _key(option):
    return Line2D([], [], marker="o", color=COLOURS[option], lw=2, ms=8, label=option)


def timing_chart(relative, names, path):
    """Weekend exposure as a multiple of the weekday level, with 95% intervals."""
    sites = list(relative["site_id"].unique())
    fig, ax = plt.subplots(figsize=(10, 6))
    fig.subplots_adjust(left=0.27, right=0.97, top=0.79, bottom=0.12)
    for option, offset in [("Saturday", -0.17), ("Sunday", 0.17)]:
        rows = relative[relative["option"] == option].set_index("site_id").loc[sites]
        y = np.arange(len(sites)) + offset
        ax.hlines(y, rows["ci_low"], rows["ci_high"], color=COLOURS[option], lw=2)
        ax.plot(rows["multiple_of_weekday"], y, "o", ms=9, color=COLOURS[option], mec="white", mew=1.5)
        for yi, value, high in zip(y, rows["multiple_of_weekday"], rows["ci_high"]):
            ax.text(
                high + 0.03,
                yi,
                f"{value:.2f}×",
                va="center",
                fontsize=10,
                bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5},
            )
    ax.axvline(1, color=MUTED, lw=1.5, ls=(0, (6, 4)), zorder=0)
    ax.text(1, -0.62, "Same as a weekday", ha="center", va="bottom", fontsize=10, color=MUTED)
    ax.set_yticks(range(len(sites)), [names[s] for s in sites])
    ax.set_ylim(len(sites) - 0.5, -0.55)
    ax.set_xlim(0.5, 3)
    ax.set_xticks([0.5, 1, 1.5, 2, 2.5, 3], ["0.5×", "1×", "1.5×", "2×", "2.5×", "3×"])
    ax.set_xlabel("Cyclist passes 10:00–16:00, as a multiple of the average weekday")
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False)
    ax.legend(handles=[_key("Saturday"), _key("Sunday")], loc="lower right", frameon=False)
    _finish(
        fig,
        "Weekend works meet about twice as many cyclists at Clontarf, but not in town",
        "Average Saturday and Sunday against the average weekday, 2023. Lines show 95% intervals.",
        path,
    )


def profile_chart(profile, names, sites, path):
    """Hour-by-hour demand at two contrasting sites."""
    fig, axes = plt.subplots(1, len(sites), figsize=(10, 5))
    fig.subplots_adjust(left=0.07, right=0.98, top=0.74, bottom=0.13, wspace=0.18)
    for ax, site in zip(axes, sites):
        ax.axvspan(10, 16, color="#f3f3f3", zorder=0)
        for option, colour in COLOURS.items():
            rows = profile[profile["day_type"] == option]
            ax.plot(rows["hour"] + 0.5, rows[site], color=colour, lw=2, solid_capstyle="round")
        ax.set_title(names[site], loc="left", fontsize=12, fontweight="bold")
        ax.set_xlim(0, 24)
        ax.set_ylim(0, 1.12 * profile[site].max())
        ax.tick_params(axis="x", pad=8)
        ax.set_xticks([0, 6, 10, 16, 20, 24], ["00:00", "06:00", "10:00", "16:00", "20:00", ""])
        ax.text(13, ax.get_ylim()[1] * 0.98, "Works window", ha="center", va="top", fontsize=9, color=MUTED)
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        ax.spines["left"].set_visible(False)
    axes[0].set_ylabel("Average cyclist passes per hour")
    fig.legend(
        handles=[Line2D([], [], color=c, lw=2, label=o) for o, c in COLOURS.items()],
        loc="upper left",
        bbox_to_anchor=(0.012, 0.865),
        ncol=3,
        frameon=False,
    )
    _finish(
        fig,
        "A commuter route and a leisure route need different timing",
        "Average passes by hour of day, 2023, public holidays excluded. Vertical scales differ.",
        path,
    )


def availability_chart(hourly, table, names, path):
    """Which counters were working on each day."""
    daily = hourly.resample("D").sum(min_count=1)
    state = np.where(daily.isna(), 0, np.where(daily.eq(0), 1, 2)).T
    fig, ax = plt.subplots(figsize=(10, 5.6))
    fig.subplots_adjust(left=0.27, right=0.86, top=0.77, bottom=0.08)
    colours = [EMPTY, COLOURS["Saturday"], COLOURS["Weekday"]]
    ax.pcolormesh(
        np.arange(state.shape[1] + 1),
        np.arange(state.shape[0] + 1),
        state,
        cmap=ListedColormap(colours),
        vmin=0,
        vmax=2,
        rasterized=True,
    )
    for y in range(1, state.shape[0]):
        ax.axhline(y, color="white", lw=5)
    ax.invert_yaxis()
    ax.set_yticks(np.arange(len(daily.columns)) + 0.5, [names[s] for s in daily.columns])
    for y, site in enumerate(daily.columns):
        ax.text(state.shape[1] + 5, y + 0.5, table.loc[site, "status"].capitalize(), va="center", fontsize=10)
    starts = [i for i, day in enumerate(daily.index) if day.day == 1 and day.month % 2 == 1]
    ax.set_xticks(starts, [daily.index[i].strftime("%b") for i in starts])
    for side in ax.spines.values():
        side.set_visible(False)
    fig.legend(
        handles=[
            Patch(color=colours[2], label="Counting"),
            Patch(color=colours[1], label="Zero all day"),
            Patch(color=colours[0], label="No reading"),
        ],
        loc="upper left",
        bbox_to_anchor=(0.012, 0.885),
        ncol=3,
        frameon=False,
    )
    accepted = int(table["status"].eq("accepted").sum())
    _finish(
        fig,
        f"Only {accepted} of {len(table)} counters are reliable enough to compare across the year",
        "Daily status of each counter, 2023",
        path,
    )


def years_chart(relative, names, years, path):
    """The same comparison in every year, one panel per counter."""
    sites = list(names)
    fig, axes = plt.subplots(2, 3, figsize=(10, 6.4), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.08, right=0.98, top=0.77, bottom=0.07, wspace=0.08, hspace=0.24)
    for ax, site in zip(axes.flat, sites):
        ax.axhline(1, color=MUTED, lw=1.5, ls=(0, (6, 4)), zorder=1)
        for i, year in enumerate(years):
            rows = relative[(relative["site_id"] == site) & (relative["year"] == year)].set_index("option")
            if rows.empty:
                ax.text(i, 1.12, "Too few\nreadings", ha="center", va="bottom", fontsize=9, color=MUTED)
                continue
            for option, offset in [("Saturday", -0.13), ("Sunday", 0.13)]:
                row = rows.loc[option]
                ax.vlines(i + offset, row["ci_low"], row["ci_high"], color=COLOURS[option], lw=2)
                ax.plot(i + offset, row["multiple_of_weekday"], "o", ms=6.5, color=COLOURS[option])
        ax.set_title(names[site], loc="left", fontsize=11, fontweight="bold")
        ax.set_xticks(range(len(years)), years)
        ax.set_xlim(-0.5, len(years) - 0.5)
        ax.set_ylim(0.5, 3)
        ax.set_yticks([1, 2, 3], ["1×", "2×", "3×"])
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        ax.spines["left"].set_visible(False)
    fig.legend(
        handles=[
            _key("Saturday"),
            _key("Sunday"),
            Line2D([], [], color=MUTED, lw=1.5, ls=(0, (6, 4)), label="Same as a weekday (1×)"),
        ],
        loc="upper left",
        bbox_to_anchor=(0.012, 0.895),
        ncol=3,
        frameon=False,
    )
    _finish(
        fig,
        "Every year, Clontarf is about twice as busy at weekends; the city is not",
        "Passes 10:00–16:00 against the average weekday. Lines show 95% intervals (some are smaller than the dot).",
        path,
    )
