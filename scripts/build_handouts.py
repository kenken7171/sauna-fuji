#!/usr/bin/env python3
"""配布用ハンドアウトPNGを生成する。

HTML/CSS を組み立て、ヘッドレスChromeで2倍解像度のPNGにレンダリングする。
出力先: scenario/assets/handouts/（HO-04 のみ scenario/assets/maps/）

内容は handouts.md から手で写したもの。**handouts.md を編集したらこの中も直すこと。**
"""
import io
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "scenario", "assets", "handouts")
OUT_MAPS = os.path.join(ROOT, "scenario", "assets", "maps")
TMP = os.path.join(ROOT, "scripts", "handout_templates")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

MINCHO = '"Hiragino Mincho ProN","Yu Mincho",serif'
GOTHIC = '"Hiragino Kaku Gothic ProN","Hiragino Sans",sans-serif'

BASE = """<!doctype html><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:%(w)spx;height:%(h)spx;overflow:hidden}
body{font-family:%(font)s;-webkit-font-smoothing:antialiased}
%(css)s
</style>%(body)s"""


def page(name, w, h, css, body, font=GOTHIC):
    html = BASE % {"w": w, "h": h, "css": css, "body": body, "font": font}
    src = os.path.join(TMP, name + ".html")
    io.open(src, "w", encoding="utf-8").write(html)
    return name, src, w, h


def shoot(name, src, w, h, scale=2):
    dst = os.path.join(OUT_MAPS if name.startswith("HO-04") else OUT, name + ".png")
    subprocess.run([
        CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-sandbox",
        "--force-device-scale-factor=%d" % scale,
        "--window-size=%d,%d" % (w, h),
        "--screenshot=" + dst,
        "file://" + src,
    ], capture_output=True)
    if not os.path.exists(dst):
        print("  FAILED:", name); return None
    import struct
    d = open(dst, "rb").read(33)
    pw, ph = struct.unpack(">II", d[16:24])
    print("  %-44s %5dx%-5d %6.0f KB" % (name + ".png", pw, ph, os.path.getsize(dst) / 1024))
    return dst


# ════════════════════════ HO-01 出荷伝票 ════════════════════════
def ho01():
    css = """
body{background:#9aa39a;padding:34px}
.sheet{background:#fdfbf2;border:1px solid #b9b3a0;padding:30px 34px;
  box-shadow:0 2px 10px rgba(0,0,0,.25);position:relative}
.sheet+.sheet{margin-top:26px}
.perf{position:absolute;left:0;right:0;height:0;border-top:2px dashed #c9c2ad}
h1{font-size:25px;letter-spacing:10px;text-align:center;padding:9px 0;
  border-top:3px double #333;border-bottom:3px double #333;margin-bottom:4px}
.no{text-align:right;font-size:14px;color:#444;margin:7px 0 15px}
.row{display:flex;gap:16px;margin-bottom:13px}
.box{border:1px solid #9b9484;padding:9px 12px;flex:1}
.lbl{font-size:11px;color:#6d6758;letter-spacing:2px;margin-bottom:5px}
.v{font-size:16px;line-height:1.65}
.v b{font-size:17px}
.hi{background:linear-gradient(transparent 62%,#ffe9a8 62%);font-weight:700}
table{width:100%;border-collapse:collapse;font-size:14px;margin:4px 0 13px}
th,td{border:1px solid #9b9484;padding:6px 9px}
th{background:#eeeade;font-size:12px;letter-spacing:1px}
td.r{text-align:right}
.sub{font-size:12px;color:#55503f;margin:2px 0 10px;line-height:1.85}
.stamp{position:absolute;right:52px;bottom:108px;width:104px;height:104px;
  border:3px solid #b03a2e;border-radius:50%;color:#b03a2e;
  display:flex;align-items:center;justify-content:center;flex-direction:column;
  transform:rotate(-13deg);opacity:.62;font-size:13px;line-height:1.35;letter-spacing:2px}
.note{border:1px dashed #9b9484;padding:9px 12px;font-size:13px;color:#3a3630;line-height:1.8}
.tag{display:inline-block;font-size:11px;background:#333;color:#fff;padding:2px 9px;letter-spacing:2px}
"""
    body = """
<div class="sheet">
  <div class="stamp"><div>霊峰物産</div><div>第二製薪</div><div>センター</div></div>
  <h1>出　荷　伝　票</h1>
  <div class="no">No. 2026-12-1148</div>

  <div class="row">
    <div class="box"><div class="lbl">出 荷 元</div>
      <div class="v"><b>株式会社 霊峰物産　第二製薪センター</b><br>
      静岡県富士市 <span class="hi">炭焼平</span> ████-█<br>
      TEL 0545-██-████　担当：オオミヤ</div></div>
    <div class="box" style="flex:0 0 190px"><div class="lbl">出 荷 日</div>
      <div class="v"><b>2026年12月26日</b></div>
      <div class="lbl" style="margin-top:11px">便　種</div>
      <div class="v">チャーター便</div></div>
  </div>

  <table>
    <tr><th style="width:56%">品　　名</th><th style="width:22%">数　量</th><th>単位</th></tr>
    <tr><td>富嶽プレミアム薪（樹海産・特級）</td><td class="r">1,200</td><td>束</td></tr>
    <tr><td>樹海ヴィヒタ（白樺・生乾）</td><td class="r">80</td><td>箱</td></tr>
  </table>

  <div class="lbl">出 荷 先 （抜 粋）</div>
  <table>
    <tr><td><span class="hi">湖畔コテージ サウナ富士</span>（本件）</td><td class="r">薪 40束 / ヴィヒタ 2箱</td></tr>
    <tr><td>███市ふるさと納税　返礼品用</td><td class="r">薪 400束</td></tr>
    <tr><td>サウナ ███（東京都）</td><td class="r">薪 120束</td></tr>
    <tr><td>███温浴ランド（大阪府）</td><td class="r">薪 150束</td></tr>
    <tr><td>███スパ（福岡県）</td><td class="r">薪 100束</td></tr>
    <tr><td>個人宛（通販）</td><td class="r">薪 390束 / ヴィヒタ 78箱</td></tr>
    <tr><td colspan="2" style="font-size:12px;color:#6d6758">［以下、別紙］</td></tr>
  </table>

  <div class="lbl">★ 年間出荷実績（社内控）</div>
  <table>
    <tr><td style="width:56%">2024年度</td><td class="r">128</td><td>t</td></tr>
    <tr><td>2025年度</td><td class="r">461</td><td>t</td></tr>
    <tr><td style="background:#fff7e0"><b>2026年度</b></td>
        <td class="r" style="background:#fff7e0"><b>1,840</b></td>
        <td style="background:#fff7e0">t</td></tr>
  </table>
  <div class="sub">　　　　　　　　　　　　　　　　　　　　　　← 前年比 約4倍</div>

  <div class="note">備考：「<b>初荷は元日着にて手配のこと</b>（社長指示）」</div>
</div>

<div class="sheet">
  <div class="perf" style="top:-14px"></div>
  <div style="display:flex;justify-content:space-between;align-items:flex-end;
       border-bottom:2px solid #333;padding-bottom:7px;margin-bottom:13px">
    <div style="font-size:19px;letter-spacing:5px">宅配便　送り状（控）</div>
    <div class="tag">お客様控</div>
  </div>
  <div class="row">
    <div class="box"><div class="lbl">お 届 け 先</div>
      <div class="v">███大学 ███寮 302<br><b style="font-size:21px">山 田　様</b></div></div>
    <div class="box"><div class="lbl">ご 依 頼 主</div>
      <div class="v">株式会社 霊峰物産　通販事業部<br>
      静岡県富士市 <span class="hi">炭焼平</span> ████-█</div></div>
  </div>
  <div class="row" style="margin-bottom:0">
    <div class="box" style="flex:2"><div class="lbl">品　名</div>
      <div class="v">樹海ヴィヒタ　1箱</div></div>
    <div class="box"><div class="lbl">備　考</div>
      <div class="v" style="font-size:14px">定期便（26回目）</div></div>
  </div>
</div>
"""
    return page("HO-01_出荷伝票", 940, 1330, css, body)


