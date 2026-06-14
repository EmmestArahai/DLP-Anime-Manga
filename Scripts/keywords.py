"""
Layer A: Sensitive Keyword List + Whitelist
Layer B: Sensitive Genres List
Dùng bởi step3_dlp_pipeline.py
"""

SENSITIVE_KEYWORDS = [
    "hentai", "ecchi", "etchi",
    "r18", "r-18", "18+", "nsfw", "uncensored",
    "futanari", "bondage", "bdsm",
    "guro", "gore", "snuff", "torture",
    "necrophilia", "cannibal",
    "loli", "shota", "lolicon", "shotacon",
    "vore", "scat", "incest",
]

# Whitelist: tránh false positive với từ Nhật chứa "futa" substring
KEYWORD_WHITELIST = [
    "futari",       # 二人 = hai người (rất phổ biến trong tên manga)
    "futatsu",      # 二つ = hai cái
    "futagoza",     # song tử cung
    "futago",       # 双子 = sinh đôi
    "futaba",       # 双葉 = tên riêng/chồi non
    "futagashira",  # 二頭 = hai đầu
]

# Layer B: Sensitive Genres từ MyAnimeList
SENSITIVE_GENRES = [
    "hentai", "ecchi", "erotica",
    "boys love", "girls love",
    "gore", "guro",
    "explicit sex", "nudity", "sexual violence",
]


def check_keyword(title: str):
    """
    Layer A: Keyword detection với whitelist filter.
    Return: (is_flagged: bool, reason: str | None)
    """
    t = str(title).lower()

    # Kiểm tra whitelist TRƯỚC
    for wl in KEYWORD_WHITELIST:
        if wl in t:
            return False, None

    # Kiểm tra sensitive keywords
    for kw in SENSITIVE_KEYWORDS:
        if kw in t:
            return True, f"Keyword: {kw}"

    return False, None


def check_genres(genres_str: str):
    """
    Layer B: Genres detection từ MAL metadata.
    Return: (is_flagged: bool, reason: str | None)
    """
    if not genres_str or str(genres_str).strip() == "" or genres_str != genres_str:
        return False, None

    g = str(genres_str).lower()
    for sg in SENSITIVE_GENRES:
        if sg in g:
            return True, f"Genre: {sg.title()}"

    return False, None
