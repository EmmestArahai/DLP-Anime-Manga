"""
TRẠM 1: INGESTION
Đọc 2 file CSV gốc, gộp thành combined_raw.csv
"""
import sys
import pandas as pd
sys.stdout.reconfigure(encoding='utf-8')

ANIME_CSV  = "../Raw_Data/MALanime.csv"
MANGA_CSV  = "../Raw_Data/MALmanga.csv"
OUTPUT_CSV = "../Output/combined_raw.csv"


def main():
    # Đọc 2 file gốc
    anime_df = pd.read_csv(ANIME_CSV)
    manga_df = pd.read_csv(MANGA_CSV)

    print(f"Anime shape : {anime_df.shape}")
    print(f"Manga shape : {manga_df.shape}")

    # Đổi tên cột index ẩn
    anime_df = anime_df.rename(columns={anime_df.columns[0]: "OriginalID"})
    manga_df = manga_df.rename(columns={manga_df.columns[0]: "OriginalID"})

    # Thêm cột Source để phân biệt
    anime_df["Source"] = "Anime"
    manga_df["Source"] = "Manga"

    # Gộp 2 dataset (outer join cột — giữ cả Episodes lẫn Volumes)
    combined_df = pd.concat([anime_df, manga_df], ignore_index=True)

    print(f"\nCombined shape  : {combined_df.shape}")
    print(f"Missing Title   : {combined_df['Title'].isna().sum()}")
    print(f"\nSample:")
    print(combined_df[["OriginalID", "Title", "Source"]].head(3).to_string(index=False))

    combined_df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")
    print(f"\n✅ Saved → {OUTPUT_CSV}")


if __name__ == "__main__":
    main()