# ════════════════════════ HO-02 水質成分分析表 ════════════════════════
def ho02():
    css = """
body{background:#8e9aa0;padding:34px;display:flex;gap:24px}
.sheet{background:#fcfcf8;border:1px solid #adb3ad;padding:28px 32px;flex:1;
  box-shadow:0 2px 10px rgba(0,0,0,.25);position:relative}
h1{font-size:23px;letter-spacing:8px;text-align:center;padding:8px 0;
  border-top:3px double #2d3b43;border-bottom:3px double #2d3b43;color:#1d2a31}
.meta{font-size:13.5px;line-height:2.05;margin:15px 0 16px}
.meta b{font-size:15px}
.hi{background:linear-gradient(transparent 62%,#ffe9a8 62%);font-weight:700}
table{width:100%;border-collapse:collapse;font-size:13.5px}
th,td{border:1px solid #9aa0a0;padding:6px 9px}
th{background:#e7edee;font-size:12px;letter-spacing:1px}
td.r{text-align:right;font-variant-numeric:tabular-nums}
.bad{color:#a8311f;font-weight:700}
.sec{font-size:12px;color:#5b6468;letter-spacing:2px;margin:16px 0 6px}
.strike{position:relative;color:#777}
.strike::after{content:"";position:absolute;left:-3px;right:-3px;top:44%;
  border-top:2px solid #b03a2e;transform:rotate(-2deg)}
.hand{font-family:"Hiragino Kaku Gothic ProN",sans-serif;color:#b03a2e;
  transform:rotate(-3.5deg);display:inline-block;font-weight:700}
.memo{border:1px dashed #9aa0a0;padding:10px 12px;margin-top:13px;
  font-size:13px;line-height:2;color:#2a2f31}
.memo .hand{font-size:15px;transform:rotate(-1.6deg)}
.bottle{background:#f4faff;border:1px solid #b9cfdd;border-radius:14px;
  padding:0;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,.2)}
.blabel{background:linear-gradient(180deg,#1c6fa8,#2f90cf);color:#fff;
  text-align:center;padding:22px 14px}
.blabel .mt{font-size:12px;letter-spacing:5px;opacity:.9}
.blabel .nm{font-size:38px;letter-spacing:9px;margin:9px 0 7px;font-weight:700}
.blabel .sub{font-size:12.5px;letter-spacing:2px;opacity:.95}
.binfo{padding:17px 18px;font-size:12.5px;line-height:2.1;color:#1d2a31}
.fuji{font-size:46px;text-align:center;color:#fff;opacity:.9;line-height:1}
.cap{font-size:11px;color:#4a5458;letter-spacing:2px;margin-bottom:7px}
"""
    body = """
<div class="sheet">
  <h1>水 質 成 分 分 析 表</h1>
  <div class="meta">
    採水地　<b>富士伏流水　第三源泉</b><br>
    　　　　山梨県南都留郡忍野村 <span class="hi">清水ヶ窪</span> ████<br>
    採水・製造　株式会社 霊峰物産　忍野ボトリング工場<br>
    分析日　2026年11月
  </div>

  <table>
    <tr><th style="width:38%">項　目</th><th style="width:30%">測定値</th><th>一般的な富士伏流水</th></tr>
    <tr><td>カルシウム</td><td class="r">6.8 mg/L</td><td class="r">6〜8</td></tr>
    <tr><td>マグネシウム</td><td class="r">2.9 mg/L</td><td class="r">2〜4</td></tr>
    <tr><td>バナジウム</td><td class="r bad">310 μg/L</td><td class="r">50〜130　<span class="bad">← 2.4倍</span></td></tr>
    <tr><td>鉄</td><td class="r bad">4.2 mg/L</td><td class="r">0.01以下　<span class="bad">← 400倍</span></td></tr>
    <tr><td>硫化物</td><td class="r bad">1.8 mg/L</td><td class="r">検出されず</td></tr>
    <tr><td><b>未同定有機成分</b></td>
        <td class="r"><span class="strike">0.4 ％</span>　<span class="hand">1.9</span></td>
        <td class="r">—</td></tr>
    <tr><td>水温（源泉）</td><td class="r">38.4 ℃</td><td class="r">※冷鉱泉として処理</td></tr>
  </table>

  <div class="sec">備　考</div>
  <div class="memo">
    <span class="hand">「原液のまま供する施設は当面ここのみ。経過を記録のこと」</span><br>
    <span class="hand" style="transform:rotate(-2.4deg)">「隣棟 ─ 全開で可。良好」</span>
  </div>
</div>

<div class="sheet" style="flex:0 0 310px;background:#f7f8f6">
  <div class="cap">機械室の業務用ボトル</div>
  <div class="bottle">
    <div class="blabel">
      <div class="fuji">🗻</div>
      <div class="mt">富 士 伏 流 水</div>
      <div class="nm">富嶽の水</div>
      <div class="sub">─ 富士の恵み、そのままに ─</div>
    </div>
    <div class="binfo">
      名称：ナチュラル<br>　　　ミネラルウォーター<br>
      採水地：山梨県南都留郡忍野村<br>
      　　　　<span class="hi">清水ヶ窪</span><br>
      販売者：株式会社 霊峰物産<br>
      <span style="font-size:11px;color:#5b6468">※業務用（原液供給）</span>
    </div>
  </div>
  <div class="cap" style="margin-top:22px">機械室の配管表示</div>
  <table style="font-size:12.5px">
    <tr><th>系統</th><th>バルブ</th></tr>
    <tr><td>本棟 水風呂</td><td>通常</td></tr>
    <tr><td><b>隣棟 水風呂</b></td><td class="bad"><b>全開</b></td></tr>
  </table>
  <div class="memo" style="margin-top:16px;font-size:12.5px">
    ポンプは<b>止まっている</b>。<br>
    それでもタンクの水は、<br>ゆっくり回っている。
  </div>
</div>
"""
    return page("HO-02_水質成分分析表", 1120, 800, css, body)


