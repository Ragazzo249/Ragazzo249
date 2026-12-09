"""プロフィール README の画像(assets/*.svg)を作る。

ポートフォリオサイト(ragazzo249.github.io)の見た目を SVG で描き直す。
README では CSS もフォントの読み込みも使えないため、
使う文字だけを Google Fonts から取り出して SVG に埋め込む。

使い方: python tools/build.py   (リポジトリの直下で実行)
"""

from __future__ import annotations

import base64
import re
import urllib.parse
import urllib.request
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

W = 1280
# 縦の補助線と本文の位置。サイトの container(4 列)とレール(56px)に合わせる
X0, X1 = 64, 1216
TX = X0 + 56
GUIDES = [X0 + (X1 - X0) * i / 4 for i in range(5)]

WHITE, BLACK = "#ffffff", "#0a0a0a"
TONES = {
    "light": {"bg": WHITE, "fg": BLACK, "sub": "#8c8c8c", "rule": "#e4e4e4", "wall": "rgba(0,0,0,0.05)"},
    "dark": {"bg": BLACK, "fg": WHITE, "sub": "#8a8a8a", "rule": "#2a2a2a", "wall": "rgba(255,255,255,0.045)"},
}

# (CSS 上の名前, Google Fonts のファミリー名, 太さ)
FONTS = {
    "it900": ("Inter Tight", 900),
    "it700": ("Inter Tight", 700),
    "it400": ("Inter Tight", 400),
    "zk900": ("Zen Kaku Gothic New", 900),
    "zk700": ("Zen Kaku Gothic New", 700),
    "zk400": ("Zen Kaku Gothic New", 400),
    "zm400": ("Zen Old Mincho", 400),
}
# 役割ごとの書体。英字は Inter Tight、日本語はゴシックか明朝に落ちる
STACK = {
    "display": "it900, zk900",
    "bold": "it700, zk700",
    "body": "it400, zk400",
    "mincho": "zm400",
}
STACK_FONTS = {k: [f.strip() for f in v.split(",")] for k, v in STACK.items()}

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


def fetch_font(key: str, chars: str) -> str:
    """chars だけを含む woff2 を取り出して data URI で返す"""
    family, weight = FONTS[key]
    query = urllib.parse.urlencode({"family": f"{family}:wght@{weight}", "text": chars})
    css_req = urllib.request.Request(f"https://fonts.googleapis.com/css2?{query}", headers={"User-Agent": UA})
    css = urllib.request.urlopen(css_req).read().decode()
    url = re.search(r"url\((https://[^)]+)\)", css).group(1)
    data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA})).read()
    return "data:font/woff2;base64," + base64.b64encode(data).decode()


class Svg:
    def __init__(self, height: int, tone: str):
        self.h = height
        self.t = TONES[tone]
        self.body: list[str] = []
        self.used: dict[str, set[str]] = {}

    def text(self, x, y, s, role, size, fill=None, ls=0.0, anchor="start", upper=False):
        if upper:
            s = s.upper()
        for f in STACK_FONTS[role]:
            self.used.setdefault(f, set()).update(s)
        self.body.append(
            # preserve: タグの区切りの空白を 1 つにつぶさない
            f'<text xml:space="preserve" x="{x}" y="{y}" font-family="{STACK[role]}" font-size="{size}" '
            f'letter-spacing="{ls * size:.2f}" text-anchor="{anchor}" fill="{fill or self.t["fg"]}">'
            f"{escape(s)}</text>"
        )

    def vlabel(self, y, s):
        """左のレールに置く縦書きの章名(1 文字ずつ下へ積む)"""
        for i, ch in enumerate(s):
            self.text(X0 + 16, y + i * 19, ch, "mincho", 14, fill=self.t["sub"], anchor="middle")

    def line(self, x1, y1, x2, y2, color):
        self.body.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="1"/>')

    def render(self) -> str:
        faces = []
        for key, chars in sorted(self.used.items()):
            chars = "".join(sorted(chars - {" "}))
            if chars:
                faces.append(f"@font-face{{font-family:{key};src:url({fetch_font(key, chars)}) format('woff2');}}")
        guides = "".join(
            f'<line x1="{x + 0.5}" y1="0" x2="{x + 0.5}" y2="{self.h}" stroke="rgba(128,128,128,0.16)"/>' for x in GUIDES
        )
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{self.h}" viewBox="0 0 {W} {self.h}">'
            f"<style>{''.join(faces)}text{{font-kerning:normal;}}</style>"
            f'<rect width="{W}" height="{self.h}" fill="{self.t["bg"]}"/>'
            f"{''.join(self.body)}{guides}</svg>\n"
        )


