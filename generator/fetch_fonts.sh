#!/bin/sh
# 画像の生成に使うフォントを generator/fonts/ に取得し、sha256 を確かめる。
# 取得元は google/fonts の commit に固定している。
set -eu
cd "$(dirname "$0")/fonts"

BASE=https://raw.githubusercontent.com/google/fonts

fetch() { # 保存名 commit パス
  curl -fsSL --retry 3 -o "$1" "$BASE/$2/$3"
}

fetch 'NotoSansJP[wght].ttf' 66a36c8c94b1a5d992ee4e7f392fccfe4945767c 'ofl/notosansjp/NotoSansJP%5Bwght%5D.ttf'
fetch 'Jost[wght].ttf' 2aa2768a1ab6a957bc7a6623038282a862777038 'ofl/jost/Jost%5Bwght%5D.ttf'
fetch 'JetBrainsMono[wght].ttf' 5b2a790a0441798066e4271b1052c4aa2237eeee 'ofl/jetbrainsmono/JetBrainsMono%5Bwght%5D.ttf'

shasum -a 256 -c <<'SUMS'
c2f3b4d463500a2ddcd3849cded1fceeb9fd6d1c32e6cbecd568453ba50fc68f  NotoSansJP[wght].ttf
6343b70971000b04c5d401c96ae08ce371086135e999d5e1e1413039c0213076  Jost[wght].ttf
48715a42ec242c21e9f02692891e147d022299a52e48d5e413e1a942193ffeda  JetBrainsMono[wght].ttf
SUMS
