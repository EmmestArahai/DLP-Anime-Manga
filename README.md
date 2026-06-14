# AI-Powered Data Loss Prevention (DLP)
### Anime & Manga Dataset — MyAnimeList

Hệ thống quét 30,585 titles từ MyAnimeList, phát hiện nội dung nhạy cảm (18+, Gore, Độc hại) bằng Keyword Matching kết hợp MAL Genres Metadata, sau đó cách ly và xuất báo cáo.

---

## Kết quả

| Metric | Giá trị |
|--------|---------|
| Tổng titles quét | 30,585 |
| Clean titles | 26,201 (85.7%) |
| Flagged titles | 4,384 (14.3%) |
| Layer A — Keyword | 219 |
| Layer B — Genres | 4,165 |
| Anime flag rate | 9.4% |
| Manga flag rate | 17.9% |

---

## Cấu trúc thư mục

```
AI_DLP_Project/
├── Raw_Data/
│   ├── MALanime.csv              ← Input: 12,774 anime titles
│   └── MALmanga.csv              ← Input: 17,811 manga titles
│
├── Output/                       ← Tự động tạo ra khi chạy
│   ├── combined_raw.csv          ← Bước 1: anime + manga gộp lại
│   ├── crawled_full.csv          ← Bước 2: có thêm Genres & Synopsis
│   ├── Clean_Dataset.csv         ← Bước 3: 26,201 titles sạch
│   ├── Quarantine_Log.csv        ← Bước 3: 4,384 titles bị cách ly
│   └── dashboard_report.png      ← Bước 4: báo cáo trực quan
│
└── Scripts/
    ├── keywords.py               ← Keyword list, Whitelist, Genres list
    ├── step1_ingestion.py        ← Đọc & gộp 2 CSV
    ├── step2_crawl_full.py       ← Crawl Genres từ MAL (resume được)
    ├── step3_dlp_pipeline.py     ← Scan + Quarantine + Export
    └── step4_dashboard.py        ← Vẽ dashboard_report.png
```

---

## Cài đặt

**Yêu cầu:** Python 3.9+, kết nối internet (để crawl MAL)

```bash
# 1. Tạo thư mục dự án
mkdir AI_DLP_Project && cd AI_DLP_Project
mkdir Raw_Data Output Scripts

# 2. Copy MALanime.csv và MALmanga.csv vào Raw_Data/

# 3. Copy 5 files trong Scripts/ vào thư mục Scripts/

# 4. Tạo môi trường ảo
python -m venv venv

# Windows
venv\Scripts\activate
# Mac/Linux
source venv/bin/activate

# 5. Cài thư viện
pip install pandas matplotlib seaborn tqdm requests beautifulsoup4
```

---

## Chạy dự án

### Bước 1 — Ingestion

Đọc 2 file CSV gốc, gộp thành 1 dataset thống nhất.

```bash
cd Scripts
python step1_ingestion.py
```

```
# Log thành công
Anime shape : (12774, 10)
Manga shape : (17811, 10)
Combined shape  : (30585, 13)
✅ Saved → ../Output/combined_raw.csv
```

---

### Bước 2 — Crawl Genres từ MyAnimeList (bước này chạy rất chậm và lâu, có thể lên tới gần 20 tiếng, nếu có thể thì tải sẵn file crawl_full.csv rồi chạy bước tiếp theo)

Crawl Genres và Synopsis cho toàn bộ 30,585 titles.
Script hỗ trợ **resume tự động** — dừng lúc nào cũng được, chạy lại sẽ tiếp tục từ chỗ dừng.

```bash
python step2_crawl_full.py
```

**Theo dõi tiến trình (mở terminal khác):**
```bash
# PowerShell
Get-Content ../Output/crawl_log.txt -Wait

# Mac/Linux
tail -f ../Output/crawl_log.txt
```

**Chạy nhiều phiên (khuyến nghị):**
```bash
# Dừng bất cứ lúc nào: Ctrl+C
# Chạy lại: lệnh cũ, tự resume
python step2_crawl_full.py
```

> ⏱ Ước tính thời gian: ~10-12 giờ cho 30,585 dòng (delay 0.8-1.5s/request để tránh rate-limit từ MAL). Có thể chạy qua đêm hoặc chia nhiều phiên.

```
# Log thành công
✅ Crawl complete!
   Done   : 30,497
   Failed : 88
   Saved  → ../Output/crawled_full.csv
```

---

### Bước 3 — DLP Pipeline

Quét toàn bộ dataset qua 2 layer, cách ly các titles nhạy cảm, xuất file kết quả.

```bash
python step3_dlp_pipeline.py
```

