"""
TRẠM 2 + 3 + 4: DLP PIPELINE
  Trạm 2 — Scanner  : Layer A (Keyword) + Layer B (Genres)
  Trạm 3 — Quarantine: Tách dữ liệu sạch / bị cách ly
  Trạm 4 — Export   : Clean_Dataset.csv + Quarantine_Log.csv
"""
import sys
import pandas as pd
from tqdm import tqdm
from keywords import check_keyword, check_genres
sys.stdout.reconfigure(encoding='utf-8')

COMBINED_CSV   = "../Output/combined_raw.csv"
CRAWLED_CSV    = "../Output/crawled_full.csv"
CLEAN_OUT      = "../Output/Clean_Dataset.csv"
QUARANTINE_OUT = "../Output/Quarantine_Log.csv"


def main():
    # ── LOAD & MERGE ──────────────────────────────────────────
    print("Loading data...")
    df = pd.read_csv(COMBINED_CSV)

    crawled      = pd.read_csv(CRAWLED_CSV)
    crawled_done = (
        crawled[crawled["CrawlStatus"] == "done"][["Title", "Genres"]]
        .drop_duplicates("Title")
    )
    df = df.merge(crawled_done, on="Title", how="left")

    print(f"Total rows         : {len(df):,}")
    print(f"Rows with Genres   : {df['Genres'].notna().sum():,}")
    print(f"Rows without Genres: {df['Genres'].isna().sum():,}")

    # ── TRẠM 2: SCANNER ───────────────────────────────────────
    print("\nScanning all rows...")

    flagged_list = []
    reason_list  = []
    score_list   = []
    layer_list   = []

    for _, row in tqdm(df.iterrows(), total=len(df)):
        flagged = False
        reason  = ""
        score   = 0.0
        layer   = ""

        # Layer A: Keyword match trên Title
        is_kw, kw_reason = check_keyword(row["Title"])
        if is_kw:
            flagged, reason, score, layer = True, kw_reason, 1.0, "A-Keyword"

        # Layer B: Genres match (chỉ check nếu Layer A chưa flag)
        if not flagged:
            is_genre, genre_reason = check_genres(row.get("Genres", ""))
            if is_genre:
                flagged, reason, score, layer = True, genre_reason, 1.0, "B-Genres"

        flagged_list.append(flagged)
        reason_list.append(reason)
        score_list.append(score)
        layer_list.append(layer)

    df["Flagged"]        = flagged_list
    df["Reason"]         = reason_list
    df["Toxicity_Score"] = score_list
    df["Layer"]          = layer_list

    # ── TRẠM 3: QUARANTINE ────────────────────────────────────
    quarantine_df = df[df["Flagged"] == True].copy()
    clean_df      = df[df["Flagged"] == False].copy()

    print(f"\n{'='*42}")
    print(f"  SCAN RESULTS")
    print(f"{'='*42}")
    print(f"  Total rows : {len(df):,}")
    print(f"  Flagged    : {len(quarantine_df):,} "
          f"({len(quarantine_df)/len(df)*100:.1f}%)")
    print(f"  Clean      : {len(clean_df):,} "
          f"({len(clean_df)/len(df)*100:.1f}%)")
    print(f"\n  Flag by layer:")
    print(quarantine_df["Layer"].value_counts().to_string())
    print(f"\n  Top 10 reasons:")
    print(quarantine_df["Reason"].value_counts().head(10).to_string())

    # ── TRẠM 4: EXPORT ────────────────────────────────────────
    # Clean Dataset — giữ cấu trúc gốc
    clean_export = clean_df[[
        "OriginalID", "Title", "Rank", "Type",
        "Members", "Score", "Source"
    ]].copy()
    clean_export.to_csv(CLEAN_OUT, index=False, encoding="utf-8-sig")

    # Quarantine Log — ghi rõ chi tiết
    quarantine_log = quarantine_df[[
        "OriginalID", "Title", "Source", "Genres",
        "Toxicity_Score", "Layer", "Reason"
    ]].rename(columns={"Title": "Original_Title"})
    quarantine_log.to_csv(QUARANTINE_OUT, index=False, encoding="utf-8-sig")

    print(f"\n✅ Clean_Dataset.csv   → {len(clean_export):,} rows → Output/")
    print(f"✅ Quarantine_Log.csv  → {len(quarantine_log):,} rows → Output/")
    print("\n→ Bước tiếp theo: python step4_dashboard.py")


if __name__ == "__main__":
    main()