WASHI = """
body{background:#6d6453;padding:30px}
.paper{background:#e6dabb;position:relative;height:100%;padding:34px 40px;
  box-shadow:0 3px 14px rgba(0,0,0,.4);overflow:hidden}
.paper::before{content:"";position:absolute;inset:0;pointer-events:none;
  background:
    repeating-linear-gradient(90deg,rgba(120,100,70,.05) 0 1px,transparent 1px 3px),
    repeating-linear-gradient(0deg,rgba(120,100,70,.035) 0 1px,transparent 1px 5px),
    radial-gradient(ellipse at 50% 42%,rgba(0,0,0,0) 58%,rgba(74,58,30,.20) 100%)}
.mushi{position:absolute;border-radius:50%;
  background:radial-gradient(circle,#4a3a22 0%,#6b5736 62%,rgba(184,164,124,.5) 100%)}
.frame{position:absolute;inset:22px;border:2.2px solid #2a2118;opacity:.72}
.frame2{position:absolute;inset:31px;border:1px solid #6a5a42;opacity:.5}
"""


# ════════════════════════ HO-03 古文書 本文 ════════════════════════
def ho03_text():
    css = WASHI + """
.cols{position:absolute;inset:50px 58px;writing-mode:vertical-rl;
  font-family:%s;color:#2a2118;font-size:20px;line-height:1.95;
  letter-spacing:.11em;text-align:start}
.cols p{margin-left:6px}
.t{font-size:31px;letter-spacing:.3em;margin-left:26px;font-weight:600}
.key{font-weight:700;background:linear-gradient(90deg,rgba(255,228,150,.55),rgba(255,228,150,.55))}
.sm{font-size:16px;color:#5d4f3a}
.ind{margin-top:1.6em}
.mark{color:#8a3524;font-weight:700}
""" % MINCHO
    cols = [
      '<p class="t">鎮　火　次　第</p>',
      '<p>一、宝永四年十一月廿三日、山鳴る。<br>　　十二月八日に至りて止む。灰は江戸にも及べり。</p>',
      '<p>一、古来、この山の地相、三方の座を以て釣り合ふと申す。</p>',
      '<p class="sm">　　火の座　南に在り。地より火を起こす処。<br>'
      '　　水の座　東北に在り。地より水を出す処。<br>'
      '　　霊の座　西北に在り。山の骨の露るる処。</p>',
      '<p><span class="mark">★</span>一、三方の座、互いに引き合ひて釣り合ふ。<br>'
      '　　<span class="key">その釣り合ひの要こそ、この山の頂なり。</span><br>'
      '　　頂は三方の座の真中に在りて、三方を押さゆ。</p>',
      '<p><span class="mark">★</span>一、要の在処、左の如くして定まる。<br>'
      '　　二つの座を結び、その真中を取る。<br>'
      '　　真中より、向かひの座へ至る道を三つに分かつ。<br>'
      '　　真中より一つめの処、これ要なり。</p>',
      '<p>　　すなはち <span class="key">真中より要へ 一、要より向かひの座へ 二。</span><br>'
      '　　この割を違へては釣り合はず。</p>',
      '<p>一、山鳴りの前後、三方の座にて<br>'
      '　　火を焚き、水を汲み、社に籠る者ありしと伝ふ。<br>'
      '　　<span class="sm">何者なるかは知れず。問ふ者もなし。</span></p>',
      '<p>一、三方の釣り合ひ崩るれば、要の押さへも緩む。<br>'
      '　　山鳴りはこれによると、里の者は申し伝ふ。</p>',
      '<p><span class="mark">◆</span>一、この釣り合ひ、駿河甲斐の十里ばかりに及びしに過ぎず。<br>'
      '　　ゆえに山鳴りに止まれり。<br>'
      '　　<span class="key">もし国中に及ばば、山鳴りに止まらずと申す。</span></p>',
      '<p>一、初夢の縁起、一に富士、二に鷹、三に茄子と申すは<br>'
      '　　世のならひなれど、この地にては忌む。</p>',
      '<p class="sm">　富士　器なり。国中の念、悉くこの山に集まる。<br>'
      '　鷹　　使ひなり。高きを巡りて念を導く。導くものは逆にも導く。<br>'
      '　茄子　捧げものなり。熟したるを選び、火を納めて土に返す。<br>'
      '　　　　熟さぬものを選ぶべからず。</p>',
      '<p>　　この順に唱ふれば釣り合ひ崩れ、<br>　　<span class="key">戻しには、器を下ろし水を注ぐべしと申す。</span></p>',
      '<p><span class="mark">★</span>一、霊の座、山の向かうに在り。里の宮は仮の宿なり。<br>'
      '　　<span class="key">その在処、図にすべからず。書にすべからず。</span><br>'
      '　　知る者、三人を超えてはならぬ。</p>',
      '<p>一、向後のため、霊の座を禁足と為す。<br>'
      '　　注連を張り、岩面の文字の上に鎮めの字を重ね書く。</p>',
      '<p>一、<span class="key">戻しの次第、二つのみ。</span><br>'
      '　　<span class="key">先に器を壇より下ろせ。</span>乗りたるままにては火鎮まらず。<br>'
      '　　<span class="key">後に清き水を岩面に注げ。</span>これにて止む。</p>',
      '<p>一、清き水とは、雪水にても湧水にても可なり。<br>'
      '　　<span class="sm">山より出づる水を用ふべからず。これ火の側の水なり。</span></p>',
    ]
    body = """<div class="paper">
  <div class="frame"></div><div class="frame2"></div>
  <div class="mushi" style="left:78px;top:250px;width:15px;height:11px;transform:rotate(-18deg)"></div>
  <div class="mushi" style="left:88px;top:264px;width:7px;height:6px"></div>
  <div class="mushi" style="right:120px;bottom:180px;width:18px;height:12px;transform:rotate(22deg)"></div>
  <div class="mushi" style="right:106px;bottom:164px;width:8px;height:6px"></div>
  <div class="mushi" style="left:48%;top:86px;width:9px;height:7px;transform:rotate(-30deg)"></div>
  <div class="cols">@@COLS@@</div>
</div>""".replace("@@COLS@@", "".join(cols))
    return page("HO-03_古文書_鎮火次第", 2180, 900, css, body, MINCHO)


