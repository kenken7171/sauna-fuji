# CLAUDE.md

クトゥルフ神話TRPG シナリオの制作リポジトリ（汎用ガイド）。
**TALTO・BOOTH配布を前提とした SSOT（単一ソース）＋ビルド出力構成。**
`scenario/` が手で編集する唯一の正であり、`dist/` はすべて生成物である。

**この作品が何であるか**（スペック・設定・設計意図）は [`meta/concept.md`](meta/concept.md) にある。

## 構成

| パス | 役割 |
|---|---|
| `.claude/rules/` | **記法と技術規約（本編を書く前に読む）** |
| `.claude/agents/` | `pl-tester`（PL視点・盲検）／`consistency-auditor`（整合監査） |
| `.claude/skills/` | `retro-harness`（卓後のふりかえり） |
| `meta/` | **公開物に含めない。** 制作メモ・実卓記録・この作品の約束・NGワード |
| `scenario/` | **★ ここが唯一の正。手で編集する** |
| `scenario/00_overview.md` | **PLに卓前配布する唯一のファイル。** 丸ごとPLに渡る |
| `scenario/01_kp_guide/` | KP専用（真相・専用ルール・ギミック解説・フロー図・HO運用） |
| `scenario/02_characters.md` | KP専用：NPC・エネミーデータ |
| `scenario/03_chapters/` | 本編（時系列順） |
| `scenario/04_handouts/` | ハンドアウト（**ファイル丸ごとPL公開前提**） |
| `scenario/assets/` | 配布用PNG・マップ・挿図 |
| `scripts/` | `build.py`（★これを実行する）／`build_handouts.py`／`build_reading_script.py` |
| `dist/` | すべて生成物（`reading_script.md` を除き `.gitignore`） |

## ★ `scenario/` を編集したら必ずビルドする

```bash
python3 scripts/build.py
```

1. 見出しアンカーの軽微なズレを自動修正
2. 相対リンクとアンカーを検証（問題があれば**止まる**）
3. `dist/pl_view.md` を生成（PLに見せてよい部分だけ抽出）
4. 検査（**`※KP情報` の混入は止まる。** NGワードと時刻軸・HO同期は警告）
5. `dist/fulltext.md` を生成（全ページ結合）
6. 読み上げ台本 `dist/reading_script.md` を再生成

**`dist/` は生成物。直接編集しない。** 編集は `scenario/` 側だけで行う。
ユーザーに変更を報告する前にビルドを通すこと。

配布用PNGは別実行（macOS専用）：`python3 scripts/build_handouts.py`

## ルール

| 読むもの | いつ |
|---|---|
| [`.claude/rules/scenario-format.md`](.claude/rules/scenario-format.md) | **本編・ハンドアウトを書く前に必ず。** PL/KPの分離、見出しの中立化、配布トリガー、時刻の軸 |
| [`.claude/rules/build-and-assets.md`](.claude/rules/build-and-assets.md) | リンクとアンカー、配布用PNG/SVG、読み上げ台本、プレースホルダ |
| [`meta/promises.md`](meta/promises.md) | **この作品固有の「崩してはいけない約束」。** 抵触する変更は黙ってやらず確認する |

## 執筆のトーン

- 読み上げテキストは引用ブロック（`>`）で書く。KPがそのまま音読できる文体にする
- 判定・データは表で書く。KPが卓の最中に目で引ける形にする
- **KPへの指示は引用ブロックに入れない。** `※KP情報：` で始める
- 日本語の校正：キリル文字などの混入に注意（`build.py` が `CYRILLIC` として検出する）

## 公開について

GitHub で1本のツリーとして公開する（KP用／PL用には**ファイルを分けない**方針）。

- **PLに卓前配布するのは [`scenario/00_overview.md`](scenario/00_overview.md) だけ。**
  スペック／時間配分／推奨技能／注意書きが入っており、**ネタバレを一切含まない。**
- **`dist/pl_view.md` はPLに渡すものではない。** `pl-tester` による**検証専用**で、
  卓中にPLが見聞きするテキストを**全量**抽出したもの（クライマックスの読み上げも
  全エンディングも入る）。用途は「**卓の進行上、PLがその時点で知るはずのない情報が
  混ざっていないか**」を洗うことだけ。
- 外部のAIエージェントに読ませる場合は **`dist/fulltext.md` を渡す**。