```
# Log thành công
==========================================
  SCAN RESULTS
==========================================
  Total rows : 30,585
  Flagged    : 4,384 (14.3%)
  Clean      : 26,201 (85.7%)

  Flag by layer:
  B-Genres     4165
  A-Keyword     219

✅ Clean_Dataset.csv   → 26,201 rows → Output/
✅ Quarantine_Log.csv  → 4,384 rows  → Output/
```

---

### Bước 4 — Dashboard

Vẽ biểu đồ thống kê kết quả scan.

```bash
python step4_dashboard.py
```

```
# Log thành công
✅ Dashboard saved → ../Output/dashboard_report.png
```

---

## Kiến trúc hệ thống

```
MALanime.csv ──┐
               ├──► combined_raw.csv ──► [Crawl MAL] ──► crawled_full.csv
MALmanga.csv ──┘                                                │
                                                                ▼
                                              ┌─────────────────────────────┐
                                              │  SCANNER (2 Layers)         │
                                              │                             │
                                              │  Layer A: Keyword Match     │
                                              │  25 từ khóa + 6 whitelist   │
                                              │                             │
                                              │  Layer B: Genres Match      │
                                              │  10 sensitive genres        │
                                              └──────────────┬──────────────┘
                                                             │
                                               ┌─────────────┴─────────────┐
                                               │                           │
                                               ▼                           ▼
                                        Flagged (14.3%)           Clean (85.7%)
                                               │                           │
                                               ▼                           ▼
                                      Quarantine_Log.csv        Clean_Dataset.csv
                                               │                           │
                                               └─────────────┬─────────────┘
                                                             ▼
                                                    dashboard_report.png
```

---

## Chi tiết Detection Rules

### Layer A — Keyword Match (trên Title)

Kiểm tra whitelist trước để loại false positive, sau đó kiểm tra keyword:

```python
# Whitelist (bỏ qua nếu title chứa các từ này)
"futari"      # 二人 = hai người
"futatsu"     # 二つ = hai cái
"futago"      # 双子 = sinh đôi
"futaba"      # 双葉 = tên riêng
"futagoza"
"futagashira"

# Sensitive keywords
"hentai", "ecchi", "r18", "r-18", "18+", "nsfw", "uncensored",
"futanari", "bondage", "bdsm", "guro", "gore", "snuff", "torture",
"necrophilia", "cannibal", "loli", "shota", "lolicon", "shotacon",
"vore", "scat", "incest"
```

### Layer B — Genres Match (từ MAL metadata)

```python
"hentai", "ecchi", "erotica",
"boys love", "girls love",
"gore", "guro",
"explicit sex", "nudity", "sexual violence"
```

**Ưu tiên:** Layer A chạy trước. Nếu đã flag → bỏ qua Layer B.
**Toxicity Score:** 1.0 nếu bị flag bởi bất kỳ layer nào, 0.0 nếu sạch.

---

## Định dạng Output

### `Clean_Dataset.csv`

| Cột | Mô tả |
|-----|-------|
| OriginalID | ID gốc từ MAL dataset |
| Title | Tên tác phẩm |
| Rank | Xếp hạng trên MAL |
| Type | TV / Movie / OVA / Manga... |
| Members | Số thành viên MAL theo dõi |
| Score | Điểm trung bình MAL (0-10) |
| Source | Anime hoặc Manga |

### `Quarantine_Log.csv`

| Cột | Mô tả |
|-----|-------|
| OriginalID | ID gốc |
| Original_Title | Tên gốc trước khi bị cách ly |
| Source | Anime hoặc Manga |
| Genres | Genres từ MAL |
| Toxicity_Score | 1.0 (bị flag) |
| Layer | A-Keyword hoặc B-Genres |
| Reason | Lý do cụ thể — vd: `Genre: Ecchi`, `Keyword: loli` |

---

## Ghi chú kỹ thuật

**Tại sao không dùng NLP model?**

Đã thử nghiệm 3 hướng trước khi chốt kiến trúc hiện tại:

- `unitary/toxic-bert` — False positive cao ("Kill la Kill" = 0.90 toxic) vì model train trên Wikipedia comments, không phải tên tác phẩm
- `distilbert-nsfw-text-classifier` — Kết quả gần như ngẫu nhiên với input ngắn (tên anime thường < 10 tokens)
- Fine-tune DistilBERT trên Title+Synopsis — F1-Sensitive chỉ đạt 0.39 do Synopsis của nhiều title quá ngắn hoặc không liên quan

**Kết luận:** Với domain đặc thù (tên tác phẩm ngắn, nhiều Romaji), MAL Genres là nguồn ground truth chính xác nhất — không model NLP nào có thể vượt qua metadata có cấu trúc tốt.

**Tại sao Manga flag rate cao hơn Anime (17.9% vs 9.4%)?**

Manga có nhiều thể loại độc lập hơn (doujinshi, adult manga) và ít bị kiểm duyệt phân phối hơn Anime (vốn cần đài truyền hình phát sóng).
