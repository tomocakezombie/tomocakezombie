#!/usr/bin/env python3
"""README を GitHub と同じ見た目で確認する generator/out/preview.html を作る。

ふつうは build.py の最後に呼ばれる。リポジトリ直下で単独でも動く:
    uv run generator/preview.py [--offline] [--live-counter]

README.md と README.en.md は gh api /markdown で GitHub と同じ HTML に変換する。gh を使えないときや --offline のときは
簡易変換にして、ページの上にその旨を出す。<picture> の <source> は外し、ライト用とダーク用の画像を
ボタンで切り替える。アクセスカウンターは読み込むたびに数が増えるので、--live-counter を付けない限り
代わりの枠を出す。URL の # で初期状態を指定できる。例 #en,dark,sp,open
"""
from __future__ import annotations

import datetime as dt
import html
import os
import re
import subprocess
import sys
from pathlib import Path

from common.paths import PREVIEW as OUT, READMES, REPO

# README の画像のパスは直下から見たものなので、preview.html の場所から見た直下へのパスを前に付ける
ASSET_PREFIX = Path(os.path.relpath(REPO, OUT.parent)).as_posix() + "/"
REPO_CONTEXT = "tomocakezombie/tomocakezombie"  # 変換 API がメンションなどを解決するときのリポジトリ

# GitHub の Primer の既定値に近い色
GH = {
    "light": {"bg": "#ffffff", "fg": "#1f2328", "muted": "#59636e", "border": "#d1d9e0", "link": "#0969da", "stripe": "#f6f8fa"},
    "dark": {"bg": "#0d1117", "fg": "#f0f6fc", "muted": "#9198a1", "border": "#3d444d", "link": "#4493f8", "stripe": "#151b23"},
}

# アクセスカウンターは読み込むたびに数が増えるので、代わりの枠に差し替える
COUNTER_HOST = "count.getloli.com"
COUNTER_PLACEHOLDER = (
    '<span style="display:inline-flex;align-items:center;justify-content:center;width:100%;max-width:480px;'
    'height:96px;padding:0 8px;border:1px dashed #8c959f;border-radius:6px;color:#8c959f;font-size:13px;'
    'line-height:1.4;text-align:center">アクセスカウンター<br>（プレビューでは読み込まない）</span>')
LIVE_COUNTER = "--live-counter" in sys.argv


def render_with_github(md_path: Path) -> str:
    """gh api で GitHub の Markdown 変換を使う。失敗したら例外を出す。"""
    r = subprocess.run(
        ["gh", "api", "-X", "POST", "/markdown", "-f", "mode=gfm", "-f", f"context={REPO_CONTEXT}",
         "-F", f"text=@{md_path}"],
        capture_output=True, text=True, timeout=30)
    if r.returncode != 0 or not r.stdout.strip():
        raise RuntimeError((r.stderr or "空の応答").strip().splitlines()[-1])
    return r.stdout


def render_simple(md: str) -> str:
    """空行で区切ったかたまりごとに、HTML はそのまま、それ以外は段落か見出しにする。"""
    out = []
    for block in re.split(r"\n\s*\n", md.strip()):
        b = block.strip()
        if b.startswith("<"):
            out.append(b)
            continue
        m = re.match(r"(#{1,6})\s+(.*)", b)
        if m:
            n = len(m.group(1))
            out.append(f"<h{n}>{html.escape(m.group(2))}</h{n}>")
            continue
        t = html.escape(b)
        t = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", r'<img src="\2" alt="\1">', t)
        t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', t)
        out.append(f"<p>{t}</p>")
    return "\n".join(out)


def adapt(body: str, theme: str) -> str:
    """テーマに合わせて画像パスを差し替える。<source> は外す。カウンターは代わりの枠にする。"""
    body = re.sub(r"<source\b[^>]*>", "", body)
    if theme == "dark":
        body = re.sub(r'(src="assets/[^"]+)-light\.svg"', r'\1-dark.svg"', body)
    body = body.replace('src="assets/', f'src="{ASSET_PREFIX}assets/')
    if not LIVE_COUNTER:
        h = re.escape(COUNTER_HOST)
        body = re.sub(r'<a\b[^>]*>\s*<img\b[^>]*' + h + r'[^>]*>\s*</a>|<img\b[^>]*' + h + r'[^>]*>',
                      COUNTER_PLACEHOLDER, body)
    return body


