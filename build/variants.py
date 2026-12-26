#!/usr/bin/env python3
"""由成品 Dora Code 派生其他家族（不改动文字字形与 hinting）。
  NF    图标换成 Nerd Fonts 标准尺寸（步进仍为 1 格，图形可伸到第 2 格）
  EN    去掉汉字、假名与全角标点，中日文交给其他字体显示
  EN NF 两者都做
用法: variants.py <DoraCode-*.otf 目录> <含 FiraCodeNerdFont-{Regular,Retina,Medium,Bold}.ttf 的目录> <输出目录>"""
import os, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_dora as bd
from fontTools import subset
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.ttLib import TTFont

BASE = bd.FAMILY; WEIGHTS = ('Regular', 'Retina', 'Medium', 'Bold')
CJK = lambda k: (0x2E80 <= k <= 0xA4CF or 0xAC00 <= k <= 0xD7FF or 0xF900 <= k <= 0xFAFF or 0xFE10 <= k <= 0xFE6F
                 or 0xFF00 <= k <= 0xFFEF or 0x1F200 <= k <= 0x1F2FF or 0x20000 <= k <= 0x3FFFF)
ICON = lambda k: bd.PUA(k) or 0x23FB <= k <= 0x23FE or k == 0x2B58          # 图标与电源符号

def big_icons(f, src):
    S = TTFont(src); sc, sg = S.getBestCmap(), S.getGlyphSet(); M = f['hmtx']; n = 0; done = set()
    top = f['CFF '].cff.topDictIndex[0]; cs = top.CharStrings; old = f.getGlyphSet()
    def bounds(gs, g): b = BoundsPen(gs); gs[g].draw(b); return b.bounds
    for k, g in f.getBestCmap().items():
        if not ICON(k) or k not in sc or g in done: continue
        done.add(g); rec = bd.orient_rec(bd.flat(sg, sc[k], (1, 0, 0, 1, 0, bd.LIFT if bd.PUA(k) else 0)))
        w = M[g][0]; assert S['hmtx'][sc[k]][0] == w, hex(k)
        p = T2CharStringPen(w - top.Private.nominalWidthX if w != top.Private.defaultWidthX else None, None)
        for o, a in rec: getattr(p, o)(*a)
        was = bounds(old, g); c = p.getCharString(private=top.Private, globalSubrs=top.GlobalSubrs)
        cs[g] = c; b = BoundsPen(None); c.draw(b); M[g] = (w, round(b.bounds[0]) if b.bounds else 0)
        n += was != b.bounds
    return n

def drop_cjk(f):
    o = subset.Options(); o.layout_features = ['*']; o.name_IDs = ['*']; o.name_languages = ['*']; o.glyph_names = True; o.notdef_outline = True; o.hinting = True; o.legacy_cmap = True
    s = subset.Subsetter(o); s.populate(unicodes=[k for k in f.getBestCmap() if not CJK(k)]); s.subset(f)

def rename(f, suffix):
    fam = f'{BASE} {suffix}'; a, b = BASE.replace(' ', '') + '-', fam.replace(' ', '') + '-'
    fix = lambda s: s.replace(a, b) if a in s else fam + s[len(BASE):] if s.startswith(BASE) else s
    for r in f['name'].names:
        if r.nameID in (1, 3, 4, 6, 16): r.string = fix(str(r))
    c = f['CFF '].cff; c.fontNames = [fix(c.fontNames[0])]; t = c.topDictIndex[0]; t.FullName, t.FamilyName = fix(t.FullName), fam

def job(a):
    src, fira, out, style, suffix = a
    w = style.removesuffix('Italic') or 'Regular'; f = TTFont(f'{src}/DoraCode-{style}.otf'); n = 0
    if 'NF' in suffix: n = big_icons(f, f'{fira}/FiraCodeNerdFont-{w}.ttf')
    if 'EN' in suffix: drop_cjk(f)
    rename(f, suffix); p = f"{out}/{BASE.replace(' ', '')}{suffix.replace(' ', '')}-{style}.otf"; f.save(p)
    return f'{os.path.basename(p)}: 码位 {len(f.getBestCmap())}，换图标 {n}，{os.path.getsize(p) / 1e6:.1f} MB'

if __name__ == '__main__':
    src, fira, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
    styles = [s for w in WEIGHTS for s in (w, 'Italic' if w == 'Regular' else w + 'Italic')]
    with ProcessPoolExecutor() as ex:
        for r in ex.map(job, [(src, fira, out, s, x) for x in ('NF', 'EN', 'EN NF') for s in styles]): print(r, flush=True)