# ════════════════════════ HO-05 山田のスマホ ════════════════════════
def ho05():
    css = """
body{background:#2b2f36;padding:34px;display:flex;gap:30px;align-items:flex-start}
.phone{width:430px;background:#111;border-radius:40px;padding:13px;
  box-shadow:0 6px 24px rgba(0,0,0,.55)}
.scr{background:#fff;border-radius:29px;overflow:hidden;height:1270px;display:flex;flex-direction:column}
.bar{display:flex;justify-content:space-between;padding:12px 22px 6px;font-size:13px;color:#222}
.tt{padding:4px 22px 10px;font-size:26px;font-weight:700;color:#1a1a1a}
.sub{padding:0 22px 12px;font-size:13px;color:#8a8a8e;border-bottom:1px solid #e4e4e8}
.notes{flex:1;overflow:hidden;padding:4px 0}
.n{padding:11px 22px;border-bottom:1px solid #eee}
.n .d{font-size:12.5px;color:#8a8a8e;margin-bottom:3px}
.n .x{font-size:15.5px;color:#1a1a1a;line-height:1.62;white-space:pre-line}
.n.last .x{color:#444}
.cut{color:#b00;font-size:12px;padding:7px 22px}
.map{background:#e8ede6;flex:1;position:relative}
.mtop{background:#fff;padding:11px 18px;display:flex;gap:10px;align-items:center;border-bottom:1px solid #ddd}
.srch{flex:1;background:#eef0f2;border-radius:10px;padding:8px 12px;font-size:14px;color:#555}
.pin{position:absolute;transform:translate(-50%,-100%);text-align:center}
.pin .dot{width:19px;height:19px;border-radius:50% 50% 50% 0;background:#d9453d;
  transform:rotate(-45deg);margin:0 auto;box-shadow:0 2px 4px rgba(0,0,0,.3)}
.pin .lb{font-size:12.5px;background:#fff;border-radius:6px;padding:3px 7px;margin-top:5px;
  box-shadow:0 1px 3px rgba(0,0,0,.25);white-space:nowrap}
.mid{position:absolute;transform:translate(-50%,-50%);text-align:center}
.mid .dot{width:13px;height:13px;border-radius:50%;background:#1f6fd0;border:3px solid #fff;
  box-shadow:0 1px 4px rgba(0,0,0,.35);margin:0 auto}
.mid .lb{font-size:12px;background:#fff;border-radius:6px;padding:3px 7px;margin-top:4px;
  box-shadow:0 1px 3px rgba(0,0,0,.25);white-space:nowrap}
.line{position:absolute;height:3px;background:#1f6fd0;opacity:.85;transform-origin:0 50%}
.fuji{position:absolute;left:50%;top:330px;transform:translateX(-50%);
  width:0;height:0;border-left:86px solid transparent;border-right:86px solid transparent;
  border-bottom:72px solid #cfd8cc}
.mlabel{position:absolute;font-size:12px;color:#6b7268}
.hist{background:#fff;padding:13px 18px;border-top:1px solid #ddd}
.hist .h{font-size:12px;color:#8a8a8e;margin-bottom:7px}
.hist .i{font-size:15px;color:#1a1a1a;padding:5px 0;display:flex;gap:9px;align-items:center}
.cap{color:#c9ced6;font-size:14px;letter-spacing:3px;margin-bottom:11px}
"""
    notes = [
      ("12/30 22:40", "着いた 薪の匂いやばい\nみんな連れてこれてよかった"),
      ("12/30 23:51", "6セット\nやっぱりここの配置が最高なんだよ\nサウナ 水風呂 外気浴 きれいに三角\n真ん中に座ると全部が釣り合う"),
      ("12/31 11:02", "山見えない でも方向はわかる\nなんでわかるんだろ"),
      ("12/31 19:40", "ヴィヒタ解禁した\nみんなにも使わせた 絶対わかってくれる"),
      ("12/31 21:44", "薪ぜんぶ使っていいって\n今日は本気出す\n12分計 さっきから逆に回ってる 壊れてる？"),
      ("1/1 02:50", "ゆめ\nなすび\nぜんぶおなじゆめ"),
      ("1/1 03:55", "伝票の住所 と 水のラベルの住所\nどっちも富士山ごしに正反対じゃん\nおもしろ"),
      ("1/1 04:11", "火と 水と\nあとひとつ どこ\nさんかくにならないと ととのわない"),
    ]
    ns = "".join('<div class="n"><div class="d">%s</div><div class="x">%s</div></div>' % (d, x)
                 for d, x in notes)
    body = """
<div>
  <div class="cap">メ モ ア プ リ</div>
  <div class="phone"><div class="scr">
    <div class="bar"><span>4:21</span><span>圏外　🔋12%</span></div>
    <div class="tt">メモ</div>
    <div class="sub">8件</div>
    <div class="notes">@@NOTES@@
      <div class="n last"><div class="d">1/1 04:2</div><div class="x">　</div></div>
      <div class="cut">※ 書きかけで切れている</div>
    </div>
  </div></div>
</div>

<div>
  <div class="cap">地 図 ア プ リ</div>
  <div class="phone"><div class="scr">
    <div class="bar"><span>4:21</span><span>圏外　🔋12%</span></div>
    <div class="mtop"><div class="srch">🔍　炭焼平　由来</div></div>
    <div class="map">
      <div class="fuji"></div>
      <div class="mlabel" style="left:50%;top:412px;transform:translateX(-50%)">富士山</div>
      <div class="mlabel" style="left:24px;top:16px">鳴沢村</div>
      <div class="mlabel" style="right:24px;top:16px">忍野村</div>
      <div class="mlabel" style="left:24px;bottom:22px">富士宮市</div>
      <div class="mlabel" style="right:30px;bottom:22px">富士市</div>

      <div class="line" style="left:190px;top:660px;width:392px;transform:rotate(-75.8deg)"></div>

      <div class="pin" style="left:190px;top:660px">
        <div class="dot"></div><div class="lb">薪</div></div>
      <div class="pin" style="left:286px;top:280px">
        <div class="dot"></div><div class="lb">水</div></div>
      <div class="mid" style="left:238px;top:470px">
        <div class="dot"></div><div class="lb">ここ なにもない</div></div>
    </div>
    <div class="hist">
      <div class="h">最近の検索</div>
      <div class="i">🕘　炭焼平　由来</div>
      <div class="i">🕘　清水ヶ窪</div>
      <div class="i">🕘　富士市 炭焼平 送り状</div>
    </div>
  </div></div>
</div>
""".replace("@@NOTES@@", ns)
    return page("HO-05_山田のスマホ", 1000, 1390, css, body)


