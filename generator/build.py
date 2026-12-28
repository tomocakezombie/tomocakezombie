#!/usr/bin/env python3
"""プロフィール README 用の SVG を生成する。

リポジトリ直下で実行する:
    uv run generator/build.py [--offline] [--strict] [--no-preview] [--only header,tiles]

  --offline     AtCoder を取得せず仮のデータで描く。プレビューも GitHub の API を使わない
  --strict      AtCoder を取得できなければ、何も書き出さずに失敗で終わる。自動更新で使う
  --no-preview  preview.html を作らない
  --only        指定した画像だけ作る。名前は IMAGES のキー

日本語版の画像を assets/、英語版の画像を assets/en/ に書き出し、README.md と README.en.md の alt を
SVG の読み上げ文にそろえ、generator/out/preview.html を作る。
"""
from __future__ import annotations

import sys

sys.dont_write_bytecode = True  # common/ と images/ に __pycache__ を作らないよう、下の import より前に置く

import json  # noqa: E402
import re  # noqa: E402
from pathlib import Path  # noqa: E402
from xml.sax.saxutils import escape  # noqa: E402

from common.paths import ASSETS_DIRS, READMES, REPO  # noqa: E402
from common.svg import write_svgs  # noqa: E402
from common.theme import check_contrast  # noqa: E402
from images import achievements, atcoder, graph, header, research, skills, tiles  # noqa: E402

# 作る画像。この順に作り、alt.json もこの順に並ぶ
IMAGES = {
    "header": header,
    "research": research,
    "graph": graph,
    "achievements": achievements,
    "skills": skills,
    "atcoder": atcoder,
    "tiles": tiles,
}


def parse_only(args: list[str]) -> list[str]:
    """--only header,tiles または --only=header,tiles を画像の名前の列にする。無ければ全部を返す。"""
    for i, a in enumerate(args):
        if a == "--only" and i + 1 < len(args):
            names = args[i + 1]
        elif a.startswith("--only="):
            names = a.split("=", 1)[1]
        else:
            continue
        picked = [n.strip() for n in names.split(",") if n.strip()]
        unknown = [n for n in picked if n not in IMAGES]
        if unknown:
            sys.exit(f"--only に知らない名前: {', '.join(unknown)}（使える名前: {', '.join(IMAGES)}）")
        return [n for n in IMAGES if n in picked]
    return list(IMAGES)


def sync_alts(path: Path, alts: dict[str, str], prefix: str) -> int:
    """README の <img src="PREFIX/NAME-light.svg" alt="…"> の alt を、SVG の読み上げ文にそろえる。

    戻り値は、そろえた <img> の数。
    """
    if not path.exists():
        return 0
    text = path.read_text(encoding="utf-8")
    count = 0

    def repl(m: re.Match) -> str:
        nonlocal count
        if m.group(1) not in alts:
            return m.group(0)
        count += 1
        alt = escape(alts[m.group(1)], {'"': "&quot;"})
        return re.sub(r'alt="[^"]*"', f'alt="{alt}"', m.group(0))

    new = re.sub(rf'<img\s[^>]*src="{re.escape(prefix)}/([a-z0-9-]+)-light\.svg"[^>]*>', repl, text)
    if new != text:
        path.write_text(new, encoding="utf-8")
    return count


def main():
    args = sys.argv[1:]
    offline = "--offline" in args
    names = parse_only(args)
    partial = len(names) < len(IMAGES)

    if "--strict" in args and "atcoder" in names and not atcoder.fetch_atcoder(offline)[1]:
        sys.exit("AtCoder を取得できないため、画像を更新せずに終わります")

    ok = True
    for lang, assets in ASSETS_DIRS.items():
        svgs = [svg for n in names for svg in IMAGES[n].build_all(offline, lang)]
        alts, written = write_svgs(svgs, lang)
        ok = ok and written
        # --only のときは、前回の alt.json に今回の分を上書きする
        alt_path = assets / "alt.json"
        if partial and alt_path.exists():
            alts = {**json.loads(alt_path.read_text(encoding="utf-8")), **alts}
        alt_path.write_text(json.dumps(alts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        count = sync_alts(READMES[lang], alts, assets.relative_to(REPO).as_posix())
        print(f"{READMES[lang].name} の alt を {count} か所そろえました")
    for m in check_contrast():
        ok = False
        print(f"  ! コントラスト不足 {m}")

    if "--no-preview" not in args:
        import preview
        preview.main(offline=offline)
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
