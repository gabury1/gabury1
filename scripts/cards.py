"""프로필 README 의 도구 카드(SVG)를 그린다. 깃허브 액션(.github/workflows/cards.yml)이 매일 돌려 output 브랜치에 올린다."""
import json
import os
import sys
import urllib.request
from xml.sax.saxutils import escape

CARDS = [
    {"slug": "newbie-job-hunt", "repo": "gabury1/newbie-job-hunt"},
    {"slug": "fleetmux", "repo": "gabury1/fleetmux"},
    {"slug": "tm-mode", "repo": "T-Gates/tm-mode"},
    {"slug": "yuumiwiki", "title": "yuumi.wiki", "desc": "개발 기술사전 웹사이트", "language": "TypeScript"},
]

LANG_COLORS = {"Python": "#3572A5", "Shell": "#89e051", "TypeScript": "#3178c6", "Java": "#b07219"}
BG, TITLE, TEXT, MUTED = "#1a1b27", "#70a5fd", "#38bdae", "#a9b1d6"
WIDTH, HEIGHT = 400, 120
FONT = "'Segoe UI', Ubuntu, 'Apple SD Gothic Neo', 'Noto Sans KR', sans-serif"


def fetch_repo(full_name):
    req = urllib.request.Request(f"https://api.github.com/repos/{full_name}")
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=20) as res:
        return json.load(res)


def text_width(text, size):
    return sum(size if ord(ch) > 0x2E80 else size * 0.5 for ch in text)


def wrap(text, size, limit, max_lines=2):
    lines, current = [], ""
    for word in text.split(" "):
        candidate = f"{current} {word}".strip()
        if text_width(candidate, size) <= limit:
            current = candidate
            continue
        if current:
            lines.append(current)
        current = word
    if current:
        lines.append(current)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1].rstrip(" .,—-") + "…"
    return lines


def render(title, desc, language, stars):
    desc_lines = wrap(desc, 13, WIDTH - 50)
    desc_svg = "".join(
        f'<text x="25" y="{62 + i * 19}" fill="{TEXT}" font-size="13">{escape(line)}</text>'
        for i, line in enumerate(desc_lines)
    )
    footer = ""
    x = 25
    if language:
        color = LANG_COLORS.get(language, MUTED)
        footer += f'<circle cx="{x + 6}" cy="101" r="6" fill="{color}"/>'
        footer += f'<text x="{x + 18}" y="105.5" fill="{MUTED}" font-size="12">{escape(language)}</text>'
        x += 18 + text_width(language, 12) + 22
    if stars is not None:
        footer += f'<text x="{x}" y="105.5" fill="{MUTED}" font-size="12">★ {stars}</text>'
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" '
        f'font-family="{FONT}">'
        f'<rect width="{WIDTH}" height="{HEIGHT}" rx="6" fill="{BG}"/>'
        f'<text x="25" y="35" fill="{TITLE}" font-size="18" font-weight="600">{escape(title)}</text>'
        f"{desc_svg}{footer}</svg>\n"
    )


def main(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    for card in CARDS:
        if "repo" in card:
            info = fetch_repo(card["repo"])
            title = info["name"]
            desc = card.get("desc") or info.get("description") or ""
            language = info.get("language")
            stars = info.get("stargazers_count")
        else:
            title, desc, language, stars = card["title"], card["desc"], card.get("language"), None
        path = os.path.join(out_dir, f"{card['slug']}.svg")
        with open(path, "w", encoding="utf-8") as f:
            f.write(render(title, desc, language, stars))
        print(path)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "dist/cards")
