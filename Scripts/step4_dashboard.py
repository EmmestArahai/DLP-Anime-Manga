"""
TRẠM 4 (Export): DASHBOARD REPORT
Tạo dashboard_report.png thống kê kết quả DLP scan.
"""
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
sys.stdout.reconfigure(encoding='utf-8')

QUARANTINE_CSV = "../Output/Quarantine_Log.csv"
CLEAN_CSV      = "../Output/Clean_Dataset.csv"
OUTPUT_PNG     = "../Output/dashboard_report.png"

COLORS = {
    "clean"  : "#4CAF50",
    "flagged": "#F44336",
    "keyword": "#FF9800",
    "genres" : "#2196F3",
    "anime"  : "#9C27B0",
    "manga"  : "#00BCD4",
    "bg"     : "#FAFAFA",
}


def main():
    quarantine = pd.read_csv(QUARANTINE_CSV)
    clean      = pd.read_csv(CLEAN_CSV)

    total   = len(quarantine) + len(clean)
    n_flag  = len(quarantine)
    n_clean = len(clean)

    sources        = ["Anime", "Manga"]
    source_clean   = clean["Source"].value_counts()
    source_flag    = quarantine["Source"].value_counts()
    flag_rates     = {
        s: round(source_flag.get(s, 0) /
                 (source_clean.get(s, 0) + source_flag.get(s, 0)) * 100, 1)
        for s in sources
    }

    # ── SETUP ─────────────────────────────────────────────────
    plt.rcParams.update({
        "font.family"      : "DejaVu Sans",
        "font.size"        : 11,
        "axes.spines.top"  : False,
        "axes.spines.right": False,
    })

    fig = plt.figure(figsize=(18, 12), facecolor=COLORS["bg"])
    fig.suptitle(
        "AI-Powered Data Loss Prevention (DLP)\n"
        "Anime & Manga Dataset — Scan Report",
        fontsize=18, fontweight="bold", y=0.98, color="#212121"
    )
    gs = fig.add_gridspec(2, 3, hspace=0.45, wspace=0.35,
                          left=0.07, right=0.97, top=0.90, bottom=0.08)

    # ── CHART 1: Donut — Overview ──────────────────────────────
    ax1 = fig.add_subplot(gs[0, 0])
    wedges, _, autotexts = ax1.pie(
        [n_clean, n_flag],
        labels     =["Clean", "Flagged"],
        colors     =[COLORS["clean"], COLORS["flagged"]],
        autopct    ="%1.1f%%",
        startangle =90,
        wedgeprops =dict(width=0.5, edgecolor="white", linewidth=2),
        textprops  ={"fontsize": 12},
    )
    for at in autotexts:
        at.set_fontsize(13)
        at.set_fontweight("bold")
    ax1.set_title("Dataset Overview", fontweight="bold", pad=15)
    ax1.text(0, -1.35, f"Total: {total:,} titles",
             ha="center", fontsize=10, color="#555")

    # ── CHART 2: Bar — Flag by Layer ───────────────────────────
    ax2 = fig.add_subplot(gs[0, 1])
    layer_counts = quarantine["Layer"].value_counts()
    bar_colors   = [COLORS["keyword"] if "Keyword" in l else COLORS["genres"]
                    for l in layer_counts.index]
    bars2 = ax2.bar(layer_counts.index, layer_counts.values,
                    color=bar_colors, edgecolor="white", linewidth=1.5, width=0.5)
    for bar, val in zip(bars2, layer_counts.values):
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 8,
                 f"{val:,}", ha="center", fontweight="bold", fontsize=12)
    ax2.set_title("Flagged by Detection Layer", fontweight="bold", pad=15)
    ax2.set_ylabel("Count")
    ax2.set_ylim(0, layer_counts.max() * 1.18)
    ax2.set_facecolor(COLORS["bg"])
    ax2.legend(handles=[
        mpatches.Patch(color=COLORS["keyword"], label="A — Keyword"),
        mpatches.Patch(color=COLORS["genres"],  label="B — Genres"),
    ], fontsize=9)

    # ── CHART 3: Horizontal Bar — Top Reasons ──────────────────
    ax3 = fig.add_subplot(gs[0, 2])
    top_reasons   = quarantine["Reason"].value_counts().head(10)
    reason_colors = [COLORS["keyword"] if "Keyword" in r else COLORS["genres"]
                     for r in top_reasons.index]
    bars3 = ax3.barh(top_reasons.index[::-1], top_reasons.values[::-1],
                     color=reason_colors[::-1], edgecolor="white", linewidth=1)
    for bar, val in zip(bars3, top_reasons.values[::-1]):
        ax3.text(bar.get_width() + 5, bar.get_y() + bar.get_height() / 2,
                 str(val), va="center", fontsize=9, fontweight="bold")
    ax3.set_title("Top 10 Flag Reasons", fontweight="bold", pad=15)
    ax3.set_xlabel("Count")
    ax3.set_xlim(0, top_reasons.max() * 1.2)
    ax3.set_facecolor(COLORS["bg"])

    # ── CHART 4: Grouped Bar — Anime vs Manga ──────────────────
    ax4 = fig.add_subplot(gs[1, 0])
    x  = np.arange(len(sources))
    w  = 0.35
    b1 = ax4.bar(x - w / 2,
                 [source_clean.get(s, 0) for s in sources], w,
                 label="Clean",   color=COLORS["clean"],   edgecolor="white")
    b2 = ax4.bar(x + w / 2,
                 [source_flag.get(s, 0) for s in sources], w,
                 label="Flagged", color=COLORS["flagged"], edgecolor="white")
    for bars, vals in [(b1, [source_clean.get(s, 0) for s in sources]),
                       (b2, [source_flag.get(s, 0)  for s in sources])]:
        for bar, val in zip(bars, vals):
            ax4.text(bar.get_x() + bar.get_width() / 2,
                     bar.get_height() + 50,
                     f"{val:,}", ha="center", fontsize=9, fontweight="bold")
    ax4.set_title("Anime vs Manga Breakdown", fontweight="bold", pad=15)
    ax4.set_xticks(x)
    ax4.set_xticklabels(sources, fontsize=12)
    ax4.set_ylabel("Count")
    ax4.legend(fontsize=10)
    ax4.set_facecolor(COLORS["bg"])

    # ── CHART 5: Bar — Flag Rate by Source ─────────────────────
    ax5 = fig.add_subplot(gs[1, 1])
    bars5 = ax5.bar(sources, [flag_rates[s] for s in sources],
                    color=[COLORS["anime"], COLORS["manga"]],
                    edgecolor="white", linewidth=1.5, width=0.4)
    for bar, s in zip(bars5, sources):
        ax5.text(bar.get_x() + bar.get_width() / 2,
                 bar.get_height() + 0.05,
                 f"{flag_rates[s]}%",
                 ha="center", fontsize=14, fontweight="bold")
    ax5.set_title("Flag Rate by Source (%)", fontweight="bold", pad=15)
    ax5.set_ylabel("Flag Rate (%)")
    ax5.set_ylim(0, max(flag_rates.values()) * 1.3)
    ax5.set_facecolor(COLORS["bg"])

    # ── CHART 6: Summary Text Box ───────────────────────────────
    ax6 = fig.add_subplot(gs[1, 2])
    ax6.axis("off")
    ax6.set_facecolor(COLORS["bg"])
    kw_count    = (quarantine["Layer"] == "A-Keyword").sum()
    genre_count = (quarantine["Layer"] == "B-Genres").sum()
    summary = (
        f"  SUMMARY STATISTICS\n"
        f"  {'─'*28}\n\n"
        f"  Total Titles Scanned : {total:>7,}\n"
        f"  Clean Titles         : {n_clean:>7,}\n"
        f"  Flagged Titles       : {n_flag:>7,}\n"
        f"  Flag Rate            : {n_flag/total*100:>6.1f}%\n\n"
        f"  Detection Method\n"
        f"  {'─'*28}\n\n"
        f"  Layer A (Keyword)    : {kw_count:>7,}\n"
        f"  Layer B (Genres)     : {genre_count:>7,}\n\n"
        f"  Source Breakdown\n"
        f"  {'─'*28}\n\n"
        f"  Anime flagged : {source_flag.get('Anime',0):>5,} "
        f"({flag_rates.get('Anime',0)}%)\n"
        f"  Manga flagged : {source_flag.get('Manga',0):>5,} "
        f"({flag_rates.get('Manga',0)}%)\n"
    )
    ax6.text(0.05, 0.95, summary,
             transform=ax6.transAxes,
             fontsize=11, verticalalignment="top", fontfamily="monospace",
             bbox=dict(boxstyle="round,pad=0.8", facecolor="white",
                       edgecolor="#BDBDBD", linewidth=1.5))

    # ── EXPORT ────────────────────────────────────────────────
    plt.savefig(OUTPUT_PNG, dpi=150, bbox_inches="tight",
                facecolor=COLORS["bg"])
    plt.close()
    print(f"✅ Dashboard saved → {OUTPUT_PNG}")


if __name__ == "__main__":
    main()
