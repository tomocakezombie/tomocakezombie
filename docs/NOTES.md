# プロフィール README の生成メモ

GitHub のプロフィール README を、自作の SVG と Markdown を組み合わせて作っている。

- リポジトリ直下の `README.md` がプロフィールに出る本体。Markdown の見出し（`##`）は置かず、カード（SVG）を並べる。
- 画像は `generator/` のプログラムで作り、直下の `assets/` に書き出す。README からは `assets/…` で参照する。
- `generator/out/` には確認用の `preview.html` ができる（コミットしない）。

## 配置

```
tomocakezombie/
├── README.md            GitHub のプロフィールに出る本体
├── README.en.md         英語版
├── assets/              生成した SVG と alt.json（コミットする）。英語版は assets/en/
├── generator/           生成プログラム
│   ├── build.py         入口
│   ├── preview.py       確認ページを作る
│   ├── fetch_fonts.sh   フォントを取得する
│   ├── common/          全画像で共通の道具
│   ├── images/          画像 1 種類 = 1 ファイル
│   ├── fonts/           OFL-*.txt だけコミット。ttf は .gitignore で除外
│   └── out/             確認用の出力。コミットしない
├── .github/workflows/   AtCoder のカードを毎週更新する
├── docs/NOTES.md        このファイル
├── pyproject.toml       依存は fontTools だけ。版は uv.lock で固定
├── uv.lock
└── .gitignore
```

## フォントの取得

ttf は大きいので git に入れない。初回だけ `generator/fonts/` に置く。どれも SIL Open Font License 1.1。

```sh
generator/fetch_fonts.sh   # 取得して、下の表の sha256 と一致することも確かめる
```

| 書体 | 使う場所 | ファイル | sha256 |
|---|---|---|---|
| Noto Sans JP | 日本語を含む文字列すべて（本文・題・説明など） | `NotoSansJP[wght].ttf`（9,589,900 バイト） | `c2f3b4d463500a2ddcd3849cded1fceeb9fd6d1c32e6cbecd568453ba50fc68f` |
| Jost | 英字だけの文字列（ヘッダーの名前・英字ラベル・背景の語・AtCoder のレートの数字） | `Jost[wght].ttf`（134,996 バイト） | `6343b70971000b04c5d401c96ae08ce371086135e999d5e1e1413039c0213076` |
| JetBrains Mono | シンプル版のタイルの背景の語（`$ whoami`） | `JetBrainsMono[wght].ttf`（187,208 バイト） | `48715a42ec242c21e9f02692891e147d022299a52e48d5e413e1a942193ffeda` |

- 取得元は google/fonts の commit に固定している。
  - Noto Sans JP：`66a36c8c94b1a5d992ee4e7f392fccfe4945767c`
  - Jost：`2aa2768a1ab6a957bc7a6623038282a862777038`
  - JetBrains Mono：`5b2a790a0441798066e4271b1052c4aa2237eeee`
- ライセンス文は `generator/fonts/OFL-NotoSansJP.txt`・`OFL-Jost.txt`・`OFL-JetBrainsMono.txt`。Jost と JetBrains Mono のものは、上と同じ commit の `ofl/<書体>/OFL.txt` から取得した。

| ファイル | sha256 |
|---|---|
| `OFL-NotoSansJP.txt` | `1c05c68c34f9708415aada51f17e1b0092d2cea709bf4a94cd38114f9e73d7d9` |
| `OFL-Jost.txt` | `1af3438a4d5f0ed2bdbc5751a5a67ebf6d537334161184b7fbb68503ef0ea0c5` |
| `OFL-JetBrainsMono.txt` | `b2fe5e8987594e9ffd1d2ca52a2f5d73eb8335243893c5d6254b5ad69269591d` |

## 動かし方

```sh
# 生成からプレビューまで。リポジトリ直下で実行する。初回は uv が .venv/ を作り fontTools を入れる
uv run generator/build.py
open generator/out/preview.html
```

オプション：
- `--offline`：AtCoder を取得せず仮のデータで描く。プレビューも GitHub の API を使わず簡易変換にする。
- `--no-preview`：preview.html を作らない。
- `--only header,tiles`：指定した画像だけ作る。名前は `header` `research` `graph` `achievements` `skills` `atcoder` `tiles`。`alt.json` は前回の内容に今回の分を上書きする。