# ════════════════════════ HO-03 挿図（SVG → PNG） ════════════════════════
def ho03_fig():
    svg = os.path.join(ROOT, "scenario", "assets", "handouts", "ho03_illustration.svg")
    css = "body{margin:0;background:#e3d6b4}img{display:block;width:760px;height:980px}"
    body = '<img src="file://%s">' % svg
    return page("HO-03_古文書_挿図", 760, 980, css, body)


# ════════════════════════ HO-06 初夢カード ════════════════════════
def ho06():
    css = """
body{background:#0d0b0a;padding:28px}
.card{height:100%;background:
   radial-gradient(ellipse at 50% 18%,#2a2119 0%,#15110d 52%,#0a0806 100%);
   border:1px solid #6b5a3a;position:relative;overflow:hidden;
   box-shadow:0 0 0 7px #0d0b0a,0 0 0 8px #4a3d26,0 6px 26px rgba(0,0,0,.8)}
.card::after{content:"";position:absolute;inset:0;pointer-events:none;
   background:repeating-linear-gradient(0deg,rgba(255,235,190,.028) 0 1px,transparent 1px 4px)}
.in{position:absolute;inset:34px;display:flex;flex-direction:column;
   font-family:@@F@@;color:#e9dcc0;text-align:center}
.head{font-size:15px;letter-spacing:11px;color:#9a8a68;margin-bottom:4px}
.ttl{font-size:46px;letter-spacing:13px;margin:12px 0 6px;
   color:#f0e4c8;text-shadow:0 0 22px rgba(255,190,110,.3)}
.rule{height:1px;background:linear-gradient(90deg,transparent,#7c6a46,transparent);margin:16px 0 8px}
.blk{flex:1;display:flex;flex-direction:column;justify-content:center;gap:17px}
.item{display:flex;align-items:flex-start;gap:16px;text-align:left;padding:0 10px}
.num{flex:0 0 112px;font-size:26px;letter-spacing:3px;color:#c9a35e;padding-top:3px}
.txt{flex:1;font-size:19.5px;line-height:1.86;color:#ded0b4}
.txt .b{color:#f3dfae;font-weight:700}
.foot{border-top:1px solid #4a3d26;padding-top:17px;font-size:19px;line-height:1.95;color:#cbbd9f}
.foot .hot{color:#e8a05a;font-weight:700;text-shadow:0 0 16px rgba(232,120,40,.45)}
.ember{position:absolute;border-radius:50%;filter:blur(1px)}
""".replace("@@F@@", MINCHO)
    body = """<div class="card">
  <div class="ember" style="left:17%;top:63%;width:5px;height:5px;background:#e07a28;opacity:.6"></div>
  <div class="ember" style="left:79%;top:40%;width:4px;height:4px;background:#f0953c;opacity:.5"></div>
  <div class="ember" style="left:63%;top:77%;width:6px;height:6px;background:#c85f1c;opacity:.45"></div>
  <div class="in">
    <div class="head">初　夢</div>
    <div class="ttl">一富士二鷹三茄子</div>
    <div class="rule"></div>
    <div class="blk">
      <div class="item"><div class="num">一　富士</div>
        <div class="txt">畑に立っている。<br><span class="b">近すぎる山。</span>稜線が呼吸している。</div></div>
      <div class="item"><div class="num">二　鷹</div>
        <div class="txt">二羽。山を背に旋回している。<br><span class="b">一度も羽ばたかない。</span></div></div>
      <div class="item"><div class="num">三　茄子</div>
        <div class="txt">畝いっぱいの実り。<br><span class="b">内側が赤い。</span><br>
        ぱん、と爆ぜた。<span class="b">中身は無かった。</span></div></div>
    </div>
    <div class="rule"></div>
    <div class="foot">
      足に根が生えている。<br>
      <span class="hot">胸の中が、熱い。</span>
    </div>
  </div>
</div>"""
    return page("HO-06_初夢カード", 720, 900, css, body, MINCHO)


