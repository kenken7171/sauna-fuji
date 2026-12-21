#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""『サウナ富士』ビルド。scenario/ を編集したら必ず実行する。

  1. 見出しアンカーの軽微なズレを自動修正（旧 fix_anchors.py）
  2. 相対リンク・アンカー・表崩れ・キリル文字混入の検証（旧 check_links.py）
  3. 検査（※KP情報の混入／NGワード／時刻の軸／HOとPNGテンプレートの同期）
  4. dist/pl_view.md を生成（PLに見せてよい部分だけ抽出）
  5. dist/fulltext.md を生成（全ページ結合。旧 build_fulltext.py）
  6. dist/reading_script.md を生成（scripts/build_reading_script.py を呼ぶ）

配布用PNGは macOS 専用なので別実行：python3 scripts/build_handouts.py
"""
import collections
import glob
import io
import os
import re
import subprocess
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCEN = os.path.join(ROOT, "scenario")
DIST = os.path.join(ROOT, "dist")
META = os.path.join(ROOT, "meta")

# PL公開領域（NGワード検査と pl_view.md の対象）
PL_GLOBS = ["scenario/00_overview.md",
            "scenario/03_chapters/*.md",
            "scenario/04_handouts/*.md"]

# dist/fulltext.md の結合順。ページを増やしたらここに足す。
ORDER = [
    ("scenario/00_overview.md", "概要（PL公開）"),
    ("scenario/01_kp_guide/01_truth_and_timeline.md", "KP｜あらすじ・真相・タイムライン"),
    ("scenario/01_kp_guide/02_system_miirare.md", "KP｜専用ルール【魅入られ度】"),
    ("scenario/01_kp_guide/03_map_gimmick_guide.md", "KP｜地図ギミック解説"),
    ("scenario/01_kp_guide/04_flowcharts.md", "KP｜フロー図"),
    ("scenario/01_kp_guide/05_handout_guide.md", "KP｜ハンドアウト運用ガイド"),
    ("scenario/02_characters.md", "KP｜NPC・エネミーデータ"),
    ("scenario/03_chapters/01_intro.md", "第1章 導入"),
    ("scenario/03_chapters/02_day1_dec30.md", "第2章 12月30日"),
    ("scenario/03_chapters/03_day2_dec31.md", "第3章 12月31日"),
    ("scenario/03_chapters/04_day3_jan01.md", "第4章 1月1日・探索"),
    ("scenario/03_chapters/05_climax.md", "第5章 クライマックス"),
    ("scenario/03_chapters/06_ending.md", "第6章 エンディング"),
    ("scenario/04_handouts/HO-01_薪小屋の出荷伝票.md", "HO-01 薪小屋の出荷伝票"),
    ("scenario/04_handouts/HO-02_水質成分分析表.md", "HO-02 水質成分分析表"),
    ("scenario/04_handouts/HO-03_里宮の古文書.md", "HO-03 里宮の古文書「鎮火次第」"),
    ("scenario/04_handouts/HO-04_広域マップ.md", "HO-04 広域マップ"),
    ("scenario/04_handouts/HO-05_山田のスマホ.md", "HO-05 山田のスマホ"),
    ("scenario/04_handouts/HO-06_初夢カード.md", "HO-06 初夢カード"),
    ("scenario/04_handouts/HO-07_サウナ記録ノート.md", "HO-07 サウナ記録ノート"),
    ("scenario/04_handouts/HO-08_郷土資料館.md", "HO-08 郷土資料館の展示と図録"),
]


def md_files():
    return sorted(p for p in glob.glob(os.path.join(SCEN, "**", "*.md"), recursive=True))


def pl_files():
    out = []
    for g in PL_GLOBS:
        out += sorted(glob.glob(os.path.join(ROOT, g)))
    return out


def slug(h):
    h = re.sub(r"[`*_~\[\]]", "", h.strip().lower())
    kept = [c for c in h
            if c.isalnum() or c in " -_" or unicodedata.category(c).startswith("M")]
    return "".join(kept).strip().replace(" ", "-")


def anchors_of(path):
    text = io.open(path, encoding="utf-8").read()
    seen, out = {}, []
    for h in re.findall(r"^#{1,6}\s+(.*)$", text, re.M):
        s = slug(h)
        n = seen.get(s, 0)
        out.append(s if n == 0 else "%s-%d" % (s, n))
        seen[s] = n + 1
    return out


# ───────────────────────── 1. アンカーの自動修正 ─────────────────────────
def fix_anchors():
    files = md_files()
    anchors = {os.path.normpath(f): anchors_of(f) for f in files}
    fixed = 0
    for f in files:
        base = os.path.dirname(f)
        text = original = io.open(f, encoding="utf-8").read()

        def repl(m):
            nonlocal fixed
            target = m.group(1)
            if target.startswith(("http", "mailto")):
                return m.group(0)
            path, _, frag = target.partition("#")
            if not frag:
                return m.group(0)
            resolved = os.path.normpath(os.path.join(base, path)) if path else os.path.normpath(f)
            cands = anchors.get(resolved, [])
            if frag in cands:
                return m.group(0)
            flat = frag.replace("-", "")
            hit = [c for c in cands if c.replace("-", "") == flat]
            if len(hit) == 1:
                fixed += 1
                print("  %s: #%s -> #%s" % (os.path.relpath(f, ROOT), frag, hit[0]))
                return "](%s#%s)" % (path, hit[0])
            return m.group(0)

        text = re.sub(r"\]\(([^)]+)\)", repl, text)
        if text != original:
            io.open(f, "w", encoding="utf-8").write(text)
    print("アンカー自動修正: %d件" % fixed)


# ───────────────────────── 2. リンク検証 ─────────────────────────
def check_links():
    files = md_files()
    anchors = {os.path.normpath(f): anchors_of(f) for f in files}
    problems, total = [], 0

    for f in files:
        base = os.path.dirname(f)
        rel = os.path.relpath(f, ROOT)
        text = io.open(f, encoding="utf-8").read()
        for target in re.findall(r"\]\(([^)]+)\)", text):
            if target.startswith(("http", "mailto", "#!")):
                continue
            path, _, frag = target.partition("#")
            total += 1
            resolved = os.path.normpath(os.path.join(base, path)) if path else os.path.normpath(f)
            if path and not os.path.exists(resolved):
                problems.append("BAD PATH     %s -> %s" % (rel, target))
                continue
            if frag and resolved.endswith(".md") and frag not in anchors.get(resolved, []):
                problems.append("BAD ANCHOR   %s -> %s" % (rel, target))

    for f in files:
        text = io.open(f, encoding="utf-8").read()
        rel = os.path.relpath(f, ROOT)
        cyr = sorted({c for c in text if "Ѐ" <= c <= "ӿ"})
        if cyr:
            problems.append("CYRILLIC     %s -> %s" % (rel, "".join(cyr)))
        in_fence, prev = False, ""
        for i, ln in enumerate(text.split("\n"), 1):
            if ln.lstrip().startswith("```"):
                in_fence = not in_fence
                prev = ln
                continue
            if not in_fence:
                prev_is_row = prev.strip().startswith("|") and prev.rstrip().endswith("|")
                if prev_is_row and ln.strip() and not ln.strip().startswith("|"):
                    problems.append("TABLE BREAK  %s:%d （表セル内の改行）" % (rel, i))
            prev = ln

    for f in files:
        text = io.open(f, encoding="utf-8").read()
        rel = os.path.relpath(f, ROOT)
        hs = re.findall(r"^#{1,2}\s+(.*)$", text, re.M)
        dups = [h for h, c in collections.Counter(hs).items() if c > 1]
        if f.endswith("06_ending.md"):
            dups = [d for d in dups if d not in ("事後処理", "報酬")]
        for d in dups:
            problems.append("DUP HEADING  %s -> %s" % (rel, d))

    print("内部リンク %d本 / 問題 %d件" % (total, len(problems)))
    for p in problems:
        print("  " + p)
    return len(problems)


# ───────────────────────── 3. NGワード検査 ─────────────────────────
def check_ng_words():
    """PLが実際に目にするもの（dist/pl_view.md）に対して検査する。

    scenario/03_chapters/ の原本にはKP指示が同居しているので、原本を直接
    検査すると常に大量に引っかかる。pl_view.md は見出し・引用ブロック・
    【配布：...】だけを抜いたものなので、ここが本当の公開面になる。
    """
    path = os.path.join(META, "ng_words.txt")
    view = os.path.join(DIST, "pl_view.md")
    if not os.path.exists(path):
        print("NGワード検査: meta/ng_words.txt が無いのでスキップ")
        return 0
    if not os.path.exists(view):
        print("NGワード検査: dist/pl_view.md が無いのでスキップ")
        return 0
    words = [l.strip() for l in io.open(path, encoding="utf-8")
             if l.strip() and not l.lstrip().startswith("#")]
    allow_path = os.path.join(META, "ng_allowlist.txt")
    allow = []
    if os.path.exists(allow_path):
        allow = [l.strip() for l in io.open(allow_path, encoding="utf-8")
                 if l.strip() and not l.lstrip().startswith("#")]
    hits = []
    n_allowed = 0
    for i, ln in enumerate(io.open(view, encoding="utf-8"), 1):
        if any(a in ln for a in allow):
            n_allowed += sum(1 for w in words if w in ln)
            continue
        for w in words:
            if w in ln:
                hits.append((w, i, ln.strip()[:90]))
    print("NGワード検査: %d語 / dist/pl_view.md / 検出 %d件（許可リストで除外 %d件）"
          % (len(words), len(hits), n_allowed))
    for w, n in collections.Counter(h[0] for h in hits).most_common():
        print("  %-12s %3d件" % (w, n))
    for h in hits[:40]:
        print("    pl_view.md:%d  %s" % (h[1], h[2]))
    if len(hits) > 40:
        print("    …ほか %d件" % (len(hits) - 40))
    return len(hits)


# ───────────────────────── 4. dist/pl_view.md ─────────────────────────
def build_pl_view():
    """PLに見せてよい部分だけを抽出する。

    対象は 00_overview.md / 03_chapters/ / 04_handouts/。
    04_handouts/ と 00_overview.md はファイル丸ごとPL公開前提なので全文を入れる
    （00_overview.md を抽出にかけると、表で書かれたスペック・推奨技能・注意書きが
    まるごと落ちてPLに渡らなくなる）。
    03_chapters/ は、見出し・引用ブロック・【配布：...】だけを拾う。
    ただし KP用の情報表（`|` 行）と `- **得られる情報**：` 行は、
    【配布：...】を含んでいても行ごとは出さない（調査結果の先出しになるため）。

    さらに、**配下にPL向けの中身が一つも無い見出しは見出しごと落とす。**
    中身がKP情報だけの節は、見出しの文言そのものがネタバレになりうるため
    （`#### なぜ全部渡してよいのか（KPへ）` のような形で漏れていた）。
    """
    out = ["# サウナ富士 ── プレイヤー用ビュー", "",
           "> **これは生成物です。** 編集は `scenario/` 側で行ってください。", "",
           "KP専用の情報（真相・NPCデータ・専用ルール）は含まれていません。", "",
           "---", ""]
    dist_re = re.compile(r"\*\*【配布：[^】]+】\*\*")
    n_dropped = 0
    for f in pl_files():
        rel = os.path.relpath(f, ROOT)
        lines = io.open(f, encoding="utf-8").read().split("\n")
        out += ["", "<!-- %s -->" % rel, ""]
        relposix = rel.replace("\\", "/")
        if "/04_handouts/" in relposix or relposix == "scenario/00_overview.md":
            out += lines                      # ハンドアウト・概要は丸ごと公開
            continue

        # (1) 見出しごとのブロックに割る。本編のコードフェンスはKP用の図
        #     （進行管理フロー、作図の完成図など）なので中身から外す。
        blocks = [[0, None, []]]              # [見出しレベル, 見出し行, PL向けの行]
        in_fence = False
        for ln in lines:
            if ln.lstrip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            m = re.match(r"(#{1,6})\s", ln)
            if m:
                blocks.append([len(m.group(1)), ln, []])
                continue
            if ln.startswith(">"):
                blocks[-1][2].append(ln)
                continue
            hits = dist_re.findall(ln)
            if hits and not ln.lstrip().startswith("|"):
                # 配布トリガーは「単独行」と、シーン冒頭の規約である
                # `- **得られる情報**：` 行だけ。**行ごとではなく表記だけ**を出す。
                # 表セル（`|`）は配布指示と他シーンへの相互参照が混在していて
                # 区別できないため拾わない（拾うと 12/30 の章に
                # HO-01/HO-05 の配布マーカーが現れ、約束#11 が崩れる）。
                # → 配布する場所では必ず `- **得られる情報**：` 行に書くこと。
                blocks[-1][2].append("　".join(hits))

        # (2) 自分か子孫にPL向けの中身がある見出しだけを残す
        keep = [bool(b[2]) for b in blocks]
        for i in range(len(blocks) - 1, -1, -1):
            if keep[i]:
                continue
            lvl = blocks[i][0]
            for j in range(i + 1, len(blocks)):
                if blocks[j][0] <= lvl:
                    break
                if keep[j]:
                    keep[i] = True
                    break

        for i, (lvl, head, body) in enumerate(blocks):
            if head is None:
                out += body
                continue
            if not keep[i]:
                n_dropped += 1
                continue
            out.append(head)
            out += body
            out.append("")
    txt = "\n".join(out).rstrip("\n") + "\n"
    txt = re.sub(r"\n{3,}", "\n\n", txt)
    io.open(os.path.join(DIST, "pl_view.md"), "w", encoding="utf-8").write(txt)
    print("生成: dist/pl_view.md (%d行 / 中身がKP情報のみの見出しを %d 件除外)"
          % (txt.count("\n"), n_dropped))


def check_overview_kp_notes():
    """00_overview.md は丸ごとPL公開面なので ※KP情報 行があってはいけない。"""
    p = os.path.join(SCEN, "00_overview.md")
    bad = [(i, ln.strip()[:80])
           for i, ln in enumerate(io.open(p, encoding="utf-8"), 1)
           if ln.lstrip().startswith("※KP情報")]
    if bad:
        print("※KP情報 検査: scenario/00_overview.md に %d 件" % len(bad))
        for i, ln in bad:
            print("    00_overview.md:%d  %s" % (i, ln))
        print("  → 00_overview.md は丸ごとPLに渡る。01_kp_guide/ へ移すこと。")
    else:
        print("※KP情報 検査: scenario/00_overview.md / 検出 0件")
    return len(bad)


# ──────────────── 4-b. 再発防止チェック（警告止まり＋1件は失敗） ────────────────
def check_time_axis():
    """時刻の表の列見出しに、作中／卓上の軸が書かれているかを見る（警告止まり）。

    作中の時計と卓上の実時間は別の軸である。混ぜると進行が破綻する
    （過去に、作中の到達時刻に卓上の所要分を足してタイムリミットを取り違えた）。
    """
    hits = []
    sep = re.compile(r"^\s*\|[\s:|-]+\|\s*$")
    for f in md_files():
        rel = os.path.relpath(f, ROOT)
        lines = io.open(f, encoding="utf-8").read().split("\n")
        for i, ln in enumerate(lines, 1):
            if not ln.lstrip().startswith("|"):
                continue
            # 直後が区切り行の「見出し行」だけを見る（ラベルセルは対象外）
            if i >= len(lines) or not sep.match(lines[i]):
                continue
            cells = [c.strip().strip("*") for c in ln.strip().strip("|").split("|")]
            if not any(c in ("時刻", "所要") for c in cells):
                continue
            if "作中" in ln or "卓上" in ln:
                continue
            hits.append((rel, i, ln.strip()[:80]))
    print("時刻軸の検査: 軸の書かれていない列見出し %d 件" % len(hits))
    for rel, i, ln in hits:
        print("    %s:%d  %s" % (rel, i, ln))
    if hits:
        print("  → 「| 作中の時刻 | … | 卓上の所要 |」のように軸を書くこと。")
    return len(hits)


# 「数字＋単位」と「2桁以上の数字列（カンマ可）」を拾う
_UNITS = ("セット", "本", "回目", "回", "枚", "名", "人", "日", "分", "時間",
          "km", "m", "t", "束", "箱", "度", "℃", "円", "年", "月", "ページ")
_NUM_UNIT = re.compile(r"([0-9０-９][0-9０-９,，\.]*)\s*(?:%s)" % "|".join(_UNITS))
_NUM_LONG = re.compile(r"[0-9０-９][0-9０-９,，]{1,}")
_Z2H = {ord(c): ord(h) for c, h in zip("０１２３４５６７８９，", "0123456789,")}


def check_handout_sync():
    """04_handouts/ のコードフェンス内の数字が build_handouts.py にもあるか（警告止まり）。

    Markdown が SSOT だが、PNGテンプレートとは手で同期させている。
    数字のズレは卓で直接効くので、片方向（MD → build_handouts.py）だけ見る。
    文章の言い回しの差は検出しない。
    """
    tpl = os.path.join(ROOT, "scripts", "build_handouts.py")
    if not os.path.exists(tpl):
        return 0                      # PNGを作らないリポジトリでは静かにスキップ
    tpl_text = io.open(tpl, encoding="utf-8").read().translate(_Z2H)
    tpl_norm = tpl_text + "\n" + tpl_text.replace(",", "")
    hits = []
    for f in sorted(glob.glob(os.path.join(SCEN, "04_handouts", "HO-*.md"))):
        rel = os.path.relpath(f, ROOT)
        in_fence = False
        for i, ln in enumerate(io.open(f, encoding="utf-8"), 1):
            if ln.lstrip().startswith("```"):
                in_fence = not in_fence
                continue
            if not in_fence:
                continue
            toks = set(_NUM_UNIT.findall(ln)) | set(_NUM_LONG.findall(ln))
            for tok in toks:
                # 書式差（空白・全角）で誤検出しないよう数字だけで照合する
                norm = tok.strip().translate(_Z2H)
                if not norm:
                    continue
                plain = norm.replace(",", "")
                if norm in tpl_norm or plain in tpl_norm:
                    continue
                hits.append((rel, i, "%s（%s）" % (ln.strip()[:40], norm)))
    print("HO同期の検査: build_handouts.py に無い数字 %d 件" % len(hits))
    for rel, i, tok in hits[:30]:
        print("    %s:%d  %s" % (rel, i, tok))
    if len(hits) > 30:
        print("    …ほか %d 件" % (len(hits) - 30))
    if hits:
        print("  → Markdown が正。テンプレート側を直して build_handouts.py を再実行すること。")
    return len(hits)


_HO_MARKS = ("★", "↑", "←", "（KP")
_HO_HINT = re.compile(r"＝.*ヒント")


def check_handout_kp_notes():
    """04_handouts/ は丸ごとPL公開。KP注記の混入を見る。

    ※KP情報 は**失敗**。コードフェンス内の答えを指す印は**警告**。
    """
    bad, warn = [], []
    for f in sorted(glob.glob(os.path.join(SCEN, "04_handouts", "*.md"))):
        rel = os.path.relpath(f, ROOT)
        in_fence = False
        for i, ln in enumerate(io.open(f, encoding="utf-8"), 1):
            if ln.lstrip().startswith("```"):
                in_fence = not in_fence
                continue
            if ln.lstrip().startswith("※KP情報"):
                bad.append((rel, i, ln.strip()[:80]))
                continue
            if in_fence and (any(m in ln for m in _HO_MARKS) or _HO_HINT.search(ln)):
                warn.append((rel, i, ln.strip()[:80]))
    print("HO注記の検査: ※KP情報 %d 件 / 答えを指す印 %d 件" % (len(bad), len(warn)))
    for rel, i, ln in bad:
        print("    [失敗] %s:%d  %s" % (rel, i, ln))
    for rel, i, ln in warn[:20]:
        print("    [警告] %s:%d  %s" % (rel, i, ln))
    if len(warn) > 20:
        print("    …ほか %d 件" % (len(warn) - 20))
    if bad:
        print("  → 04_handouts/ は丸ごとPLに渡る。運用メモは 01_kp_guide/ へ移すこと。")
    return len(bad)


# ───────────────────────── 5. dist/fulltext.md ─────────────────────────
def build_fulltext():
    known = {p for p, _ in ORDER}
    actual = {os.path.relpath(p, ROOT).replace("\\", "/") for p in md_files()}
    missing = sorted(actual - known)
    if missing:
        print("WARNING: ORDER に未登録のページがあります -> %s" % ", ".join(missing))
    parts = ["# サウナ富士 ── 全文（生成物）", "",
             "> `scripts/build.py` が生成しています。**直接編集しないでください。**", ""]
    for rel, title in ORDER:
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            print("WARNING: ORDER のページが見つかりません -> %s" % rel)
            continue
        parts += ["", "---", "", "# ■ %s" % title, "", "`%s`" % rel, ""]
        parts.append(io.open(p, encoding="utf-8").read().rstrip("\n"))
    txt = "\n".join(parts).rstrip("\n") + "\n"
    io.open(os.path.join(DIST, "fulltext.md"), "w", encoding="utf-8").write(txt)
    print("生成: dist/fulltext.md (%d ページ / %d行)" % (len(ORDER), txt.count("\n")))


# ───────────────────────── 6. 読み上げ台本 ─────────────────────────
def build_reading_script():
    p = os.path.join(ROOT, "scripts", "build_reading_script.py")
    if not os.path.exists(p):
        print("読み上げ台本: スクリプトが無いのでスキップ")
        return 0
    r = subprocess.run([sys.executable, p], cwd=ROOT)
    return r.returncode


def main():
    os.makedirs(DIST, exist_ok=True)
    print("[1/6] アンカーの自動修正")
    fix_anchors()
    print("\n[2/6] リンク検証")
    n_link = check_links()
    print("\n[3/6] dist/pl_view.md")
    build_pl_view()
    print("\n[4/6] 検査")
    n_ng = check_ng_words()
    n_kp = check_overview_kp_notes()
    n_ho_kp = check_handout_kp_notes()
    n_axis = check_time_axis()
    n_sync = check_handout_sync()
    print("\n[5/6] dist/fulltext.md")
    build_fulltext()
    print("\n[6/6] dist/reading_script.md")
    build_reading_script()
    print("\n完了")
    if n_link:
        print("※ リンクに %d 件の問題があります。直してから再実行してください。" % n_link)
        return 1
    if n_ng:
        print("※ NGワードが %d 件あります。正当な出現なら meta/ng_words.txt から外してください。" % n_ng)
    if n_kp:
        print("※ 00_overview.md に ※KP情報 が %d 件あります。直してから再実行してください。" % n_kp)
        return 1
    if n_ho_kp:
        print("※ 04_handouts/ に ※KP情報 が %d 件あります。直してから再実行してください。" % n_ho_kp)
        return 1
    if n_axis or n_sync:
        print("※ 警告：時刻軸 %d 件 / HO同期 %d 件（ビルドは通っています）" % (n_axis, n_sync))
    return 0


if __name__ == "__main__":
    sys.exit(main())
