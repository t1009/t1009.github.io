# t1009.github.io

t1009 の作品のサイト。[Astro](https://astro.build/) で作り、GitHub Pages に置く。

## 動かす

```sh
npm ci
npm run dev      # http://localhost:4321/
npm run build    # dist/ に書き出す
```

main に push すると `.github/workflows/deploy.yml` が書き出して Pages に置く（リポジトリの Settings → Pages の Source を「GitHub Actions」にする）。

## ドット絵

トップの白模型の事務所のドット絵は、massing-render の見本（`examples/white_office/site.yaml`）の数字から `scripts/make_pixel_art.py` で描いている（OpenCV、2:1 のアイソメ）。

```sh
python scripts/make_pixel_art.py   # public/pixel/office-day.png・office-night.png
```

ロゴとファビコンのカモは、別に作っているゲーム kamocup のアイコンのカモを 1 マスずつ写したもの（16 × 15 マス）。`scripts/make_logo.py` にドットの並びを書いてあり、SVG と 180 px のホーム画面のアイコンを作る。

```sh
python scripts/make_logo.py        # public/kamo.svg・favicon.svg・apple-touch-icon.png
```

作品の画像（`src/assets/massing-render/`）は massing-render の `docs/images/` の写し。見本の物件はすべて架空。

KAMO CUP の画像は、公開しているリポジトリ（t1009/kamo-cup）の `media/` と、公開中のページの OGP 画像の写し。

ネギ部屋の画像は、公開中のページ（negi.kamocup.app）を Playwright で動かして撮ったもの。部屋の絵（`public/works/negi-beya/`）は 4 倍で描かれた画面を 160 × 100 マスに戻して置き、`image-rendering: pixelated` で拡大する。題字の絵（`src/assets/negi-beya/title.png`）はネギ部屋の OGP 画像。

## 書体

- [DotGothic16](https://fonts.google.com/specimen/DotGothic16)（SIL Open Font License 1.1）
- [Zen Kaku Gothic New](https://fonts.google.com/specimen/Zen+Kaku+Gothic+New)（SIL Open Font License 1.1）
