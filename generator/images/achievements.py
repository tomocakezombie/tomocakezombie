"""実績：メニュー表のように、区分ごとに項目と結果を点線でつなぐカード。

出力のファイル名は README から参照している list-*.svg。
"""
from __future__ import annotations

from common.svg import Svg, fmt, run_alone
from common.theme import LABEL_FONT, LABEL_SPREAD, MARK_FONT, SIZE_KICKER, W

KICKER = "ACHIEVEMENTS"
MARK = ("RECORD", 128)  # 背景の語と大きさ px
# 区分ごとの、年・項目・結果。年が無いものは ""。資格・研修は新しい順に並べる
ACHIEVEMENTS = {"ja": [
    ("資格・研修", [
        ("2027", "セキュリティ・キャンプ2027コネクト 脅威クラス", "参加予定"),
        ("2026", "セキュリティ・キャンプ全国大会 Cクラス", "修了"),
        ("2025", "情報処理安全確保支援士試験", "合格"),
        ("2024", "応用情報技術者試験", "合格"),
    ]),
    ("競技", [
        ("2025", "山梨県警 学生CTF", "1位"),
        ("2026", "関東管区 学生CTF", "2位 / 59チーム"),
    ]),
], "en": [
    ("Certifications & Training", [
        ("2027", "Security Camp 2027 Connect, Threat Class", "Upcoming"),
        ("2026", "Security Camp (National), Class C", "Completed"),
        ("2025", "Registered Information Security Specialist Exam", "Passed"),
        ("2024", "Applied Information Technology Engineer Exam", "Passed"),
    ]),
    ("Competitions", [
        ("2025", "Yamanashi Prefectural Police Student CTF", "1st place"),
        ("2026", "Kanto Region Police Student CTF", "2nd of 59 teams"),
    ]),
]}

PAD_X = 40        # 左右の余白
SIZE_GROUP = 20   # 区分の名前
SIZE_ITEMS = {"ja": 24, "en": 22}  # 項目と結果
SIZE_YEAR = 18
ROW_H = 50
GROUP_GAP = 22    # 区分の間に足す空き
PAD_BOTTOM = 34


def build(lang: str = "ja") -> Svg:
    """カードを作る。"""
    groups, size_item = ACHIEVEMENTS[lang], SIZE_ITEMS[lang]
    if lang == "ja":
        aria = "実績。" + "。".join(
            f"{g}：" + "、".join(f"{t} {yr + '年 ' if yr else ''}{r}" for yr, t, r in rows)
            for g, rows in groups) + "。"
    else:
        aria = "Achievements. " + " ".join(
            f"{g}: " + "; ".join(f"{t}{f' ({yr})' if yr else ''} – {r}" for yr, t, r in rows) + "."
            for g, rows in groups)
    svg = Svg("list", aria)
    svg.palette = "skills"
    svg.dots_css = True
    lx, rx = PAD_X, W - PAD_X

    # 中身を先に積んで高さを決める
    fam, wght = LABEL_FONT
    svg.text(KICKER, lx, 46, SIZE_KICKER, wght, "aci", tracking=3 * LABEL_SPREAD, center_y=True, family=fam)
    y = 84
    for gi, (group, rows) in enumerate(groups):
        if gi:
            y += GROUP_GAP
        svg.text(group, lx, y + 18, SIZE_GROUP, 700, "aci", tracking=2, center_y=True)
        y += 40
        for yr, title, result in rows:
            cy = y + ROW_H / 2
            rw = svg.text(result, rx, cy, size_item, 700, "t1", anchor="end", center_y=True)
            tw = svg.text(title, lx, cy, size_item, 400, "t1", center_y=True, max_w=rx - lx - rw - 80)
            end = lx + tw
            if yr:
                end += 12 + svg.text(yr, end + 12, cy + 1, SIZE_YEAR, 400, "t3", center_y=True)
            # 点線は項目の終わりから結果の手前まで。行ごとに点の位置がそろうよう 9px の格子に合わせる
            d0, d1 = end + 16, rx - rw - 16
            d0 = d0 + (-(d0 - lx) % 9)
            if d1 > d0:
                dy = fmt(cy + size_item * .3)
                svg.add(f'<path class="dots" d="M{fmt(d0)} {dy}H{fmt(d1)}"/>')
            y += ROW_H
    h = round(y + PAD_BOTTOM)

    # カードの面と背景の語を、中身の前に入れる
    body, svg.body = svg.body, []
    svg.defs.append(f'<clipPath id="clist"><rect x="0" y="0" width="{W}" height="{h}" rx="8"/></clipPath>')
    svg.add(f'<rect class="tile" x="0" y="0" width="{W}" height="{h}" rx="8"/>')
    svg.add('<g clip-path="url(#clist)">')
    word, size = MARK
    mfam, mwght = MARK_FONT
    svg.mark(word, W - PAD_X, h - PAD_X, size, mwght, mfam)
    svg.add("</g>")
    svg.body += body
    svg.height = h
    return svg


def build_all(offline: bool = False, lang: str = "ja") -> list[Svg]:
    """このファイルが作る画像をすべて返す。"""
    return [build(lang)]


if __name__ == "__main__":
    run_alone(build_all)
