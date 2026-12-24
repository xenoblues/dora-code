#!/usr/bin/env python3
"""Dora Code：圆角化的 Fira Code + 圆角化的 Noto Sans CJK，西文 1 格、汉字 2 格。
用法: build_dora.py <fira 目录> <NotoSansCJKsc-VF.otf> <NotoSansCJK-Regular.ttc> <mochi 目录> <输出目录> [字重...]
  fira  : FiraCodeNerdFontMono-{Regular,Retina,Medium,Bold}.ttf
  mochi : Mochi Mono Term v1.502 的 MochiMonoLoose-*.otf（Fira 没有的单格符号取自这里）
依赖 fonttools、skia-pathops、wcwidth。之后用 hint_dora.py 加 hinting。"""
import copy, math, os, sys, unicodedata
from concurrent.futures import ProcessPoolExecutor
import pathops
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.basePen import BasePen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables
from wcwidth import wcwidth
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rounding as rd

VERSION, FAMILY = '1.001', 'Dora Code'
EM, CELL = 1950, 1200                       # 与 Fira Code 相同：格宽 0.615 em
U = EM / 1000
ASC, DESC = 1872, -528                     # 总行高与 Fira Code 相同（1.231 em），行框上移 72，使文字在色块里上下居中
LIFT = 72                                   # Fira 的图标、制表符、Powerline 按原行框（1800/-600）绘制，随之上移
# 字重: (usWeightClass, 西文外角, 西文内角, 汉字 wght)；圆角单位 1/1000 em，汉字按笔画比例取 0.85 倍
STYLES = {'Regular': (400, 36, 14, 374), 'Retina': (450, 40, 16, 415), 'Medium': (500, 45, 18, 465), 'Bold': (700, 56, 22, 655)}
HAN_R, HAN_SCALE, HAN_Y = .85, 1.1, (380, 365)     # 汉字：圆角系数、放大倍数、(原中心, 新中心)
PUA = lambda c: 0xE000 <= c <= 0xF8FF or c >= 0xF0000
BOX = lambda c: 0x2500 <= c <= 0x259F
PLAIN = lambda c: PUA(c) or BOX(c) or 0x2800 <= c <= 0x28FF     # 不倒角

class Rec(BasePen):                         # 录成三次曲线
    def __init__(s): super().__init__(None); s.value = []
    def _moveTo(s, p): s.value.append(('moveTo', (p,)))
    def _lineTo(s, p): s.value.append(('lineTo', (p,)))
    def _curveToOne(s, a, b, c): s.value.append(('curveTo', (a, b, c)))
    def _closePath(s): s.value.append(('closePath', ()))
    _endPath = _closePath

def flat(gs, g, m=(1, 0, 0, 1, 0, 0), flip=False):
    """展开复合字形（镜像组件会改回正确方向）并变换。"""
    d = DecomposingRecordingPen(gs, reverseFlipped=True); gs[g].draw(d); r = Rec(); d.replay(TransformPen(r, m)); return r.value

def union(rec):                             # 可变字体的笔画互相重叠，倒角前先合并
    p = pathops.Path(); pen = p.getPen()
    for o, a in rec: getattr(pen, o)(*a)
    p.simplify(fix_winding=True, keep_starting_points=False); r = Rec(); p.draw(r); return r.value

def clean(segs):                            # 去掉合并后留下的极短边，否则会限制圆角大小
    out = [s for s in segs if rd.seg_len(s) > 1.2]
    for i, s in enumerate(out):
        e = rd.seg_start(out[(i + 1) % len(out)])
        if rd.seg_end(s) != e: out[i] = (s[0], (*s[1][:-1], e))
    return out

def rounded(rec, rc, rv, joint=0, tidy=False):
    cs = rd.contours_from_recording(rec)
    if tidy: cs = [c for c in map(clean, cs) if len(c) > 1]
    if not cs: return []
    big = max(cs, key=lambda c: abs(rd.signed_area(c))); fl = rd.signed_area(big) > 0; out = []
    for c in cs:
        keep = {i for i, s in enumerate(c) if joint and not 2 < rd.seg_start(s)[0] < joint - 2}
        new, _ = rd.round_contour(c, fl, rc, rv, keep)
        if not fl:                          # CFF 要求外轮廓逆时针
            new = [(k, tuple(reversed(p))) for k, p in reversed(new)]
        out.append(new)
    return out

