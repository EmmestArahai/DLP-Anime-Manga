"""
TRẠM 0 (Pre-process): CRAWL GENRES & SYNOPSIS
Crawl toàn bộ 30,585 dòng từ MyAnimeList.
Hỗ trợ resume: dừng lúc nào cũng được, chạy lại tự tiếp tục.

Ước tính thời gian: ~10-12 giờ (có thể chạy nhiều phiên)
Theo dõi: Get-Content ../Output/crawl_log.txt -Wait  (PowerShell)
          tail -f ../Output/crawl_log.txt             (Mac/Linux)
"""
import sys
import os
import time
import random
import pandas as pd
import requests
from bs4 import BeautifulSoup
sys.stdout.reconfigure(encoding='utf-8')

COMBINED_CSV  = "../Output/combined_raw.csv"
OUTPUT_CSV    = "../Output/crawled_full.csv"
CHECKPOINT_N  = 100   # Lưu checkpoint mỗi N dòng

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0.0.0 Safari/537.36"
}


def crawl_one(url: str, retries: int = 2):
    """Crawl 1 trang MAL, trả về (genres, synopsis) hoặc (None, None)."""
    for attempt in range(retries + 1):
        try:
            resp = requests.get(url, headers=HEADERS, timeout=10)
            if resp.status_code == 429:
                wait = 60 * (attempt + 1)
                print(f"  Rate limited! Sleeping {wait}s...")
                time.sleep(wait)
                continue
            if resp.status_code != 200:
                return None, None

            soup = BeautifulSoup(resp.text, "html.parser")

            # Genres: link có href chứa "/genre/"
            genre_tags = soup.find_all(
                "a", href=lambda h: h and "/genre/" in h
            )
            genres = ", ".join(
                dict.fromkeys([g.get_text(strip=True) for g in genre_tags])
            )

            # Synopsis: thử cả <p> và <span>
            synopsis_tag = soup.find(["p", "span"], itemprop="description")
            synopsis = synopsis_tag.get_text(strip=True) if synopsis_tag else ""

            return genres, synopsis

        except Exception as e:
            print(f"  Error: {e}")
            return None, None

    return None, None


def build_dataframe():
    """
    Load combined_raw.csv và khởi tạo crawled_full.csv.
    Nếu crawled_full.csv đã tồn tại → resume từ đó.
    """
    if os.path.exists(OUTPUT_CSV):
        print(f"Found existing checkpoint → resuming from {OUTPUT_CSV}")
        return pd.read_csv(OUTPUT_CSV)

    print("First run — building crawl dataframe from combined_raw.csv...")
    df = pd.read_csv(COMBINED_CSV)
    df["Genres"]      = ""
    df["Synopsis"]    = ""
    df["CrawlStatus"] = "pending"
    df.to_csv(OUTPUT_CSV, index=False)
    return df


def main():
    df          = build_dataframe()
    pending_idx = df[df["CrawlStatus"] == "pending"].index.tolist()
    total_done  = (df["CrawlStatus"] == "done").sum()

    print(f"\nTotal rows   : {len(df):,}")
    print(f"Already done : {total_done:,}")
    print(f"Pending      : {len(pending_idx):,}")
    print("\nStarting crawl... (Ctrl+C để dừng, tự resume lần sau)\n")

    for count, idx in enumerate(pending_idx):
        url   = df.at[idx, "page_url"]
        title = df.at[idx, "Title"]

        genres, synopsis = crawl_one(url)

        if genres is not None:
            df.at[idx, "Genres"]      = genres
            df.at[idx, "Synopsis"]    = synopsis
            df.at[idx, "CrawlStatus"] = "done"
            print(f"[{count+1}/{len(pending_idx)}] OK  : "
                  f"{str(title)[:40]:40s} | {str(genres)[:45]}")
        else:
            df.at[idx, "CrawlStatus"] = "failed"
            print(f"[{count+1}/{len(pending_idx)}] FAIL: {str(title)[:40]}")

        # Random delay để tránh rate-limit
        time.sleep(random.uniform(0.8, 1.5))

        # Checkpoint
        if (count + 1) % CHECKPOINT_N == 0:
            df.to_csv(OUTPUT_CSV, index=False)
            done    = (df["CrawlStatus"] == "done").sum()
            pending = (df["CrawlStatus"] == "pending").sum()
            print(f"\n--- Checkpoint [{count+1}] | "
                  f"Done: {done:,} | Remaining: {pending:,} ---\n")

    # Lưu lần cuối
    df.to_csv(OUTPUT_CSV, index=False)
    done   = (df["CrawlStatus"] == "done").sum()
    failed = (df["CrawlStatus"] == "failed").sum()

    print(f"\n✅ Crawl complete!")
    print(f"   Done   : {done:,}")
    print(f"   Failed : {failed:,}")
    print(f"   Saved  → {OUTPUT_CSV}")


if __name__ == "__main__":
    main()
