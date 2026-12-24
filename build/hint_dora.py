#!/usr/bin/env python3
"""用 afdko 的 otfautohint 加 hinting（图标、制表符、盲文点阵除外）。
个别字形会触发 otfautohint 内部的断言，遇到时跳过该字形（保持无 hinting）并列出。
用法 / Usage: hint_dora.py <in.otf> <out.otf> <processes>   （需要支持 fork 的系统，如 Linux、WSL）"""
import multiprocessing, sys
from fontTools.ttLib import TTFont
from afdko.otfautohint import hinter
from afdko.otfautohint.__main__ import main

_hint = hinter.glyphHinter._hint
def safe_hint(self, name, glyphTuple, fdKey):
    try:
        return _hint(self, name, glyphTuple, fdKey)
    except (AssertionError, IndexError, ZeroDivisionError) as e:
        print(f'SKIP {name} {type(e).__name__}', flush=True)
        return name, None
hinter.glyphHinter._hint = safe_hint

if __name__ == '__main__':
    src, dst, n = sys.argv[1:4]
    multiprocessing.set_start_method('fork')            # 让子进程继承上面的替换
    f = TTFont(src, lazy=True); c = f.getBestCmap()
    skip = {g for k, g in c.items() if 0xE000 <= k <= 0xF8FF or k >= 0xF0000 or 0x2500 <= k <= 0x259F or 0x2800 <= k <= 0x28FF} | {'.notdef'}
    glyphs = [g for g in f.getGlyphOrder() if g not in skip]
    with open(dst + '.glyphs', 'w') as h: h.write(','.join(glyphs))
    r = main(['-p', n, '--glyphs-file', dst + '.glyphs', '-o', dst, src])
    print(src, len(glyphs), 'rc', r)
    sys.exit(r or 0)