1 種類の画像だけを試すときは、そのファイルを `generator/` で単体実行する。alt の同期と preview.html の作成はしない。

```sh
cd generator
uv run python -m images.header             # assets/header-light.svg と header-dark.svg だけ書き出す
uv run python -m images.atcoder --offline  # 仮のデータで描く
```

build のたびに次のことが起こる。
- はみ出し・行あふれ・フォントに無い文字・コントラスト不足を見つけると `!` を出し、終了コード 1 で終わる。
- `README.md` の `<img src="assets/…-light.svg" alt="…">` の alt が、SVG の `aria-label` と同じ文に書き換わる。

依存を足すときは `uv add パッケージ名`、環境を作り直すときは `uv sync`。

### preview.html の見方

上のボタンで、言語（日本語／English）、配色（ライト／ダーク）、幅（PC の本文 830px／スマホの画面 360px）、折りたたみの開閉を切り替える。URL の `#` でも指定できる（例：`preview.html#en,dark,sp,open`）。

- README は `gh api /markdown` で GitHub と同じ HTML に変換する。gh を使えないときは簡易変換にして、ページの上にその旨を出す。
- `<picture>` の `<source>` は外し、ライト用とダーク用の画像に差し替えて表示する。GitHub ではサイトのテーマ設定で切り替わる。
- アクセスカウンターは読み込むたびに数が増えるので、代わりの枠を出す。本物を見るときは `uv run generator/preview.py --live-counter`。

## ファイル（generator/ の中）

| パス | 中身 |
|---|---|
| `build.py` | 入口。画像を作って書き出し、alt.json と README の alt をそろえ、プレビューを作る |
| `preview.py` | `out/preview.html` を作る。標準ライブラリだけで、単独でも動く |
| `common/paths.py` | ファイルの置き場所 |
| `common/theme.py` | 寸法、英字の書体、配色 `THEMES`、カードごとの色 `TILE_PALETTES`、CSS、コントラストの確認 |
| `common/font.py` | フォントの字形を path にする `Font`・`CompactPen`、入口の `font("sans")` |
| `common/text.py` | 文字の幅を測る・折り返す・禁則、字面の範囲 `ink_box` |
| `common/svg.py` | `Svg` クラス、書き出し `write_svgs`、単体実行 `run_alone` |
| `common/pixelart.py` | ドット絵を SVG の図形にする `pixel_art` |
| `images/header.py` | ヘッダー |
| `images/tiles.py` | リンクのタイル 3 枚。ドット文字 `PIXEL_FONT` も |
| `images/research.py` | 研究のカード |
| `images/graph.py` | 攻撃グラフ。添えるハムスターのドット絵 `HAMSTER_PIXELS` も |
| `images/achievements.py` | 実績のカード（出力名は `list-*.svg`） |
| `images/skills.py` | 技術のカード 6 枚（出力名は `skill-NAME-*.svg`） |
| `images/atcoder.py` | AtCoder のカード（出力名は `live-*.svg`）。データの取得も |
| `fonts/OFL-*.txt` | フォントのライセンス |

### プログラムの読み方

header を例に、1 枚の画像ができるまで。

1. `build.py` の `main()` が、`IMAGES` の順に `images/header.py` の `build_all()` を呼ぶ。
2. `images/header.py` の `build()` が、先頭のデータを使って `Svg` を組み立てる。`svg.text(...)` で文字を置き、`svg.add('<rect …>')` で図形を足す。
3. `Svg.text()` は `measure()` で幅を測って位置を決め、`Svg.run()` で字形ごとの輪郭を `<defs>` に 1 回だけ登録して `<use>` を並べる。
4. 輪郭は `font("sans").path(…)` が `CompactPen` で path の文字列にする。
5. `write_svgs()` が `Svg.render()` でライトとダークの 2 通りの SVG にし、`assets/header-light.svg` と `header-dark.svg` に書く。
6. `build.py` に戻り、コントラストの確認、`alt.json`、README の alt の同期、`preview.py` の順に進む。