# ════════════════════════ HO-07 サウナ記録ノート ════════════════════════
def ho07():
    css = """
body{background:#5c5a52;padding:30px;display:flex;gap:0}
.pg{background:#fbfaf4;flex:1;padding:36px 40px;position:relative;
  background-image:
    linear-gradient(90deg,rgba(120,160,190,.22) 1px,transparent 1px),
    linear-gradient(0deg,rgba(120,160,190,.22) 1px,transparent 1px);
  background-size:22px 22px}
.pg.l{box-shadow:inset -22px 0 26px -22px rgba(0,0,0,.45);border-right:1px solid #ded9c9}
.pg.r{box-shadow:inset 22px 0 26px -22px rgba(0,0,0,.45)}
.hole{position:absolute;left:9px;width:14px;height:14px;border-radius:50%;
  background:#5c5a52;box-shadow:inset 0 1px 2px rgba(0,0,0,.5)}
.hand{font-family:@@F@@;color:#1e3a6b;letter-spacing:.02em}
.d{font-size:25px;font-weight:600;margin:0 0 7px;transform:rotate(-.5deg)}
.l1{font-size:19.5px;line-height:1.95;margin-left:26px;transform:rotate(-.25deg)}
.blk{margin-bottom:26px}
.big{font-size:34px;font-weight:700;margin:20px 0 10px 26px;transform:rotate(-1.1deg)}
.huge{font-size:52px;font-weight:700;margin:28px 0 0 26px;transform:rotate(-1.6deg);
  color:#13224a}
.dash{border:none;border-top:2.5px solid #1e3a6b;width:150px;margin:26px 0 26px 26px;
  transform:rotate(-.6deg);opacity:.75}
.wave{position:absolute;right:0;bottom:0;width:62%;height:40%;
  background:radial-gradient(ellipse at 100% 100%,rgba(190,170,120,.42),transparent 62%)}
.cap{position:absolute;bottom:14px;right:22px;font-size:12px;color:#8e8873;
  font-family:@@F@@;letter-spacing:1px}
""".replace("@@F@@", GOTHIC)
    body = """
<div class="pg l">
  <div class="hole" style="top:70px"></div><div class="hole" style="top:50%"></div>
  <div class="hole" style="bottom:70px"></div>
  <div class="hand">
    <div class="blk"><div class="d">12/27（日）　入館</div>
      <div class="l1">1セット。水がうまい。こんな水、初めて。<br>薪の匂いもいい。長めにとって正解だった。</div></div>
    <div class="blk"><div class="d">12/28（月）</div>
      <div class="l1">4セット。<br>外気浴で山がよく見える。近い。<br>ここの水、持って帰れないか聞いてみる。</div></div>
    <div class="blk"><div class="d">12/29（火）</div>
      <div class="l1">7セット。<br>山が近い。さっきより近い気がする。<br>妻に電話したが、特に話すことがなかった。切った。</div></div>
  </div>
</div>
<div class="pg r">
  <div class="wave"></div>
  <div class="hand">
    <div class="blk"><div class="d">12/30（水）</div>
      <div class="l1">9セット。<br>隣の棟に若い子らが来た。うるさい。<br>でも、わかる子はわかるんだろうな。</div></div>
    <div class="blk"><div class="d">12/31（木）</div>
      <div class="l1">13セット。<br>寒くない。雪の上に立ってみた。平気だった。<br>呼ばれてる気がする。たぶん合ってる。</div></div>
    <div class="blk">
      <hr class="dash">
      <div class="big">17セット目。</div>
      <div class="huge">見えた。</div>
    </div>
  </div>
  <div class="cap">※ 以降は白紙。最後のページだけ、紙が波打っている。</div>
</div>
"""
    return page("HO-07_サウナ記録ノート", 1360, 920, css, body)


