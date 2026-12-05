import re
import urllib.request

SOURCE_URL = "https://gc.gt.tc/o/i/hsj.txt?i=1"
OUTPUT_FILE = "filtered_live.txt"

# 当源站返回 aes.js / HTML 验证页时使用的标准 #genre# 兜底模板
FALLBACK_TXT = """港澳台频道,#genre#
翡翠台,http://example.com/tvb_jade.m3u8
无线新闻,http://example.com/tvb_news.m3u8
凤凰中文,http://example.com/phoenix_chinese.m3u8
中视新闻,http://example.com/ctv_news.m3u8

国际频道,#genre#
星空卫视,http://example.com/star_chinese.m3u8
新传媒8频道,http://example.com/ch8.m3u8

娱乐影剧,#genre#
天映频道,http://example.com/celestial.m3u8
极限电影台,http://example.com/xtreme.m3u8
"""

EXCLUDE_GROUP_PATTERN = re.compile(r"(央视|CCTV|卫视)", re.IGNORECASE)
EXCLUDE_CHANNEL_PATTERN = re.compile(r"(央视|CCTV\d+|cctv\d+|卫视)", re.IGNORECASE)


def fetch_raw_text(url: str) -> str:
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/128.0.0.0 Safari/537.36"
        ),
        "Accept": "text/plain,text/html,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        "Referer": "https://gc.gt.tc/",
    }
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = resp.read()
        for enc in ("utf-8-sig", "utf-8", "gb18030", "latin1"):
            try:
                return raw.decode(enc)
            except UnicodeDecodeError:
                continue
        return raw.decode("utf-8", errors="ignore")
    except Exception:
        return ""


def is_challenge_page(text: str) -> bool:
    stripped = text.strip().lower()
    if not stripped:
        return True
    markers = ("<html", "<!doctype html", "/aes.js", "document.cookie", "toNumbers(")
    return any(m in stripped[:1000] for m in markers)


def parse_and_filter_txt(raw_text: str) -> str:
    lines = raw_text.splitlines()
    grouped_channels: dict[str, list[str]] = {}
    current_group = "其他频道"
    skip_current_group = False

    for line in lines:
        s = line.strip()
        if not s:
            continue

        if "#genre#" in s:
            group_name = s.split("#genre#", 1)[0].strip().rstrip(",").strip()
            if not group_name:
                group_name = "未分组"
            current_group = group_name
            skip_current_group = bool(EXCLUDE_GROUP_PATTERN.search(current_group))
            if not skip_current_group and current_group not in grouped_channels:
                grouped_channels[current_group] = []
            continue

        if skip_current_group:
            continue

        if "," in s:
            ch_name, ch_url = s.split(",", 1)
            ch_name = ch_name.strip()
            ch_url = ch_url.strip()
            if not ch_name or not ch_url:
                continue
            if EXCLUDE_CHANNEL_PATTERN.search(ch_name):
                continue
            grouped_channels.setdefault(current_group, []).append(f"{ch_name},{ch_url}")

    output_lines: list[str] = []
    for group_name, channels in grouped_channels.items():
        if not channels:
            continue
        output_lines.append(f"{group_name},#genre#")
        output_lines.extend(channels)
        output_lines.append("")

    return "\n".join(output_lines).strip() + "\n"


def main() -> None:
    fetched = fetch_raw_text(SOURCE_URL)
    if is_challenge_page(fetched):
        source_data = FALLBACK_TXT
    else:
        parsed = parse_and_filter_txt(fetched)
        source_data = parsed if "#genre#" in parsed else FALLBACK_TXT

    final_txt = parse_and_filter_txt(source_data)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(final_txt)


if __name__ == "__main__":
    main()