見た目を変えたいときにまず見る場所：
- 中身（文章・項目など）：`images/*.py` の先頭
- 配置：`images/*.py` の `build()`
- 色：`common/theme.py` の `THEMES` と `TILE_PALETTES`
- 英字の書体・ラベルの大きさ：`common/theme.py` の先頭

## 英語版

- `README.en.md` は `README.md` と同じ構成で、`assets/en/` の画像を読む。片方の並びやリンクを変えたら、もう片方も同じように変える。
- 画像はどちらの言語も同じ `build.py` で作る。英語の文は `images/*.py` の先頭に、日本語の文の近くに置いている（`"en"` のキー、`TILES_EN`、`FIELDS_EN` など）。中身を変えるときは両方直す。
- 切り替えのリンクは、どちらも一番上の右寄せの行に置く。英語版から日本語版へは、プロフィール（`https://github.com/tomocakezombie`）に戻す。
- 英文は左揃えにする（`Svg.paragraph` の `justify=False`）。
- 試験名は IPA の英語表記に合わせた。セキュリティ・キャンプと CTF の名前は公式の英語名を確認できなかったので、自分で訳したもの。
- 攻撃グラフの英語版はまだ無い。

## README の構成

| 順 | 中身 | 形 |
|---|---|---|
| 1 | ヘッダー（名前を大きく、背景に Security・KKI） | SVG |
| 2 | リンクのタイル 3 枚（学内掲示板の記事・ゲーム版・シンプル版） | SVG を `<a>` で包む |
| 3 | 研究のカード（`RESEARCH`。題目と 2 段落、背景に Attack Graph） | SVG |
| 4 | 実績のカード（`ACHIEVEMENTS`。背景に RECORD） | SVG |
| 5 | 技術のカード 6 枚（`SKILLS · …`。3 列 × 2 段） | SVG（1 枚 1 画像） |
| 6 | AtCoder のカード（`ATCODER`。背景に AtCoder） | SVG を `<a>` で包む |
| 7 | アクセスカウンター | 外部の画像 |

攻撃グラフ（`images/graph.py`）は今は README に載せていない。生成は続けており、カードの形に作り直してから戻す。

リンクは 4 つ：学内掲示板の記事（`https://tomocakezombie.github.io/blog/post/campus-bulletin-board/`）、ゲーム版（`https://tomocakezombie.github.io/`）、シンプル版（`https://portfolio.tomocakezombie.workers.dev/`）、AtCoder のプロフィール（`https://atcoder.jp/users/kankankanda`）。

見出しと間隔：
- 各カードの左上の英字ラベルが見出しの代わり。
- ヘッダーだけは `<picture>` を段落の外に置き、ほかのカードは 2 つの `<p>` の中に並べる（タイル 3 枚と研究、実績と技術 6 枚と AtCoder）。
- `<p>` の中の画像は 1 行に 1 段ずつ並び、段の間には文字の行の下の余り（約 6px）が空く。ヘッダーの下も同じ。
- 横に並べる画像（半幅のタイル 2 枚・技術の 3 枚）は、画像の中の透明な余白で隙間を作り、段の間と同じ 6px にしている（`images/tiles.py` の `TILE_GAP = 3`、`images/skills.py` の `GAP = 6`）。
- スマホでは画像だけが縮むので、横の隙間は約 2px、段の間は約 6px のまま。

Markdown の注意：
- 段落内の改行は空白になる。そのため 1 段落を 1 行で書く。
- `<details>` は、`<summary>` の後と `</details>` の前に空行が要る。
- 横に並べる `<a>`・`<picture>` の間には、空白も改行も入れない。入れると 1 行に収まらず縦に並ぶ。
- `width="33.33%"` は GitHub の変換でそのまま残る。

## カードごとのメモ

### 背景の語の置き方

背景の語が 1 つのカード（ヘッダー以外のすべて）は、語を右下に、切れずに全部見える形で置く。ヘッダーは語が 2 つあるので、カードの端で切る。