PANEL = """
body{background:#23262a;padding:36px}
.wall{display:flex;flex-direction:column;gap:26px;height:100%}
.panel{background:#f3efe4;border-radius:3px;position:relative;flex:1;
  box-shadow:0 10px 26px rgba(0,0,0,.55),0 0 0 1px #5d5a52;display:flex;flex-direction:column}
.bar{background:#2f4f4a;color:#f0ece0;padding:13px 26px;display:flex;
  align-items:baseline;gap:18px;border-radius:3px 3px 0 0}
.bar .n{font-size:14px;letter-spacing:4px;opacity:.72}
.bar h2{font-size:25px;letter-spacing:5px;font-weight:600}
.pb{padding:22px 30px 24px;font-size:16.5px;line-height:1.95;color:#20231f;flex:1}
.pb p{margin-bottom:12px}
.hl{background:linear-gradient(transparent 60%,#ffe08a 60%);font-weight:700}
.quote{border-left:4px solid #8a9a86;background:#eae6d8;padding:13px 20px;margin:12px 0;
  font-family:@@M@@;font-size:17.5px;line-height:1.95}
.quote .src{display:block;font-size:13px;color:#5f6b5c;margin-top:7px;text-align:right}
.seats{display:flex;gap:14px;margin:14px 0}
.seat{flex:1;background:#e7e3d4;border:1px solid #bdb9a6;padding:12px 14px;border-radius:2px}
.seat .t{font-size:18px;font-weight:700;color:#2f4f4a;margin-bottom:6px;letter-spacing:2px}
.seat .d{font-size:14px;line-height:1.8;color:#3c403a}
.case{background:#e2ded0;border:1px dashed #9a9684;padding:12px 18px;font-size:14px;
  line-height:1.9;color:#3c403a;margin-top:10px}
.case .ch{font-size:12px;letter-spacing:3px;color:#5f6b5c;margin-bottom:5px}
.big{font-size:27px;font-weight:700;letter-spacing:3px;color:#8a3524;text-align:center;
  margin:8px 0;font-family:@@M@@}
.plate{position:absolute;right:20px;bottom:14px;font-size:11px;color:#8a877c;letter-spacing:2px}
"""


# ════════════════ HO-08（1/2）：展示パネル①② ════════════════
def ho08_a():
    css = PANEL.replace("@@M@@", MINCHO)
    body = """<div class="wall">
  <div class="panel">
    <div class="bar"><span class="n">パネル 1</span><h2>宝永四年の噴火</h2></div>
    <div class="pb">
      <p>宝永四年十月四日（一七〇七年十月二十八日）、大地震。<br>
      同年十一月二十三日（同年十二月十六日）、富士山南東斜面より噴火。</p>
      <p>降灰は江戸にまで及び、本町域の村々は田畑を失い、長く復興に苦しみました。</p>
      <p>噴火が止んだのは同年十二月八日。新暦では──</p>
      <div class="big">一七〇八年　一月一日</div>
      <p style="text-align:center;margin-top:0">にあたります。</p>
      <p style="margin-top:14px"><span class="hl">富士山はこれ以降、今日まで一度も噴火していません。</span></p>
    </div>
    <div class="plate">町立郷土資料館　常設展示</div>
  </div>

  <div class="panel" style="flex:1.45">
    <div class="bar"><span class="n">パネル 2</span><h2>富士の地相 ── 三方の座</h2></div>
    <div class="pb">
      <p>本町域には、富士山を「三方の座（みかたのざ）」で捉える独特の地相観が伝わっています。
      陰陽道の影響を受けた山麓の信仰で、江戸期の地誌に複数の記述が残ります。</p>
      <div class="seats">
        <div class="seat"><div class="t">火の座</div><div class="d">山の<b>南</b>。<br>地より火を起こす処</div></div>
        <div class="seat"><div class="t">水の座</div><div class="d">山の<b>東北</b>。<br>地より水を出す処</div></div>
        <div class="seat"><div class="t">霊の座</div><div class="d">山の<b>西北</b>。<br>山の骨の露るる処</div></div>
      </div>
      <p>この三つの座は互いに引き合って釣り合っており、
      <span class="hl">その釣り合いの「要（かなめ）」こそが富士山の頂である</span>──と記録されています。</p>
      <div class="quote">「三方の座、互いに引き合ひて釣り合ふ。<br>　その釣り合ひの要こそ、この山の頂なり」
        <span class="src">『富士北麓地誌』より</span></div>
      <p>三方の均衡が崩れると山が荒れる、と信じられ、村々では長く三方に向けた祭祀が続けられました。</p>
      <p>なお、三方の「要」を定める次第そのものは、山麓の里宮に伝わる『鎮火次第』に記されている、と地誌は述べています。</p>
      <div class="case"><div class="ch">［ 展 示 ケ ー ス 内 ］</div>
        江戸期の絵図（複製）。中央に山頂、その周囲に三つの印が打たれ、線で結ばれている。<br>
        <b>図の左上（西北）に向かう線は、紙の端で切れている。</b></div>
    </div>
    <div class="plate">町立郷土資料館　常設展示</div>
  </div>
</div>"""
    return page("HO-08_郷土資料館_展示パネル1-2", 1120, 1240, css, body)


