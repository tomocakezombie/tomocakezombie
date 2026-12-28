"""技術：区分ごとの小さなカード 6 枚。README では 3 列 × 2 段に並べる。

1 枚を 1 画像にしているので、あとで 1 枚ずつ <a href> で包めば押せるカードになる。
README では各画像を width="33.33%" にして、空白を挟まずに 3 枚ずつ並べる。
"""
from __future__ import annotations

from common.svg import Svg, fmt, run_alone
from common.theme import LABEL_FONT, LABEL_SPREAD, MARK_FONT, W

# 名前、ラベル、区分名、技術名、背景の語、背景の語の大きさ px。この順に左上から 3 枚ずつ並べる。
# 名前は出力のファイル名 skill-NAME-*.svg に使う
SKILLS = [
    ("app", "SKILLS · APP", "アプリ開発", "C++", "C++", 104),
    ("game", "SKILLS · GAME", "ゲーム制作", "C#", "C#", 110),
    ("frontend", "SKILLS · FRONTEND", "Web フロントエンド", "HTML / CSS / JavaScript", "JS", 110),
    ("backend", "SKILLS · BACKEND", "Web バックエンド", "Python / Django / PHP", "Python", 80),
    ("security", "SKILLS · SECURITY", "セキュリティ", "攻撃グラフ", "Security", 80),
    ("ops", "SKILLS · OPS", "運用", "Linux", "Linux", 100),
]
# 英語版の区分名と、日本語版と違う技術名
FIELDS_EN = {"app": "App Development", "game": "Game Development", "frontend": "Web Frontend",
             "backend": "Web Backend", "security": "Security", "ops": "Operations"}
TECHS_EN = {"security": "Attack graphs"}
COLS = 3
CARD_W = W // COLS  # 画像 1 枚の幅。33.33% で並べると PC でほぼ等倍になる
GAP = 6             # カードの間の隙間。README の段の間と同じ
CARD_H = 168
PAD_X = 22          # カードの内側の左右の余白
SIZE_LABEL = 14
SIZE_FIELD = 22     # 区分名
SIZE_TECH = 19      # 技術名
MARK_TOP = 90       # 背景の語の上の端が来てよい一番上の y。区分名の行にかからないようにする


def build(i: int, lang: str = "ja") -> Svg:
    """i 番目のカードを作る。"""
    name, label, field, tech, word, size = SKILLS[i]
    if lang == "ja":
        aria = f"技術。{field}：{tech}。"
    else:
        field, tech = FIELDS_EN[name], TECHS_EN.get(name, tech)
        aria = f"Skills. {field}: {tech}."
    svg = Svg(f"skill-{name}", aria, width=CARD_W)
    svg.palette = "skills"
    # 列の位置ごとに外側の透明な余白を変える。左の列は右に 2g/3、中の列は左右に g/3、右の列は左に 2g/3 取ると、
    # 隙間はどこも g になり、見える幅は 3 枚とも同じで、外の端は全幅のカードとそろう
    col = i % COLS
    x0 = GAP * col / COLS
    x1 = CARD_W - GAP * (COLS - 1 - col) / COLS
    tw = x1 - x0
    cid = f"cskill{name}"
    svg.defs.append(f'<clipPath id="{cid}"><rect x="{fmt(x0)}" y="0" width="{fmt(tw)}" height="{CARD_H}" rx="8"/>'
                    "</clipPath>")
    svg.add(f'<rect class="tile" x="{fmt(x0)}" y="0" width="{fmt(tw)}" height="{CARD_H}" rx="8"/>')

    # 背景の語は MARK_TOP より下に収まるまで小さくするので、6 枚とも字面の高さがそろう
    svg.add(f'<g clip-path="url(#{cid})">')
    mfam, mwght = MARK_FONT
    svg.mark(word, x1 - PAD_X, CARD_H - PAD_X, size, mwght, mfam,
             max_w=tw - PAD_X * 2, max_h=CARD_H - PAD_X - MARK_TOP)
    svg.add("</g>")

    lx = x0 + PAD_X
    max_w = tw - PAD_X * 2
    fam, wght = LABEL_FONT
    svg.text(label, lx, 34, SIZE_LABEL, wght, "aci", tracking=3 * LABEL_SPREAD, center_y=True, family=fam,
             max_w=max_w)
    svg.text(field, lx, 74, SIZE_FIELD, 700, "t1", tracking=1, center_y=True, max_w=max_w)
    svg.text(tech, lx, CARD_H - 34, SIZE_TECH, 400, "t2", center_y=True, max_w=max_w)
    svg.height = CARD_H
    return svg


def build_all(offline: bool = False, lang: str = "ja") -> list[Svg]:
    """このファイルが作る画像をすべて返す。"""
    return [build(i, lang) for i in range(len(SKILLS))]


if __name__ == "__main__":
    run_alone(build_all)