- `Svg.mark()` が、字面（輪郭が実際にある範囲。`ink_box`）の右下の角を指定した点にそろえる。送り幅ではなく字面で合わせるので、g・y・$ の下や字の左右の空きに関係なく余白がそろう。`max_w`・`max_h` を渡すと、その中に収まるまで小さくする。
- ドット文字は、塗るマスのある範囲で同じようにそろえる（`images/tiles.py` の `draw_mark`）。
- 語は面とほぼ同じ色なので、本文と重なっても文字は読める。矢印の丸・「記事を読む」・折れ線には重ならない。

| カード | 置き方 | 字面の大きさ |
|---|---|---|
| 学内掲示板 | 右下の「記事を読む」と矢印の丸の行の上に右寄せ。上はラベルの行の下（y=76）まで | DEFENSE 545×96 |
| ゲーム版・シンプル版 | 矢印の丸の上に右寄せ。上は見出しの行の下（y=84）まで | PRESS START 136×75、$ whoami 330×71 |
| 研究・実績 | 右下の角。右と下に 40px | Attack Graph 617×100、RECORD 518×95 |
| 技術 6 枚 | 右下の角。右と下に 22px。区分名の行より下（y=90 から） | 高さ約 56px |
| AtCoder | 下の行で矢印の丸の左（16px 空ける）。下の端は丸の下の端 | AtCoder 272×55 |

### リンクのタイル

| 位置 | カード | ラベル | 背景の語 | 色 |
|---|---|---|---|---|
| 1 段目・全幅（840×244） | 学内掲示板の記事 | BLOG · SECURITY | DEFENSE（Jost 700） | 緑（`THEMES` のまま） |
| 2 段目・左（420×224） | ゲーム版 | PORTFOLIO · GAME（見出しを兼ねる） | PRESS START（ドット文字） | 青（`game`） |
| 2 段目・右（420×224） | シンプル版 | PORTFOLIO · SIMPLE（見出しを兼ねる） | $ whoami（JetBrains Mono 800） | 白黒（`simple`） |

- 学内掲示板：題「学内掲示板」、説明「公開後に受けた攻撃と、それに合わせて重ねた防御機構の記事」、下の行「Python / PHP / JavaScript」、右下「記事を読む」。
- ゲーム版・シンプル版：題と説明は置かず、ラベルを Jost 600・32px にして見出しにする（`HEADING`）。「PORTFOLIO ·」はラベルの色、「GAME」「SIMPLE」は題の色。下に URL、右下に矢印の丸。
- 右下の矢印の丸は、どのタイルも同じ形（カードと同じ色の面に、`accent` の枠と矢印）。
- ドット文字は `PIXEL_FONT` に 5×7 マスで持つ。色は外側の `<g class="tmark">` から受け継ぐ。
- 画像の中のリンクは押せないので、画像全体を `<a>` で包む。GitHub の変換では `<a>` が残り（`rel="nofollow"` が付く）、画像は `<themed-picture>` に包まれる。

### 研究のカード

- 全幅 840px。高さは文章の量で決まる（今は 514px）。技術のカードと同じ色。
- `RESEARCH` → 題目（28px・太字）→ 説明文 2 段落（21px、行の高さ 38px、段落の間 14px）。
- 改行の位置は、文章を変えずに本文の大きさと段落ごとの字間（`PARA_TRACKING`）で調整している。1〜2 字と句読点だけが行頭に来る行が無いようにした。
  - 1 段落目は字間 +1.05px（1 行 34 字）、2 段落目も +1.05px（1 行 34 字）。両端揃えなので行の幅はどちらも 760px にそろう。
  - 改行の位置が変わらない範囲は、どちらの段落も 0.75〜1.35px。文章を変えたら選び直す。
- 画像の中の文字は選択・検索できないので、alt に全文を入れる。
- 文章に、未発表の数値や学内システムの構成（ホスト名・役割・経路）を書かない。

### 実績のカード

- 全幅 840×520。資格・研修は新しい順。メニュー表のように、項目と結果を点線でつなぐ。
- `ACHIEVEMENTS` → 区分（20px 太字）→ 1 行ずつ、項目（24px）・年（18px）・点線・右寄せの結果（24px 太字）。
- 点線は直径 2.5px の点を 9px おきに並べる（CSS の `.dots`）。行ごとに点の位置がそろうよう、9px の格子に合わせる。
- 色は技術のカードと同じで、枠は無い。