CSS = """
* { box-sizing: border-box; }
body { margin: 0; padding: 16px 24px 40px; background: #e9ecef; color: #1f2328;
       font: 14px/1.5 -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif; }
.top h1 { font-size: 18px; margin: 0 0 2px; }
.top p { margin: 0 0 4px; color: #57606a; }
.top .warn { color: #9a3412; font-weight: 600; }
.ctrl { margin: 8px 0 0; display: flex; gap: 16px; flex-wrap: wrap; }
.ctrl span { display: inline-flex; gap: 0; }
.ctrl button { font: inherit; padding: 4px 12px; cursor: pointer; border: 1px solid #afb8c1; background: #f6f8fa; }
.ctrl span button:first-child { border-radius: 6px 0 0 6px; }
.ctrl span button:last-child { border-radius: 0 6px 6px 0; border-left: 0; }
.ctrl button.on { background: #1f2328; color: #fff; border-color: #1f2328; }
.cols { display: flex; gap: 24px; align-items: flex-start; margin-top: 16px; }
/* 表示の切り替え：body の data-theme / data-width に合う枠だけ出す */
.pane { display: none; }
body[data-lang=ja] .col.en, body[data-lang=en] .col.ja { display: none; }
body[data-theme=light][data-width=pc] .pane.light.pc, body[data-theme=light][data-width=sp] .pane.light.sp,
body[data-theme=dark][data-width=pc] .pane.dark.pc, body[data-theme=dark][data-width=sp] .pane.dark.sp { display: block; }
/* GitHub のプロフィール欄に似せた外枠 */
.pane { border-radius: 6px; }
.pane.pc { width: 928px; padding: 24px; }          /* 本文 830px に枠の内側の余白を足した幅 */
.pane.sp { width: 360px; padding: 16px; }          /* スマホの画面幅 */
.box { border: 1px solid; border-radius: 6px; }
.box-head { padding: 8px 16px; font-size: 12px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }
.pc .markdown-body { padding: 24px; }
.sp .markdown-body { padding: 16px; }
.markdown-body { font-size: 16px; line-height: 1.5; word-wrap: break-word;
                 font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif; }
.markdown-body > *:first-child { margin-top: 0 !important; }
.markdown-body > *:last-child { margin-bottom: 0 !important; }
.markdown-body p, .markdown-body details, .markdown-body ul, .markdown-body table { margin-top: 0; margin-bottom: 16px; }
.markdown-body h1, .markdown-body h2, .markdown-body h3 { margin: 24px 0 16px; font-weight: 600; line-height: 1.25; }
.markdown-body img { max-width: 100%; height: auto; box-sizing: content-box; border-style: none; }
.markdown-body a { text-decoration: underline; text-underline-offset: .2rem; }
.markdown-body summary { cursor: pointer; display: list-item; }
.markdown-body details > *:last-child { margin-bottom: 0; }
.markdown-body h2 { font-size: 1.5em; padding-bottom: .3em; border-bottom: 1px solid; }
.markdown-body ul { padding-left: 2em; }
.markdown-body li + li { margin-top: .25em; }
.markdown-body table { border-spacing: 0; border-collapse: collapse; display: block; width: max-content; max-width: 100%; overflow: auto; }
.markdown-body td, .markdown-body th { padding: 6px 13px; border: 1px solid; }
.markdown-body th { font-weight: 600; }
"""


def theme_css(theme: str) -> str:
    c = GH[theme]
    return (f".pane.{theme} {{ background: {c['bg']}; color: {c['fg']}; }}"
            f".pane.{theme} .box {{ border-color: {c['border']}; }}"
            f".pane.{theme} .box-head {{ color: {c['muted']}; border-bottom: 1px solid {c['border']}; }}"
            f".pane.{theme} .markdown-body a {{ color: {c['link']}; }}"
            f".pane.{theme} .markdown-body h2 {{ border-color: {c['border']}; }}"
            f".pane.{theme} .markdown-body td, .pane.{theme} .markdown-body th {{ border-color: {c['border']}; }}"
            f".pane.{theme} .markdown-body tr:nth-child(2n) {{ background: {c['stripe']}; }}"
            f".pane.{theme} .markdown-body img {{ background-color: {c['bg']}; }}")


