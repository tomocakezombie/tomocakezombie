"""リンクのタイル：淡い面に、ラベル・題・説明と矢印の丸を置き、背景に大きな語を薄く敷く。

README では 1 枚ずつ <a href> で包む。画像の中のリンクは押せないので、画像全体を 1 つのリンクにする。
学内掲示板は全幅、ゲーム版とシンプル版のポートフォリオは半幅で横に 2 枚並べる。
題の無いタイルは、ラベルを大きくして見出しにする。
"""
from __future__ import annotations

from common.pixelart import pixel_art
from common.svg import Svg, fmt, run_alone
from common.text import measure
from common.theme import LABEL_FONT, LABEL_SPREAD, MARK_FONT, SIZE_KICKER, W

TILE_GAP = 3  # 半幅タイルの外側の透明な余白。2 枚並べたときの隙間の半分で、README の段の間と同じ 6px にする

# 背景の語の種類
#   text   英字の書体で描く。size は px
#   pixel  ドット文字 PIXEL_FONT で描く。body は行のリストで、size は 1 マスの px
#   mono   等幅の書体で描く。size は px
# どの種類も size は上限で、置き場所に収まるまで小さくする
TILES = [
    dict(name="board", w=840, h=244, palette=None, side="", kicker="BLOG · SECURITY", title="学内掲示板",
         desc="公開後に受けた攻撃と、それに合わせて重ねた防御機構の記事",
         foot="Python / PHP / JavaScript", button="記事を読む",
         mark=dict(kind="text", body="DEFENSE", size=132),
         alt="BLOG · SECURITY。学内掲示板。公開後に受けた攻撃と、それに合わせて重ねた防御機構の記事。Python / PHP / JavaScript。"),
    dict(name="game", w=420, h=224, palette="game", side="left", kicker="PORTFOLIO · GAME", title="",
         desc="", foot="tomocakezombie.github.io", button="",
         mark=dict(kind="pixel", body=["PRESS", "START"], size=7),
         alt="PORTFOLIO · GAME。ゲーム版のポートフォリオ（作品・実績・ブログを RPG 風に見られるサイト）。"
             "tomocakezombie.github.io。"),
    dict(name="simple", w=420, h=224, palette="simple", side="right", kicker="PORTFOLIO · SIMPLE", title="",
         desc="", foot="portfolio.tomocakezombie.workers.dev", button="",
         mark=dict(kind="mono", body="$ whoami", size=70),
         alt="PORTFOLIO · SIMPLE。シンプル版のポートフォリオ（同じ内容を一覧で読めるサイト）。"
             "portfolio.tomocakezombie.workers.dev。"),
]
# 英語版で差し替える項目。リンク先は日本語なので、そのことも書く
TILES_EN = {
    "board": dict(title="Campus Bulletin Board",
                  desc="The attacks it faced after launch, and the defenses I layered on",
                  button="Read article (Japanese)",
                  alt="BLOG · SECURITY. Campus Bulletin Board: an article (in Japanese) on the attacks it faced after "
                      "launch, and the defenses I layered on. Python / PHP / JavaScript."),
    "game": dict(alt="PORTFOLIO · GAME. Portfolio as an RPG-style site with my projects, achievements and blog "
                     "(in Japanese). tomocakezombie.github.io."),
    "simple": dict(alt="PORTFOLIO · SIMPLE. The same portfolio as a simple list (in Japanese). "
                       "portfolio.tomocakezombie.workers.dev."),
}
MONO_FONT = ("mono", 800)  # 等幅の背景の語の書体と太さ
HEADING = 32         # 半幅タイルの見出しの大きさ px
HEADING_CY = 62      # 半幅タイルの見出しの行の中心 y
MARK_ABOVE_BTN = 12  # 背景の語の下の端と、矢印の丸の上の端の間 px
MARK_TOP_FULL = 76   # 全幅タイルで、背景の語の上の端が来てよい一番上の y
MARK_TOP_HALF = 84   # 半幅タイルで、背景の語の上の端が来てよい一番上の y

# ドット文字。1 文字は 5×7 マスで、上から 7 行を "/" でつなぐ。"#" が塗るマス、"." が空き。
# 0 は O と見分けるため斜線を入れ、空白は 3 マス幅にする
PIXEL_FONT = {
    "A": ".###./#...#/#...#/#####/#...#/#...#/#...#",
    "E": "#####/#..../#..../####./#..../#..../#####",
    "P": "####./#...#/#...#/####./#..../#..../#....",
    "R": "####./#...#/#...#/####./#.#../#..#./#...#",
    "S": ".####/#..../#..../.###./....#/....#/####.",
    "T": "#####/..#../..#../..#../..#../..#../..#..",
    " ": ".../.../.../.../.../.../...",
}


def pixel_text(lines: list[str], glyphs: dict[str, str], gap: int = 1, leading: int = 2) -> list[str]:
    """文字列の行のリストを、ドット文字 glyphs でドット絵の行のリストにする。

    字の間は gap マス、行の間は leading マス空ける。
    """
    rows: list[str] = []
    for i, line in enumerate(lines):
        if i:
            rows += [""] * leading
        cells = [glyphs[ch].split("/") for ch in line]
        height = max(len(c) for c in cells)
        for r in range(height):
            rows.append(("." * gap).join(c[r] if r < len(c) else "." * len(c[0]) for c in cells))
    return rows