# ---- 中身。サイトの src/content と src/lib/site.ts から写している ----

LEAD = "Minecraft のサーバーやツール、ちょっとした実験など、作ったものを並べています。"

WORKS = [
    {
        "id": "yomogi-raiders",
        "title": "YOMOGi-raiders",
        "stamp": "2026.10",
        "status": "運用中",
        "statement": "Gather. Build. Raid. Wipe.",
        "tags": ["Java", "Paper", "Maven", "Minecraft", "データパック", "Python", "Bash", "systemd"],
    },
    {
        "id": "artemisia",
        "title": "Artemisia",
        "stamp": "2026.10",
        "status": "公開中",
        "statement": "One window for plugin dev.",
        "tags": ["デスクトップアプリ", "Windows", "macOS", "PowerNukkitX"],
    },
    {
        "id": "mc-account-switcher",
        "title": "mc-account-switcher",
        "stamp": "2026.08",
        "status": "公開中",
        "statement": "Switch accounts. Skip the sign-in.",
        "tags": ["PowerShell", "Windows", "Inno Setup", "Minecraft 統合版"],
    },
]


def hero() -> Svg:
    s = Svg(440, "light")
    s.text(X0, 60, "Ragazzo249", "display", 24, ls=-0.03)
    s.text(X1, 58, "GitHub Profile", "bold", 13, ls=0.12, anchor="end", upper=True)
    s.vlabel(164, "はじめに")
    # 「Ragazzo249」の幅は文字サイズの約 5.55 倍。本文の幅(1096px)に収まる大きさにする
    s.text(TX - 6, 300, "Ragazzo249", "display", 188, ls=-0.055)
    s.text(TX, 376, LEAD, "body", 22, fill=s.t["sub"])
    return s


def works_head() -> Svg:
    s = Svg(220, "light")
    words = list(dict.fromkeys(w for work in WORKS for w in [work["title"], *work["tags"]]))
    wall = " ".join(words * 3)
    # 行ごとに始まりをずらして敷き詰める(はみ出した分は画像の外で切れる)
    for i in range(3):
        s.text(-20, 96 + i * 104, wall[i * 23 :], "display", 112, fill=s.t["wall"], ls=-0.05, upper=True)
    s.vlabel(96, "作品")
    s.text(TX - 4, 176, "Works", "display", 112, ls=-0.055)
    s.text(X1, 176, f"{len(WORKS):02d} items", "bold", 13, fill=s.t["sub"], ls=0.12, anchor="end", upper=True)
    return s


def work_row(work: dict, last: bool) -> Svg:
    """作品 1 つを 1 行で。左に名前、右端に一言を置く"""
    h = 150
    s = Svg(h, "light")
    s.line(TX, 0.5, X1, 0.5, s.t["rule"])
    if last:
        s.line(TX, h - 0.5, X1, h - 0.5, s.t["rule"])
    s.text(TX, 48, f"WORK_{work['stamp']}", "bold", 13, fill=s.t["sub"], ls=0.12)
    s.text(TX + 150, 48, work["status"], "bold", 13, fill=s.t["sub"], ls=0.12)
    s.text(X1, 56, "→", "display", 32, anchor="end")
    s.text(TX - 3, 116, work["title"], "display", 64, ls=-0.055)
    s.text(X1, 114, work["statement"], "bold", 20, fill=s.t["sub"], ls=-0.03, anchor="end")
    return s


def footer() -> Svg:
    s = Svg(170, "dark")
    s.vlabel(48, "ほかに")
    s.text(TX, 62, "All works, details", "bold", 13, fill=s.t["sub"], ls=0.12, upper=True)
    s.text(TX - 3, 126, "ragazzo249.github.io ↗", "display", 60, ls=-0.055)
    return s


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    for old in ASSETS.glob("*.svg"):
        old.unlink()
    pages = {"hero": hero(), "works": works_head(), "footer": footer()}
    for i, work in enumerate(WORKS):
        pages[f"work-{work['id']}"] = work_row(work, i == len(WORKS) - 1)
    for name, svg in pages.items():
        out = ASSETS / f"{name}.svg"
        out.write_text(svg.render(), encoding="utf-8", newline="\n")
        print(f"{out.relative_to(ROOT)}  {out.stat().st_size // 1024} KiB")


if __name__ == "__main__":
    main()