def pane(body: str, theme: str, width: str, label: str = "tomocakezombie / README.md") -> str:
    return (f'<div class="pane {theme} {width}"><div class="box">'
            f'<div class="box-head">{html.escape(label)}</div>'
            f'<article class="markdown-body">{body}</article></div></div>')


def convert(path: Path, offline: bool) -> tuple[str, str | None]:
    """Markdown を HTML にする。戻り値は HTML と、簡易変換にした理由。GitHub で変換できたら理由は None。"""
    if offline:
        return render_simple(path.read_text(encoding="utf-8")), "--offline のため"
    try:
        return render_with_github(path), None
    except Exception as e:  # gh が無い、ログインしていない、オフラインなど
        return render_simple(path.read_text(encoding="utf-8")), f"GitHub の変換 API を使えなかったため（{e}）"


def main(offline: bool = False):
    """preview.html を書き出す。"""
    problems = []
    cols = ""
    for lang, path in READMES.items():
        if path.exists():
            body, why = convert(path, offline)
            if why and why not in problems:
                problems.append(why)
        else:
            body = ""
            problems.append(f"{path.name} がありません")
        panes = "".join(pane(adapt(body, th), th, w, f"tomocakezombie / {path.name}")
                        for th in ("light", "dark") for w in ("pc", "sp"))
        cols += f'<div class="col {lang}">{panes}</div>'
    if problems:
        note_cls = "warn"
        note = "簡易変換で表示しています：" + " / ".join(problems) + "。実際の表示と違う場合があります。"
    else:
        note_cls, note = "", "GitHub の Markdown 変換 API（gh api /markdown）で変換した結果です。"

    now = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    page = f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<title>README プレビュー</title>
<style>{CSS}{theme_css("light")}{theme_css("dark")}</style>
</head>
<body data-lang="ja" data-theme="light" data-width="pc">
<div class="top">
  <h1>README プレビュー</h1>
  <p class="{note_cls}">{html.escape(note)}（{now} 生成）</p>
  <p>アクセスカウンターは開くたびに数が増えるため、代わりの枠にしています。URL の # でも指定できます（例：#en,dark,sp,open）。</p>
  <div class="ctrl">
    <span><button data-k="lang" data-v="ja">日本語</button><button data-k="lang" data-v="en">English</button></span>
    <span><button data-k="theme" data-v="light">ライト</button><button data-k="theme" data-v="dark">ダーク</button></span>
    <span><button data-k="width" data-v="pc">PC 幅（830px）</button><button data-k="width" data-v="sp">スマホ幅（360px）</button></span>
    <span><button id="open">折りたたみを開く</button><button id="close">閉じる</button></span>
  </div>
</div>
<div class="cols">{cols}</div>
<script>
  const b = document.body;
  function sync() {{
    document.querySelectorAll(".ctrl button[data-k]").forEach(x =>
      x.classList.toggle("on", b.dataset[x.dataset.k] === x.dataset.v));
  }}
  function setAll(open) {{ document.querySelectorAll("details").forEach(d => d.open = open); }}
  document.querySelectorAll(".ctrl button[data-k]").forEach(x => x.onclick = () => {{
    b.dataset[x.dataset.k] = x.dataset.v;
    sync();
  }});
  document.getElementById("open").onclick = () => setAll(true);
  document.getElementById("close").onclick = () => setAll(false);
  for (const tok of location.hash.slice(1).split(",")) {{
    if (tok === "light" || tok === "dark") b.dataset.theme = tok;
    else if (tok === "ja" || tok === "en") b.dataset.lang = tok;
    else if (tok === "pc" || tok === "sp") b.dataset.width = tok;
    else if (tok === "open") setAll(true);
  }}
  sync();
</script>
</body>
</html>
"""
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(page, encoding="utf-8")
    print(f"preview.html を作りました（{'GitHub API' if not note_cls else '簡易変換'}）")


if __name__ == "__main__":
    main(offline="--offline" in sys.argv)