# ════════════════ HO-08（2/2）：図録③④ ════════════════
def ho08_b():
    css = """
body{background:#4a4740;padding:32px;display:flex;gap:0}
.pg{background:#f7f4ea;flex:1;padding:34px 36px;position:relative;display:flex;flex-direction:column}
.pg.l{box-shadow:inset -24px 0 28px -24px rgba(0,0,0,.5)}
.pg.r{box-shadow:inset 24px 0 28px -24px rgba(0,0,0,.5)}
.bh{border-bottom:2.5px solid #2f4f4a;padding-bottom:9px;margin-bottom:17px}
.bh .n{font-size:12px;letter-spacing:4px;color:#6b7a68}
.bh h2{font-size:22.5px;letter-spacing:3px;color:#1f2b26;margin-top:5px}
.bd{font-size:15.5px;line-height:1.95;color:#22251f;flex:1}
.bd p{margin-bottom:11px}
.hl{background:linear-gradient(transparent 60%,#ffe08a 60%);font-weight:700}
.item{margin-bottom:15px}
.item .t{font-size:18px;font-weight:700;color:#2f4f4a;letter-spacing:2px;
  border-left:5px solid #2f4f4a;padding-left:10px;margin-bottom:7px}
.addr{background:#ece8da;border:1px solid #c3bfae;padding:11px 15px;margin-top:7px;
  font-size:16.5px;letter-spacing:1px;text-align:center}
.addr b{font-size:18.5px}
.none{background:#e6e2d4;border:1px dashed #a8a492;padding:11px 15px;margin-top:7px;
  font-size:15px;color:#4a4e46;text-align:center}
.mini{display:flex;gap:11px;margin-top:11px}
.mini div{flex:1;background:#e6e2d4;border:1px solid #c3bfae;padding:9px 11px;font-size:12.5px;
  line-height:1.75;color:#4a4e46}
.mini .mt{font-weight:700;color:#2f4f4a;margin-bottom:4px}
.tri{font-family:@@M@@}
.tri .r{display:flex;gap:12px;margin-bottom:8px;font-size:16px;line-height:1.8}
.tri .k{flex:0 0 58px;font-weight:700;color:#2f4f4a;font-size:17px}
.rite{background:#eae6d8;border-left:4px solid #8a9a86;padding:13px 18px;margin-top:12px;
  font-family:@@M@@;font-size:16.5px;line-height:1.95}
.pno{position:absolute;bottom:14px;font-size:12px;color:#8a877c;letter-spacing:2px}
.pno.l{left:36px}.pno.r{right:36px}
.lead{font-size:13.5px;color:#5c6158;line-height:1.85;margin-bottom:13px}
""".replace("@@M@@", MINCHO)
    body = """
<div class="pg l">
  <div class="bh"><div class="n">パ ネ ル 3</div><h2>三方の座はどこにあったか</h2></div>
  <div class="bd">
    <div class="item"><div class="t">■ 火の座 ── 炭焼平（すみやきだいら）</div>
      山の南麓。古くから炭焼きが盛んな土地で、江戸期には御用炭の窯場が置かれていました。
      <div class="addr">地名は現在も残り、<br><b>静岡県富士市 炭焼平</b> 一帯がこれにあたります。</div></div>

    <div class="item"><div class="t">■ 水の座 ── 清水ヶ窪（しみずがくぼ）</div>
      山の東北麓。豊富な湧水で知られ、水屋が置かれ、近隣の村々が水を汲みに通いました。
      <div class="addr">地名は現在も残り、<br><b>山梨県南都留郡忍野村 清水ヶ窪</b> 一帯がこれにあたります。</div></div>

    <div class="item"><div class="t">■ 霊の座 ── 所在不明</div>
      山の西北、樹海の奥にあったと記録されますが、参道は近世のうちに失われ、
      <span class="hl">明治期の神社合祀により社格を失って廃社</span>となりました。
      <div class="none">以後、所在を記した資料は確認されておらず、<br>
      <b>現行の地形図にも記載がありません。</b></div>
      <p style="margin-top:10px;font-size:14px">なお江戸期の地誌には
      「<b>その在処、図にすべからず</b>」との注記があり、
      もとより意図的に図示を避けていた可能性も指摘されています。</p></div>

    <div class="mini">
      <div><div class="mt">左：明治期の地形図（複製）</div>樹海一帯は「未測量」として白紙のまま</div>
      <div><div class="mt">右：現行の地形図</div>植生記号のみ。道も建物も記載なし</div>
    </div>
    <p style="font-size:13px;color:#5c6158;margin-top:8px">＊どちらにも社の記号は見られない</p>
  </div>
  <div class="pno l">町立郷土資料館　図録　— 18 —</div>
</div>

<div class="pg r">
  <div class="bh"><div class="n">パ ネ ル 4</div><h2>一富士二鷹三茄子 ── この地での解釈</h2></div>
  <div class="bd">
    <p class="lead">初夢の縁起物として知られる「一富士二鷹三茄子」。駿河の名物を並べたものとも、
    徳川家康の好物とも言われ、江戸時代には広く定着していました。</p>
    <p>ところが本町域の古記録では、この並びは
    <span class="hl">忌むもの</span>として扱われています。</p>

    <div class="tri" style="margin-top:14px">
      <div class="r"><div class="k">富士</div><div>器なり。国中の念、悉くこの山に集まる。</div></div>
      <div class="r"><div class="k">鷹</div><div>使ひなり。高きを巡りて念を導く。<br>導くものは、逆にも導く。</div></div>
      <div class="r"><div class="k">茄子</div><div>捧げものなり。熟したるを選び、火を納めて土に返す。<br>熟さぬものを選ぶべからず。</div></div>
    </div>

    <p style="margin-top:14px">この順に唱えれば三方の釣り合いが崩れる、と記されています。</p>

    <div class="rite">
      そして、釣り合いを戻す作法は<br>
      <span class="hl">わずか二つの手順だけ</span>と記録されています。<br>
      <br>
      「<b>一つ、器を壇より下ろすこと。</b><br>
      　<span style="font-size:14.5px">乗ったままでは火は鎮まらない</span><br>
      <b>二つ、清き水を岩に注ぐこと。</b>」<br>
      <br>
      <span style="font-size:14.5px">ここでいう「清き水」とは雪や湧水を指し、
      <b>山から出る水は用いてはならない</b>、とされています。</span>
    </div>

    <p style="margin-top:14px;font-size:14px;color:#4a4e46">
    山麓の民間信仰が、いかに富士山の火を恐れていたかを示す資料です。</p>
  </div>
  <div class="pno r">— 19 —　町立郷土資料館　図録</div>
</div>
"""
    return page("HO-08_郷土資料館_図録3-4", 1500, 980, css, body)


ALL = [ho01, ho02, ho03_text, ho03_fig, ho05, ho06, ho07, ho08_a, ho08_b]


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(OUT_MAPS, exist_ok=True)
    os.makedirs(TMP, exist_ok=True)
    if not os.path.exists(CHROME):
        print("ERROR: Chrome が見つかりません:", CHROME, file=sys.stderr)
        return 1
    print("配布用ハンドアウトPNGを生成")
    for f in ALL:
        shoot(*f())
    print("出力先: %s" % os.path.relpath(OUT, ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