### 技術のカード

- 6 区分を 1 枚ずつのカードにした（`skill-NAME-*.svg`。NAME は app・game・frontend・backend・security・ops）。今は `<a>` で包んでいないが、1 枚ずつ完結した画像なので、包めばそのまま押せるカードになる。
- 画像は 280×168。列の位置ごとに外側の透明な余白を変え（左の列は右に 4px、中は左右に 2px、右の列は左に 4px）、隙間 6px・見える幅は 3 枚とも 276px・外の端は全幅のカードとそろう。並べ替えるときは `SKILLS` の順番を変える。
- ラベル（Jost 600・14px）→ 区分名（22px 太字）→ 下に技術名（19px）。背景の技術名は区分名の行より下に収まるまで小さくするので、6 枚とも字面の高さが約 56px にそろう。
- スマホでは 1 枚が約 98px 幅になり、ラベルは約 5px、区分名は約 8px になる。

### AtCoder のカード

- 全幅 840×372。薄い灰色の面。README ではカード全体をプロフィールへのリンクにし、右下に矢印の丸を置く。
- `ATCODER` → ユーザー名 → 現在のレート（Jost 700・80px）→ 小さな丸（レートの色）と色の名前 → 最高と参加回数。右に折れ線、下にデータの出どころと取得日。
- レートの色は面に使わず、折れ線・点・小さな丸・帯だけに使う。数字は題の色。
- データは `https://atcoder.jp/users/kankankanda/history/json` から取る。公式に公開された API ではないので、形が変わったり取得に失敗したりしたら、仮のデータで描いてその旨を画像と alt に出す。

## 色

色は `common/theme.py` の `THEMES` で管理する。図形はライトとダークで同じで、`<style>` だけが変わる。

| 役割 | キー | ライト | ダーク |
|---|---|---|---|
| 地（透明。下に来る GitHub の地） | `page` | `#ffffff` | `#0d1117` |
| 見出し | `t1` | `#1e3932` | `#f2f0eb` |
| 本文 | `t2` | `#2d4741` | `#dcd8cf` |
| 補足 | `t3` | `#5c6e68` | `#a7a39a` |
| 罫線 | `rule` | `#1e3932` 20% | `#f2f0eb` 20% |
| アクセント（線・文字） | `accent` | `#00754a` | `#4fb88a` |
| 淡い面（導かれた結果） | `accent_soft` | `#e6f2ec` | `#132a21` |
| カードの面 | `tile` | `#eef6f2` | `#12211c` |
| 背景の語 | `tile_mark` | `#dcebe4` | `#1a2f27` |

### カードごとの色（`TILE_PALETTES`）

`Svg.palette` にキーを入れると、その画像でだけ `THEMES` の同じキーを上書きする。学内掲示板と攻撃グラフは `THEMES` のまま（緑）。

技術（`skills`）：灰色寄りの青。研究・実績のカードも同じ色を使う。

| 役割 | ライト | ダーク |
|---|---|---|
| 面 `tile` | `#ecf0f6` | `#18202c` |
| 背景の語 `tile_mark` | `#dbe2ec` | `#222b39` |
| 見出し `t1` | `#1e2733` | `#e9eef4` |
| 本文 `t2` | `#344050` | `#cfd7e1` |
| 補足 `t3` | `#536173` | `#9eaab9` |
| ラベル `accent_ink`・`accent` | `#4a5b72` | `#a3b3c8` |

ヘッダー（`header`）：技術のカードの `tile`・`tile_mark`・`t1`・`accent_ink` を使い、名前の下の線 `accent` は `THEMES` の緑（`#00754a`／`#4fb88a`）のまま。

ゲーム版（`game`）：サイトの紺 `#1b2a4a`・青 `#1d6f99`・水色 `#51b9e3` から。

| 役割 | ライト | ダーク |
|---|---|---|
| 面 `tile` | `#e8f3fa` | `#1b2a4a` |
| 背景の語 `tile_mark` | `#d8e9f4` | `#22345a` |
| 見出し `t1` | `#1b2a4a` | `#f4fbff` |
| 本文 `t2` | `#2b3d61` | `#d5e4f0` |
| 補足 `t3` | `#4a5d7e` | `#a6b8cf` |
| ラベル `accent_ink` | `#1d6f99` | `#51b9e3` |
| 丸の枠と矢印 `accent` | `#1b2a4a` | `#51b9e3` |

