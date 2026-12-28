"""研究：カードに題目と説明文を置き、背景に大きな語を薄く敷く。

画像の中の文字は選択・検索できないので、alt に全文を入れる。
文章には、未発表の数値や学内システムの構成を書かない。
"""
from __future__ import annotations

from common.svg import Svg, run_alone
from common.theme import LABEL_FONT, LABEL_SPREAD, MARK_FONT, SIZE_KICKER, W

RESEARCH_KICKER = "RESEARCH"
RESEARCH_TITLE = {
    "ja": "実ネットワークにおける攻撃グラフの構築と評価",
    "en": "Constructing and Evaluating Attack Graphs in Real Networks",
}
RESEARCH_PARAGRAPHS = {"ja": [
    "攻撃グラフは、攻撃者がネットワーク内でたどれる攻撃経路をグラフにしたものです。"
    "どの脆弱性や設定を直せば経路を断てるかを、防御側が網羅的に確かめるのに使えます。",
    "ただし、攻撃グラフを作るための規則は現実を単純化しており、"
    "「誰がその操作をするのか」といった情報を捨てているため、現実にはない経路まで出してしまうことがあります。"
    "私の研究では、この規則を改善した既存の提案を、学内の実際のネットワークのデータに当てはめて比べています。"
    "規則がどの情報を残し、どの情報を捨てるかによって、誤検知と見逃しのどちらに偏るかを分析しています。",
], "en": [
    "An attack graph maps the paths an attacker could take through a network. "
    "Defenders can use it to check systematically which vulnerabilities or settings to fix to cut those paths off.",
    "However, the rules used to build attack graphs simplify reality. Because they discard details such as "
    "“who performs this action,” they can produce paths that do not exist in practice. "
    "In my research, I apply existing proposals for improving these rules to data from a real campus network "
    "and compare them. I analyze how the information each rule keeps or discards shifts the results "
    "toward false positives or missed attacks.",
]}
MARK = ("Attack Graph", 100)  # 背景の語と大きさ px

PAD_X = 40          # 左右の余白
SIZE_TITLE = {"ja": 28, "en": 25}
SIZE_TEXT = 21
# 段落ごとの字間 px。1 行に入る字数を変えて、「す。」のような短い字だけが次の行の頭に来ないようにする。
# 1 段落目は 0.75〜1.35、2 段落目は 0.75〜1.35 の範囲なら改行の位置が変わらない。文章を変えたら選び直す
PARA_TRACKING = {"ja": [1.05, 1.05], "en": [0, 0]}
LINE_H = 38
PARA_GAP = 14
PAD_BOTTOM = 40


def build(lang: str = "ja") -> Svg:
    """カードを作る。"""
    title, paragraphs = RESEARCH_TITLE[lang], RESEARCH_PARAGRAPHS[lang]
    if lang == "ja":
        aria = "研究。" + title + "。" + "".join(paragraphs)
    else:
        aria = f"Research: {title}. " + " ".join(paragraphs)
    svg = Svg("research", aria)
    svg.palette = "skills"

    # 中身を先に積んで高さを決め、面と背景の語は後から中身の前に差し込む
    lx = PAD_X
    y = 46
    fam, wght = LABEL_FONT
    svg.text(RESEARCH_KICKER, lx, y, SIZE_KICKER, wght, "aci", tracking=3 * LABEL_SPREAD, center_y=True, family=fam)
    y += 50
    svg.text(title, lx, y, SIZE_TITLE[lang], 700, "t1", tracking=1 if lang == "ja" else 0, center_y=True, max_w=W - PAD_X * 2)
    top = y + 30
    for i, para in enumerate(paragraphs):
        if i:
            top += PARA_GAP
        top = svg.paragraph(para, lx, top, W - PAD_X * 2, SIZE_TEXT, 400, "t2", lh=LINE_H,
                            tracking=PARA_TRACKING[lang][i], justify=lang == "ja")
    h = round(top + PAD_BOTTOM - (LINE_H - SIZE_TEXT) / 2)

    svg.defs.append(f'<clipPath id="cresearch"><rect x="0" y="0" width="{W}" height="{h}" rx="8"/></clipPath>')
    body, svg.body = svg.body, []
    svg.add(f'<rect class="tile" x="0" y="0" width="{W}" height="{h}" rx="8"/>')
    svg.add('<g clip-path="url(#cresearch)">')
    word, size = MARK
    mfam, mwght = MARK_FONT
    svg.mark(word, W - PAD_X, h - PAD_X, size, mwght, mfam, max_w=W - PAD_X * 2)
    svg.add("</g>")
    svg.body += body
    svg.height = h
    return svg


def build_all(offline: bool = False, lang: str = "ja") -> list[Svg]:
    """このファイルが作る画像をすべて返す。"""
    return [build(lang)]


if __name__ == "__main__":
    run_alone(build_all)
