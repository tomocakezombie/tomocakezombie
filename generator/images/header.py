"""ヘッダー：淡い面のカードに名前を大きく置き、背景に活動を表す語を薄く敷く。"""
from __future__ import annotations

from common.svg import Svg, fmt, run_alone
from common.theme import LABEL_FONT, LABEL_SPREAD, MARK_FONT, NAME_FONT, SIZE_KICKER, W

HEADER_KICKER = "PROFILE"
HEADER_NAME = "tomocakezombie"
HEADER_ALT = {"ja": f"{HEADER_NAME} のプロフィール。", "en": f"{HEADER_NAME}'s profile."}
HEADER_H = 230   # カードの高さ
HEADER_PAD = 40  # 名前が左右この余白より外に出ると警告する

# 背景に敷く語：語、大きさ px、寄せる角。語が 2 つあるので、ほかのカードと違ってカードの端で切る
HEADER_MARKS = [("Security", 150, "左下"), ("KKI", 170, "右上")]


def build(lang: str = "ja") -> Svg:
    """ヘッダーを作る。"""
    svg = Svg("header", HEADER_ALT[lang])
    svg.palette = "header"
    cx = W / 2
    svg.defs.append(f'<clipPath id="chead"><rect x="0" y="0" width="{W}" height="{HEADER_H}" rx="8"/></clipPath>')
    svg.add(f'<rect class="tile" x="0" y="0" width="{W}" height="{HEADER_H}" rx="8"/>')

    # 背景の語は角に寄せ、カードの端から少しはみ出させて切る。
    # 上の角は字の上端が、下の角は y や g の下が少し切れる高さにする
    svg.add('<g clip-path="url(#chead)">')
    fam, wght = MARK_FONT
    for word, size, corner in HEADER_MARKS:
        left = corner[0] == "左"
        x = -size * .06 if left else W + size * .06
        y = size * .62 if corner[1] == "上" else HEADER_H + size * .1
        svg.text(word, x, y, size, wght, "tmark", anchor="start" if left else "end", clip_ok=True, family=fam)
    svg.add("</g>")

    y = 50
    fam, wght = LABEL_FONT
    svg.text(HEADER_KICKER, cx, y, SIZE_KICKER, wght, "aci", anchor="middle", tracking=8 * LABEL_SPREAD,
             center_y=True, family=fam)
    y += 78
    fam, wght, size, tracking = NAME_FONT
    svg.text(HEADER_NAME, cx, y, size, wght, "t1", anchor="middle", tracking=tracking,
             center_y=True, max_w=W - HEADER_PAD * 2, family=fam)
    y += size * .6
    svg.add(f'<rect class="ac" x="{fmt(cx - 36)}" y="{fmt(y)}" width="72" height="6"/>')
    svg.height = HEADER_H
    return svg


def build_all(offline: bool = False, lang: str = "ja") -> list[Svg]:
    """このファイルが作る画像をすべて返す。"""
    return [build(lang)]


if __name__ == "__main__":
    run_alone(build_all)