def orient(rec):
    return rounded(rec, 0, 0)

def extent(cs):
    b = BoundsPen(None)
    for c in cs:
        b.moveTo(rd.seg_start(c[0]))
        for k, s in c: b.lineTo(s[1]) if k == 'L' else b.curveTo(*s[1:])
        b.closePath()
    return (b.bounds[1], b.bounds[3]) if b.bounds else None

def fit_line(cs, ks, base):
    """附标伸出行框时，只压缩字母主体以外的部分。base：基字母的 (下, 上) 边界。"""
    e = extent(cs); hi, lo = ASC - 8, DESC + 8
    if not e or (e[1] <= hi and e[0] >= lo): return cs
    # 可上下拼接的数学括号、积分号片段须保持原高；组合附标不占宽度，也不动
    if any(0x239B <= k <= 0x23B3 or k in (0x2320, 0x2321) or wcwidth(chr(k)) == 0 for k in ks): return cs
    if e[1] > hi + 200 and e[0] < lo - 200:                       # 〱〲 等占两行的字：整体压到一行
        y = lambda v: lo + (v - e[0]) * (hi - lo) / (e[1] - e[0])
    else:
        t, d = min(base[1], hi - 60), max(base[0], lo + 60)
        ku = (hi - t) / (e[1] - t) if e[1] > hi else 1; kd = (d - lo) / (d - e[0]) if e[0] < lo else 1
        y = lambda v: t + (v - t) * ku if v > t else d - (d - v) * kd if v < d else v
    return [[(k, tuple((p[0], y(p[1])) for p in q)) for k, q in c] for c in cs]

def charstring(cs, w):
    p, b = T2CharStringPen(w, None), BoundsPen(None)
    for c in cs:
        for q in (p, b):
            q.moveTo(rd.seg_start(c[0]))
            for k, s in c: q.lineTo(s[1]) if k == 'L' else q.curveTo(*s[1:])
            q.closePath()
    return p.getCharString(), (w, round(b.bounds[0]) if b.bounds else 0)