def mark_box(spec: dict, half: bool, x1: float, btn: tuple[float, float, float]) -> tuple[float, float, float, float]:
    """背景の語を置く範囲を、右・下・最大の幅・最大の高さで返す。

    右下の矢印の丸の上に右寄せで置く。上は見出しの行にかからない高さまでにする。
    """
    bx, by, br = btn
    right, bottom = bx + br, by - br - MARK_ABOVE_BTN
    top = MARK_TOP_HALF if half else MARK_TOP_FULL
    left = x1 - spec["w"] + (TILE_GAP if spec["side"] == "right" else 0) + (30 if half else 40)
    return right, bottom, right - left, bottom - top


def draw_mark(svg: Svg, mark: dict, box: tuple[float, float, float, float]):
    """背景の語を、字面の右下が box の右下に来るように描く。"""
    kind, body, size = mark["kind"], mark["body"], mark["size"]
    right, bottom, max_w, max_h = box
    if kind == "text":
        fam, wght = MARK_FONT
        svg.mark(body, right, bottom, size, wght, fam, max_w=max_w, max_h=max_h)
    elif kind == "pixel":  # 塗るマスがある範囲を字面とみなして合わせる
        rows = pixel_text(body, PIXEL_FONT)
        cols = [c for row in rows for c, ch in enumerate(row) if ch == "#"]
        used = [r for r, row in enumerate(rows) if "#" in row]
        nw, nh = max(cols) + 1, max(used) + 1
        cell = min(size, max_w / nw, max_h / nh)
        svg.add(pixel_art(rows, {"#": ""}, right - nw * cell, bottom - nh * cell, cell, cls="tmark"))
    elif kind == "mono":
        fam, wght = MONO_FONT
        svg.mark(body, right, bottom, size, wght, fam, max_w=max_w, max_h=max_h)


def build(spec: dict) -> Svg:
    """タイルを 1 枚作る。"""
    w, h = spec["w"], spec["h"]
    half = w < W
    svg = Svg(f"tile-{spec['name']}", spec["alt"], width=w)
    svg.palette = spec["palette"]
    # 半幅タイルは外側に透明な余白を取り、2 枚並べたときの隙間にする
    x0 = TILE_GAP if spec["side"] == "right" else 0
    x1 = w - (TILE_GAP if spec["side"] == "left" else 0)
    tw = x1 - x0
    cid = f"c{spec['name']}"
    svg.defs.append(f'<clipPath id="{cid}"><rect x="{x0}" y="0" width="{tw}" height="{h}" rx="8"/></clipPath>')
    svg.add(f'<rect class="tile" x="{x0}" y="0" width="{tw}" height="{h}" rx="8"/>')

    # 背景の語は矢印の丸の上に置くので、丸の位置を先に決める
    fy = h - (40 if not half else 36)
    bx, by, br = x1 - (48 if not half else 40), fy, 20 if not half else 17

    svg.add(f'<g clip-path="url(#{cid})">')
    draw_mark(svg, spec["mark"], mark_box(spec, half, x1, (bx, by, br)))
    svg.add("</g>")

    lx = x0 + (40 if not half else 30)
    max_w = tw - (lx - x0) * 2
    fam, wght = LABEL_FONT
    if spec["title"]:
        y = 46 if not half else 42
        svg.text(spec["kicker"], lx, y, SIZE_KICKER if not half else 16, wght, "aci", tracking=3 * LABEL_SPREAD,
                 center_y=True, family=fam)
        y += 52 if not half else 46
        svg.text(spec["title"], lx, y, 40 if not half else 32, 700, "t1", tracking=2, center_y=True, max_w=max_w)
        y += 50 if not half else 44
        svg.text(spec["desc"], lx, y, 24 if not half else 22, 400, "t2", center_y=True, max_w=max_w)
    else:
        # ラベルを見出しにする。「PORTFOLIO ·」はラベルの色、残りは題の色で描く
        head, _, rest = spec["kicker"].rpartition(" · ")
        head = f"{head} · " if head else ""
        hw = measure(head, HEADING, wght, tracking=LABEL_SPREAD, family=fam) + (LABEL_SPREAD if head else 0)
        svg.text(head.rstrip(), lx, HEADING_CY, HEADING, wght, "aci", tracking=LABEL_SPREAD, center_y=True,
                 family=fam)
        svg.text(rest, lx + hw, HEADING_CY, HEADING, wght, "t1", tracking=LABEL_SPREAD, center_y=True, family=fam,
                 max_w=max_w - hw)
    # 右下の矢印の丸は押せることの目印。全幅タイルは文字も添える
    svg.add(f'<circle class="btn" cx="{fmt(bx)}" cy="{fmt(by)}" r="{br}"/>'
            f'<path class="btna" d="M{fmt(bx - br * .4)} {fmt(by)}H{fmt(bx + br * .4)}M{fmt(bx + br * .05)} {fmt(by - br * .35)}'
            f'L{fmt(bx + br * .4)} {fmt(by)}L{fmt(bx + br * .05)} {fmt(by + br * .35)}"/>')
    left_of_btn = bx - br
    if spec["button"]:
        left_of_btn -= 14 + svg.text(spec["button"], bx - br - 14, by, 20, 700, "aci", anchor="end", tracking=1,
                                     center_y=True)
    svg.text(spec["foot"], lx, fy, 20 if not half else 17, 400, "t3", center_y=True, max_w=left_of_btn - 12 - lx)
    svg.height = h
    return svg


def build_all(offline: bool = False, lang: str = "ja") -> list[Svg]:
    """このファイルが作る画像をすべて返す。"""
    return [build(s if lang == "ja" else {**s, **TILES_EN[s["name"]]}) for s in TILES]


if __name__ == "__main__":
    run_alone(build_all)