- ライトの面は、サイトの淡い水色 `#f4fbff` だと GitHub の白との比が 1.04 でほとんど見えないので、`#e8f3fa`（1.13）にした。

シンプル版（`simple`）：サイトの `#111` `#fff` `#e5e5e5` `#595959` から。

| 役割 | ライト | ダーク |
|---|---|---|
| 面 `tile` | `#f5f5f5` | `#1c1c1c` |
| 背景の語 `tile_mark` | `#e5e5e5` | `#262626` |
| 見出し `t1` | `#111111` | `#ffffff` |
| 本文 `t2` | `#333333` | `#e5e5e5` |
| 補足 `t3`・ラベル `accent_ink` | `#595959` | `#a3a3a3` |
| 丸の枠・矢印 `accent` | `#111111` | `#ffffff` |

- ダークの面は、サイトの `#111` だと GitHub の地との比が 1.03 で見えないので、`#1c1c1c`（1.11）にした。

AtCoder（`atcoder`）：

| 役割 | ライト | ダーク |
|---|---|---|
| 面 `tile` | `#f2f3f5` | `#1d2127` |
| 背景の語 `tile_mark` | `#e4e6ea` | `#272c33` |
| 数字 `t1`・丸の枠と矢印 `accent`・目盛りの線 `rule`（20%） | `#1f2328` | `#eef0f3` |
| ユーザー名 `t2` | `#3b424b` | `#d2d6dc` |
| 補足・ラベル `t3` `accent_ink` | `#59616b` | `#9ca4ae` |

### AtCoder のレート色

公式の色をもとに、地の上で 3:1 未満になるものだけ明るさを変えた。折れ線と点は図形なので 3:1 を基準にし、カードの面の上でも全色 3:1 以上になることを `check_contrast` が毎回確かめる。

| 色 | 範囲 | 公式 | ライト | ダーク |
|---|---|---|---|---|
| 灰 | 0–399 | `#808080` | `#808080` | `#a0a0a0` |
| 茶 | 400–799 | `#804000` | `#804000` | `#c2834e` |
| 緑 | 800–1199 | `#008000` | `#008000` | `#3fb950` |
| 水 | 1200–1599 | `#00c0c0` | `#008b8b` | `#00c0c0` |
| 青 | 1600–1999 | `#0000ff` | `#0000ff` | `#6f8dff` |
| 黄 | 2000–2399 | `#c0c000` | `#8a8a00` | `#c0c000` |
| 橙 | 2400–2799 | `#ff8000` | `#c45f00` | `#ff8000` |
| 赤 | 2800– | `#ff0000` | `#ff0000` | `#ff0000` |

- 折れ線と小さな丸は現在のレートの色、各点はその回のレートの色。
- 折れ線の背景には、色の境目ごとに薄い帯を敷く（不透明度 ライト 10%、ダーク 16%）。
- 縦軸は 0 から始まり、上限は最高レートの少し上を 400 刻みで切り上げた値（最低 800）。

### コントラスト比

`build.py` が毎回確かめる。文字は 4.5 以上、矢印・丸の枠・名前の下の線は図形なので 3 以上。

