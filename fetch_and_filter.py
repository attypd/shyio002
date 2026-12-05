import urllib.request

SOURCE_URL = "https://gc.gt.tc/o/i/hsj.txt?i=1"
OUTPUT_FILE = "filtered_live.txt"

# 只要分组名或频道名包含这些词，就整组或整条去掉
DROP_WORDS = ("央视", "cctv", "卫视")


def is_dropped(text: str) -> bool:
    low = text.lower()
    return any(w in low for w in DROP_WORDS)


def fetch_source(url: str) -> str:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"
            )
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = resp.read()
    return raw.decode("utf-8", errors="ignore")


def main():
    text = fetch_source(SOURCE_URL)
    lines = [line.rstrip("\r\n") for line in text.splitlines()]

    skip_current_group = False
    output_lines = []

    for raw_line in lines:
        line = raw_line.strip()
        if not line:
            continue

        if "#genre#" in line:
            group_name = line.split(",")[0].strip()
            skip_current_group = is_dropped(group_name)
            if not skip_current_group:
                output_lines.append(f"{group_name},#genre#")
            continue

        if skip_current_group:
            continue

        if "," in line:
            ch_name = line.split(",", 1)[0].strip()
            if is_dropped(ch_name):
                continue

        output_lines.append(line)

    with open(OUTPUT_FILE, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(output_lines) + ("\n" if output_lines else ""))

    print(f"完成！原行数: {len(lines)} -> 输出行数: {len(output_lines)}")


if __name__ == "__main__":
    main()