def job(a):
    firad, vf, jpttc, mochid, out, style = a
    wc, rc, rv, wght = STYLES[style]; rc *= U; rv *= U
    F = TTFont(f'{firad}/FiraCodeNerdFontMono-{style}.ttf'); fc, fg, fh = F.getBestCmap(), F.getGlyphSet(), F['hmtx']
    V = TTFont(vf); vc, vg, vo = V.getBestCmap(), V.getGlyphSet(location={'wght': wght}), V.getGlyphOrder(); vh = V['hmtx']
    J = TTFont(jpttc, fontNumber=5); jc = J.getBestCmap(); jid = J.getReverseGlyphMap()
    M = TTFont(f'{mochid}/MochiMonoLoose-{style}.otf'); mc, mg, mh = M.getBestCmap(), M.getGlyphSet(), M['hmtx']
    gb = set()
    for enc, hi in (('gb2312', range(0xA1, 0xF8)), ('big5', range(0xA1, 0xFA))):
        for x in hi:
            for y in range(0x40, 0xFF):
                try: gb.add(ord(bytes([x, y]).decode(enc)))
                except (UnicodeDecodeError, TypeError): pass
    order = list(F.getGlyphOrder()); css, met, cmap = {}, {}, {}
    def base_of(ks):                        # 分解出基字母，取它的上下边界；不可分解时用大写高度与基线
        for k in ks:
            d = unicodedata.normalize('NFD', chr(k))
            if len(d) > 1 and ord(d[0]) in fc:
                b = BoundsPen(fg); fg[fc[ord(d[0])]].draw(b)
                if b.bounds: return b.bounds[1], b.bounds[3]
        return 0, 1378
    rev = {}
    for k, g in fc.items(): rev.setdefault(g, []).append(k)
    # 1) Fira 的全部字形（含连字与样式）；图标、制表符、盲文保持原样
    for g in order:
        ks = rev.get(g, []); w = fh[g][0]
        plain = any(map(PLAIN, ks)) or g.startswith(('uniE0', 'braille'))
        r = flat(fg, g, (1, 0, 0, 1, 0, LIFT if any(PUA(k) or BOX(k) for k in ks) else 0))
        cs = orient(r) if plain else fit_line(rounded(r, rc, rv, joint=w if g.endswith('.seq') else 0), ks, base_of(ks))
        css[g], met[g] = charstring(cs, w)
    cmap.update(fc)
    for k in (0x26A1, 0x1F310, 0x300C, 0x300D): cmap.pop(k, None)     # ⚡🌐 留给系统的彩色 emoji；「」用中文字形
    wide = [k for k in cmap if wcwidth(chr(k)) == 2]        # 终端按 2 格排的（☰ 等），居中放进 2 格
    for k in wide:
        g = f'dora{k:04X}'; r = flat(fg, fc[k], (1, 0, 0, 1, CELL / 2, 0)); css[g], met[g] = charstring(rounded(r, rc, rv), 2 * CELL); order.append(g); cmap[k] = g
    # 2) 汉字、假名、全角标点
    n_h = n_s = 0
    s = U * HAN_SCALE
    for k in sorted(mc):
        if k in cmap: continue
        w = wcwidth(chr(k)); half = 0xFF61 <= k <= 0xFF9F
        g = f'dora{k:04X}'
        if (w == 2 or half or w == 0) and k in vc:
            src = vc[k]
            if k not in gb and k in jc and 0x3400 <= k: src = vo[jid[jc[k]]]     # 日文特有字用日文字形
            sw = vh[src][0]; W = w * CELL
            m = (s, 0, 0, s, W / 2 - sw / 2 * s if w else 0, HAN_Y[1] * U - HAN_Y[0] * s)
            cs = rounded(union(flat(vg, src, m)), rc * HAN_R, rv * HAN_R, tidy=True); n_h += 1
        else:                               # 3) Fira 没有的单格符号与图标：取自 Mochi Mono Term（已圆角）
            W = CELL * round(mh[mc[k]][0] / 600); q = CELL / 600
            m = (q, 0, 0, (ASC - DESC) / (960 + 271), 0, DESC + 271 * (ASC - DESC) / 1231) if BOX(k) else (q, 0, 0, q, 0, 353 * U - 366 * q)
            cs = orient(flat(mg, mc[k], m)); n_s += 1
        if not PLAIN(k): cs = fit_line(cs, [k], base_of([k]))
        css[g], met[g] = charstring(cs, W); order.append(g); cmap[k] = g
    # 4) 与 Mochi Mono Term 一致：<= >= 默认为水平的 ≤ ≥，ss02 换回 Fira 的斜线式
    for x in ('less_equal', 'greater_equal'):
        a, b = x + '.liga', x + '.ss02'; css[a], css[b] = css[b], css[a]; met[a], met[b] = met[b], met[a]
    ps = f"{FAMILY.replace(' ', '')}-{style}"; ribbi = style in ('Regular', 'Bold')
    fb = FontBuilder(EM, isTTF=False); fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap)
    fb.setupCFF(ps, {'FullName': f'{FAMILY} {style}', 'FamilyName': FAMILY, 'Weight': style}, css, {}); fb.setupHorizontalMetrics(met)
    asc, desc = ASC, DESC; fb.setupHorizontalHeader(ascent=asc, descent=desc, lineGap=0)
    f = fb.font; gs = f.getGlyphSet()
    def B(ch): p = BoundsPen(gs); gs[cmap[ord(ch)]].draw(p); return [round(v) for v in p.bounds]
    hw, vw = B('-')[3] - B('-')[1], B('|')[2] - B('|')[0]
    names = dict(copyright="Copyright 2014-2021 The Fira Code Project Authors (https://github.com/tonsky/FiraCode). Copyright 2014-2021 Adobe (http://www.adobe.com/), with Reserved Font Name 'Source'. Additional glyphs: The Noto Project Authors, Mochi Mono. Icons: Nerd Fonts.",
        familyName=FAMILY if ribbi else f'{FAMILY} {style}', styleName=style if ribbi else 'Regular', uniqueFontIdentifier=f'{VERSION};{ps}', fullName=f'{FAMILY} {style}',
        version=f'Version {VERSION}', psName=ps, licenseDescription='This Font Software is licensed under the SIL Open Font License, Version 1.1.', licenseInfoURL='http://scripts.sil.org/OFL')
    if not ribbi: names.update(typographicFamily=FAMILY, typographicSubfamily=style)
    fb.setupNameTable(names, mac=False)
    fb.setupOS2(sTypoAscender=asc, sTypoDescender=desc, sTypoLineGap=0, usWinAscent=asc, usWinDescent=-desc, sxHeight=B('x')[3], sCapHeight=B('H')[3], usWeightClass=wc, achVendID='DORA', fsType=0,
        xAvgCharWidth=CELL, yStrikeoutPosition=B('-')[1], yStrikeoutSize=hw)
    o = f['OS/2']; o.fsSelection = 0x20 if style == 'Bold' else 0x40; f['head'].macStyle = int(style == 'Bold'); f['head'].fontRevision = float(VERSION)
    # 等宽标志：只开 isFixedPitch；PANOSE bProportion 须为 0，否则 Windows GDI 程序会把汉字按 1 格排
    fb.setupPost(isFixedPitch=1, underlinePosition=-round(110 * U), underlineThickness=hw)
    o.panose.bFamilyType, o.panose.bSerifStyle, o.panose.bWeight, o.panose.bProportion = 2, 11, {400: 5, 450: 5, 500: 6, 700: 8}[wc], 0
    o.recalcUnicodeRanges(f); o.recalcCodePageRanges(f)
    pr = f['CFF '].cff.topDictIndex[0].Private
    pr.BlueValues = [B('o')[1], B('H')[1], B('x')[3], B('o')[3], B('H')[3], B('O')[3]]
    assert all(a < b for a, b in zip(pr.BlueValues, pr.BlueValues[1:])), pr.BlueValues
    pr.StdHW, pr.StdVW = hw, vw
    # 连字与样式：沿用 Fira 的 OpenType 表
    for t in ('GSUB', 'GPOS', 'GDEF'):
        if t in F: F[t].ensureDecompiled(recurse=True); f[t] = F[t]
    T = f['GSUB'].table; FR = T.FeatureList.FeatureRecord        # ss11：与 Mochi Mono Term 的组合一致（单层 g，其余已是默认）
    n = len(FR)
    ix = [i for i, r in enumerate(FR) if r.FeatureTag == 'cv02']; at = max(i for i, r in enumerate(FR) if r.FeatureTag <= 'ss10') + 1
    x = otTables.FeatureRecord(); x.FeatureTag = 'ss11'; x.Feature = copy.deepcopy(FR[ix[0]].Feature); x.Feature.FeatureParams = None; FR.insert(at, x); T.FeatureList.FeatureCount = n + 1
    for S in T.ScriptList.ScriptRecord:
        for L in [S.Script.DefaultLangSys] + [l.LangSys for l in S.Script.LangSysRecord]:
            if L is None: continue
            L.FeatureIndex = sorted([i + (i >= at) for i in L.FeatureIndex] + [at]); L.FeatureCount = len(L.FeatureIndex)
            if L.ReqFeatureIndex != 0xFFFF and L.ReqFeatureIndex >= at: L.ReqFeatureIndex += 1
    p = os.path.join(out, ps + '.otf'); f.save(p)
    return f'{ps}: 码位 {len(cmap)}，字形 {len(order)}，汉字假名 {n_h}，补符号 {n_s}，对齐区 {pr.BlueValues}，笔画 {hw}/{vw}'

if __name__ == '__main__':
    a = sys.argv[1:6]; st = sys.argv[6:] or list(STYLES); os.makedirs(a[4], exist_ok=True)
    with ProcessPoolExecutor(len(st)) as ex:
        for r in ex.map(job, [(*a, s) for s in st]): print(r, flush=True)
