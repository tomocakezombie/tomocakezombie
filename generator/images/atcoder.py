"""AtCoder：公開データからレートの推移を取得し、薄い灰色のカードに数値と折れ線を描く。

出力のファイル名は README から参照している live-*.svg。README ではカード全体をプロフィールへのリンクにする。
レートの色はカードの面には使わず、折れ線・点・小さな丸・帯だけに使う。
取得に失敗したときは仮のデータで描き、その旨を画像と alt に出す。
"""
from __future__ import annotations

import datetime as dt
import json
import math
import sys
import urllib.request

from common.svg import Svg, fmt, run_alone
from common.theme import LABEL_FONT, LABEL_SPREAD, MARK_FONT, SIZE_KICKER, THEMES, W

ATCODER_USER = "kankankanda"
# 取得に失敗したときの仮のデータ
FALLBACK = [("2026-09-06", 50), ("2026-10-04", 120), ("2026-11-01", 200), ("2026-11-29", 260), ("2026-12-20", 320)]
_ATCODER_CACHE: dict = {}
KICKER = "ATCODER"
MARK = ("AtCoder", 112)  # 背景の語と大きさ px。大きさは上限で、下の行の空きに収まるまで小さくする
MARK_GAP = 16            # 背景の語と、右の矢印の丸・上の日付の間 px
PAD_X = 40               # 左右の余白
SIZE_RATING = 80         # 現在のレートの数字
SIZE_INFO = 20           # 色の名前・最高と参加回数
COLORS_EN = ["Gray", "Brown", "Green", "Cyan", "Blue", "Yellow", "Orange", "Red"]  # 英語版の色の名前


def fetch_atcoder(offline: bool) -> tuple[list[tuple[str, int]], bool]:
    """レートの推移を、日付とレートの列で返す。2 つ目の値は実データなら True。"""
    if offline:
        return FALLBACK, False
    if "data" in _ATCODER_CACHE:
        return _ATCODER_CACHE["data"]
    url = f"https://atcoder.jp/users/{ATCODER_USER}/history/json"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "profile-svg-builder"})
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.load(r)
        pts = [(h["EndTime"][:10], int(h["NewRating"])) for h in data if h.get("IsRated")]
        if not pts:
            raise ValueError("rated な参加がありません")
        result = (pts, True)
    except Exception as e:  # 通信の失敗も、データの形の変化も、仮のデータで描く
        print(f"  AtCoder の取得に失敗（{e}）→ 仮データで描きます", file=sys.stderr)
        result = (FALLBACK, False)
    _ATCODER_CACHE["data"] = result
    return result


def rating_index(r: int) -> int:
    """レートから色の区分の番号を返す。0 が灰、7 が赤。"""
    bounds = [lo for lo, _, _ in THEMES["light"]["atcoder"]]
    return max(i for i, lo in enumerate(bounds) if r >= lo)