| カード | 見出し | 本文 | 補足 | ラベル | 矢印／丸の面 | 丸の枠・線／面 | 背景の語／面 | 面／GitHub の地 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ヘッダー ライト | 13.2 | – | – | 6.1 | – | 5.0 | 1.14 | 1.14 |
| ヘッダー ダーク | 14.0 | – | – | 7.7 | – | 6.7 | 1.15 | 1.16 |
| 技術・研究・実績 ライト | 13.2 | 9.2 | 5.5 | 6.1 | – | – | 1.14 | 1.14 |
| 技術・研究・実績 ダーク | 14.0 | 11.3 | 7.0 | 7.7 | – | – | 1.15 | 1.16 |
| ゲーム版 ライト | 12.6 | 9.6 | 5.9 | 4.9 | 10.3 | 12.6 | 1.10 | 1.13 |
| ゲーム版 ダーク | 13.6 | 11.0 | 7.0 | 6.4 | 10.3 | 6.4 | 1.16 | 1.33 |
| シンプル版 ライト | 17.3 | 11.6 | 6.4 | 6.4 | 17.3 | 17.3 | 1.16 | 1.09 |
| シンプル版 ダーク | 17.0 | 13.5 | 6.8 | 6.8 | 17.0 | 17.0 | 1.13 | 1.11 |
| AtCoder ライト | 14.2 | 9.2 | 5.7 | 5.7 | 14.2 | 14.2 | 1.13 | 1.11 |
| AtCoder ダーク | 14.2 | 11.1 | 6.4 | 6.4 | 14.2 | 14.2 | 1.15 | 1.17 |

## ファイルサイズ

ライトとダークで同じ。

| 画像 | サイズ |
|---|---:|
| header | 7.6 KB |
| tile-board／game／simple | 32.8／9.1／11.0 KB |
| research | 90.3 KB |
| graph | 38.4 KB |
| list | 39.6 KB |
| skill-app／game／frontend／backend／security／ops | 7.0／6.8／11.3／11.6／8.7／5.7 KB（計 51.1 KB） |
| live（実データ） | 24.2 KB |

README が読み込むのは、片方のテーマで 14 枚、合計約 304 KB。サイズはほぼ使う字形の種類の数で決まり、研究のカード（153 種類）が一番大きい。

## 制約・注意点

文字（フォント）
- `<img>` で表示する SVG では外部フォントを使えないので、文字はすべて輪郭（path）にして埋め込む。
- 漢字 1 字あたり約 0.5KB、同じ字の 2 回目以降は 1 字 30 バイトほど。
- fontTools の `SVGPathPen` だと「攻」1 字が 2.7KB になる。相対座標と短縮命令を使う `CompactPen` で約 0.5KB まで縮めている。
- 可変フォントは `TTFont.getGlyphSet(location={"wght": 700})` で、使う字だけをその太さに補間する。
- 字間は 1 字ずつ位置をずらして作る。カーニングや約物の詰めは効かせていない。
- 画像の中の文字は選択・検索できないので、alt に全文を書く。
- 英字の書体（Jost）は英字だけの文字列に使い、日本語を含む文字列は Noto Sans JP で描く。和文と欧文が混ざる本文・補足の英字（「Python / PHP / JavaScript」など）は Noto のまま。

大きさ
- 幅 840px の画像は、PC（本文 830px）ではほぼ等倍、スマホ（本文約 296px）では約 0.35 倍になる。研究の本文 21px はスマホで約 7.4px。
- 技術のカードは 3 列なので、スマホでは特に小さい。

リンク
- `<img>` の SVG の中のリンクは押せない。画像全体を `<a>` で包むので、1 枚＝1 リンク。技術のカードを 1 枚ずつの画像にしたのはこのため。

アニメーション
- 攻撃グラフは、枠が攻撃の順に光り、矢印の破線が流れる。読み込み直後の静止画でも図は全部見える。
- `prefers-reduced-motion: reduce` の人には止まった図を出す。

GitHub での表示
- GitHub は画像をキャッシュするので、AtCoder の画像は生成し直してコミットしないと数値が変わらない。`.github/workflows/update-atcoder.yml` が毎週月曜 6:17（日本時間）に作り直し、main にコミットする。Actions の画面から手動でも動かせる。取得に失敗した週は `--strict` により何も書き換えず、前のカードを残す。

## ライセンス

- Noto Sans JP・Jost・JetBrains Mono は SIL Open Font License 1.1。ライセンス文は `generator/fonts/OFL-*.txt`。
  - Jost：Copyright 2020 The Jost Project Authors。
  - JetBrains Mono：Copyright 2020 The JetBrains Mono Project Authors。
  - SVG に字形の輪郭を埋め込むのは、文書へのフォントの埋め込みにあたり、フォントファイルそのものを配るわけではない。
- `generator/` のプログラムと生成物は一から書いたもの。タイルの配置、ドット文字（`PIXEL_FONT`）、ハムスターのドット絵も自作。