def build(offline: bool = False, lang: str = "ja") -> Svg:
    """カードを作る。offline が真なら取得せず仮のデータで描く。"""
    pts, live = fetch_atcoder(offline)
    cur = pts[-1][1]
    best = max(r for _, r in pts)
    ci = rating_index(cur)
    lo, cname, _ = THEMES["light"]["atcoder"][ci]
    hi = THEMES["light"]["atcoder"][ci + 1][0] - 1 if ci + 1 < 8 else None
    today = dt.date.today().isoformat()
    if lang == "ja":
        rank = f"{cname}（{lo}〜{hi}）" if hi else f"{cname}（{lo}〜）"
        rating_line = f"現在のレート・{rank}"
        best_line = f"最高 {best}  ・  参加 {len(pts)} 回"
    else:
        rank = f"{COLORS_EN[ci]} ({lo}–{hi})" if hi else f"{COLORS_EN[ci]} ({lo}+)"
        rating_line = f"Rating · {rank}"
        best_line = f"Highest {best}  ·  {len(pts)} contest{'s' if len(pts) != 1 else ''}"
    if lang == "ja":
        note = (f"データ：atcoder.jp（{today} 取得）" if live
                else "取得に失敗したため、仮のデータを表示しています")
        aria = (f"AtCoder（{ATCODER_USER}）。現在のレート {cur}、色は{rank}。最高 {best}、参加 {len(pts)} 回。"
                f"{pts[0][0]} から {pts[-1][0]} までのレート推移の折れ線グラフ。{note}。")
    else:
        note = f"Data: atcoder.jp ({today})" if live else "Failed to fetch; showing sample data"
        aria = (f"AtCoder ({ATCODER_USER}). Current rating {cur}, {rank}. {best_line.replace('  ·  ', ', ')}. "
                f"Line chart of the rating from {pts[0][0]} to {pts[-1][0]}. {note}.")
    svg = Svg("live", aria)
    svg.palette = "atcoder"
    svg.rating_css = True

    # 左：ラベル・ユーザー名・数値。数字は題の色にし、レートの色は横の小さな丸だけに使う
    fam, wght = LABEL_FONT
    svg.text(KICKER, PAD_X, 46, SIZE_KICKER, wght, "aci", tracking=3 * LABEL_SPREAD, center_y=True, family=fam)
    svg.text(ATCODER_USER, PAD_X, 96, 22, 400, "t2", center_y=True)
    nfam, nwght = MARK_FONT
    svg.text(str(cur), PAD_X - 3, 186, SIZE_RATING, nwght, "t1", family=nfam)
    svg.add(f'<circle class="rt{ci}" cx="{PAD_X + 6}" cy="216" r="6"/>')
    svg.text(rating_line, PAD_X + 20, 216, SIZE_INFO, 400, "t3", center_y=True)
    svg.text(best_line, PAD_X, 248, SIZE_INFO, 400, "t3", center_y=True)

    # 右：折れ線。背景に色の区分の帯を敷く。x は日付、y は 0 から切りのよい上限までのレート
    gx = 372
    gw = W - PAD_X - 48 - gx  # 右に目盛りの数字の幅を残す
    gy, gh = 100, 148
    ymax = max(800, math.ceil(best * 1.15 / 400) * 400)  # 次の色の帯が少し見える高さにする
    d0 = dt.date.fromisoformat(pts[0][0])
    span = max((dt.date.fromisoformat(pts[-1][0]) - d0).days, 1)
    X = lambda d: gx + (dt.date.fromisoformat(d) - d0).days / span * gw
    Y = lambda r: gy + gh - min(r, ymax) / ymax * gh
    bounds = [b for b, _, _ in THEMES["light"]["atcoder"]] + [10 ** 9]
    for i in range(8):
        a, b = bounds[i], min(bounds[i + 1], ymax)
        if a >= ymax:
            break
        svg.add(f'<rect class="rb{i}" x="{gx}" y="{fmt(Y(b))}" width="{gw}" height="{fmt(Y(a) - Y(b))}"/>')
    for v in range(0, ymax + 1, 400):
        svg.add(f'<line class="grid" x1="{gx}" y1="{fmt(Y(v))}" x2="{gx + gw}" y2="{fmt(Y(v))}"/>')
        svg.text(str(v), gx + gw + 12, Y(v), 18, 400, "t3", center_y=True)
    xy = [(X(d), Y(r)) for d, r in pts]
    line = "M" + "L".join(f"{fmt(a)} {fmt(b)}" for a, b in xy)
    svg.add(f'<path class="rl{ci}" d="{line}"/>')
    for i, (a, b) in enumerate(xy):
        last = i == len(xy) - 1
        ri = rating_index(pts[i][1])  # 点はその回のレートの色
        svg.add(f'<circle class="{f"rf{ri}" if last else f"rd{ri}"}" cx="{fmt(a)}" cy="{fmt(b)}" r="{5 if last else 4}"/>')
    svg.text(pts[0][0][:7].replace("-", "/"), gx, gy + gh + 24, 18, 400, "t3", center_y=True)
    svg.text(pts[-1][0][:7].replace("-", "/"), gx + gw, gy + gh + 24, 18, 400, "t3", anchor="end", center_y=True)

    # 下：左にデータの出どころ、右に矢印の丸
    fy = gy + gh + 84  # 日付と下の行の間を、背景の語が入る高さだけ空ける
    if not live:
        svg.add(f'<rect class="ac" x="{PAD_X}" y="{fmt(fy - 3)}" width="6" height="6"/>')
    nx = PAD_X + (16 if not live else 0)
    note_end = nx + svg.text(note, nx, fy, 18, 400, "t3", center_y=True)
    bx, br = W - 48, 20
    svg.add(f'<circle class="btn" cx="{fmt(bx)}" cy="{fmt(fy)}" r="{br}"/>'
            f'<path class="btna" d="M{fmt(bx - br * .4)} {fmt(fy)}H{fmt(bx + br * .4)}M{fmt(bx + br * .05)} {fmt(fy - br * .35)}'
            f'L{fmt(bx + br * .4)} {fmt(fy)}L{fmt(bx + br * .05)} {fmt(fy + br * .35)}"/>')
    h = round(fy + 40)

    # カードの面と背景の語を、中身の前に入れる
    body, svg.body = svg.body, []
    svg.defs.append(f'<clipPath id="clive"><rect x="0" y="0" width="{W}" height="{h}" rx="8"/></clipPath>')
    svg.add(f'<rect class="tile" x="0" y="0" width="{W}" height="{h}" rx="8"/>')
    svg.add('<g clip-path="url(#clive)">')
    # 背景の語は、下の行で矢印の丸のすぐ左に、丸の下の端とそろえて置く。
    # 上は日付の下、左はデータの出どころの右までに収める
    word, size = MARK
    mfam, mwght = MARK_FONT
    top = gy + gh + 24 + 9 + MARK_GAP
    right = bx - br - MARK_GAP
    svg.mark(word, right, fy + br, size, mwght, mfam, max_w=right - note_end - MARK_GAP * 2, max_h=fy + br - top)
    svg.add("</g>")
    svg.body += body
    svg.height = h
    return svg


def build_all(offline: bool = False, lang: str = "ja") -> list[Svg]:
    """このファイルが作る画像をすべて返す。"""
    return [build(offline, lang)]


if __name__ == "__main__":
    run_alone(build_all)
