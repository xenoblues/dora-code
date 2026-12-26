# Dora Code

[![version 1.200](https://img.shields.io/badge/version-1.200-c8792b?style=flat-square)](../../releases) [![SIL OFL 1.1](https://img.shields.io/badge/license-SIL%20OFL%201.1-5b3a1e?style=flat-square)](OFL.txt) [![based on Fira Code](https://img.shields.io/badge/based%20on-Fira%20Code%206.002-c8792b?style=flat-square)](https://github.com/tonsky/FiraCode)

**[中文](README.md) | English**

![demo](images/demo.gif)

**Dora Code** is a rounded monospace font for terminals and code editors. The Latin part is [Fira Code](https://github.com/tonsky/FiraCode) with rounded corners, keeping its ligatures and stylistic options. Chinese characters and Japanese kana come from [Noto Sans CJK](https://github.com/notofonts/noto-cjk), rounded in the same way and exactly two cells wide. [Nerd Fonts](https://github.com/ryanoasis/nerd-fonts) icons are built in.

The name comes from *chobo-dora* (ちょぼどら), a kind of dorayaki: two round pancakes with a filling in between.

> This is an unofficial modified version, not affiliated with the authors of Fira Code, Noto or Nerd Fonts. Please report problems here, not to them.

## Features

![preview](images/preview.png)

- **Small rounded corners**: the outer radius is 0.040 em in Retina, soft at text sizes and clearly round when enlarged
- **Seamless ligatures**: ligatures assembled from several pieces, such as `=>` and `===`, keep straight edges where the pieces meet
- **Chinese and Japanese**: covers all characters of GB 2312, the frequently used set of Big5, and JIS levels 1 and 2
- **Icons**: 10,610 Nerd Fonts icons, plus Braille patterns and common terminal symbols
- **Text centered in colored segments**: suits prompts with background colors, such as oh-my-posh and Starship
- **Four weights, each with an italic**: Regular 400, Retina 450, Medium 500 and Bold 700, all hinted

![compare](images/compare.png)

## Differences from Fira Code

| Item | Fira Code Nerd Font Mono | Dora Code v1.200 |
| --- | --- | --- |
| Corners | Square | Rounded |
| Chinese characters, kana | None; the system falls back to another font | Built in, two cells wide |
| Cell width, line height | 0.615 em, 1.231 em | Same |
| Line box (ascent / descent) | 1800 / −600 | 1872 / −528, which centers text in colored segments |
| `<=` `>=` | Slanted by default, horizontal with `ss02` | Horizontal by default, slanted with `ss02` |
| Single-storey `g` | `cv02` | `cv02` or `ss11` |
| Stacked accents and marks below (`Ổ`, `ș`) | Some extend beyond the line | Compressed to fit the line; the base letter is unchanged |
| `⚡` `🌐` | Monochrome glyphs | Not included, so the system shows color emoji |
| Italics | None; software slants the upright | All four weights, single-storey `a` and `g` by default |
| Code points | 12,439 | 32,390 |

Apart from the items above, glyph substitution for the 59 OpenType features matches Fira Code.

Centering in colored segments:

![centered](images/centered.png)

## Which version to choose

| Family | Chinese, kana | Icons | Suited to |
| --- | --- | --- | --- |
| **Dora Code** | Yes | One cell | Most terminals and editors (recommended) |
| **Dora Code NF** | Yes | Standard size, may extend into a second cell | Neovide, Neovim and other interfaces that leave a space after icons |
| **Dora Code EN** | No | One cell | Pairing with another Chinese or Japanese font |
| **Dora Code EN NF** | No | Standard size, may extend into a second cell | Both of the above |

![icons](images/icons.png)

Text, ligatures and widths are identical in all four families, and they can be installed side by side. The NF and EN families are available from [Releases](../../releases); `fonts/` in this repository holds the default version only.

A standard-size icon overlaps any text that follows it directly; use the default version in that case.

To pair with another CJK font, list it second, for example in VS Code:

```json
"editor.fontFamily": "'Dora Code EN', 'Your CJK Font', monospace"
```

Other CJK fonts are not always exactly two cells wide, so mixed text may not line up.

## Weights

![weights](images/weights.png)

Retina is recommended for 2.5K and 4K displays.

## Italics

![italic](images/italic.png)

- Letters, digits and punctuation lean 10°; `a` and `g` are single-storey by default, and stroke weight is corrected for the slant
- Chinese characters, kana, icons and box drawing stay upright, as do operators such as `=>` and `===`; `//`, `/* */` and `##` lean with the text
- Widths match the upright, so mixed text stays aligned

Editors and terminals use the italics automatically for italic text; no setting is needed.

## Ligatures

White is Dora Code, orange is Fira Code:

![ligatures](images/ligatures.png)

## Stylistic options

White is the default, yellow is the result with the feature on. Only a selection is shown; for the full `cv01`–`cv32` list, see the [Fira Code wiki](https://github.com/tonsky/FiraCode/wiki/How-to-enable-stylistic-sets):

![styles](images/styles.png)

## Chinese and Japanese

![cjk](images/cjk.png)

Characters shared by Chinese and Japanese (such as 直, 骨 and 海) use the mainland China forms.

## Installation

Download the `.otf` files from [`fonts/`](fonts) or [Releases](../../releases), select all eight and install. On Windows, choose "**Install for all users**", otherwise some applications cannot find the font. When upgrading, uninstall the old version first, then restart the terminal or editor.

**Windows Terminal**, in `profiles.defaults` of `settings.json`:

```json
"font": {
    "face": "Dora Code",
    "size": 12,
    "weight": 450,
    "features": { "ss11": 1 }
}
```

`features` is optional; `ss11` selects the single-storey `g`.

**VS Code**:

```json
"editor.fontFamily": "'Dora Code', monospace",
"editor.fontWeight": "450",
"editor.fontLigatures": true
```

To use stylistic options, change the last line to `"editor.fontLigatures": "'calt', 'ss11'"`.

**JetBrains IDEs**: choose the font under Editor → Font and tick "Enable ligatures". The 450 weight may be listed separately as `Dora Code Retina`. If the font is missing, untick "Show only monospaced fonts".

## Building

The hinting step needs Linux or WSL.

```bash
pip install -r build/requirements.txt

# fira/  : FiraCodeNerdFontMono-{Regular,Retina,Medium,Bold}.ttf (Nerd Fonts 3.5.1)
# noto/  : NotoSansCJKsc-VF.otf and NotoSansCJK-Regular.ttc (2.004)
# mochi/ : MochiMonoLoose-*.otf from Mochi Mono Term v1.502
mkdir -p b h
python3 build/build_dora.py fira noto/NotoSansCJKsc-VF.otf noto/NotoSansCJK-Regular.ttc mochi b
for f in b/*.otf; do python3 build/hint_dora.py "$f" "h/$(basename "$f")" 8; done
```

The results are in `h/`. The NF and EN families are derived from them, with `FiraCodeNerdFont-{Regular,Retina,Medium,Bold}.ttf` in `nf/`:

```bash
python3 build/variants.py h nf out
```

Corner size is set by `STYLES` in `build/build_dora.py`: weight class, outer radius, inner radius (in thousandths of an em) and the weight of the Chinese characters. The italic angle is set by `SLANT`.

## Known limitations

- In the italics, the upper right of a few letters (such as `Ơ` and `ď`) extends slightly into the next cell.
- No Korean Hangul and no rare Chinese characters.
- `“”` and `…` take one cell, following terminal rules, and look narrow in long Chinese text.
- Stacked marks such as `Ǘ` and `ǘ` look crowded at small sizes.
- Brackets built over several lines (such as `⎛ ⎝`) extend slightly beyond the line so that the pieces connect.
- Only used in practice with Windows Terminal so far; feedback on other software is welcome.

## License and credits

Released under the [SIL Open Font License 1.1](OFL.txt): free for personal and commercial use, but the font files may not be sold by themselves. Sources and copyrights are listed in [NOTICES.md](NOTICES.md), changes in [CHANGELOG.md](CHANGELOG.md).

- [Fira Code](https://github.com/tonsky/FiraCode): Latin glyphs, ligatures and stylistic options
- [Noto Sans CJK](https://github.com/notofonts/noto-cjk) and [Noto Fonts](https://github.com/notofonts): Chinese characters, kana and additional symbols
- [Mochi Mono](https://github.com/Euphrosina/mochi-mono): the corner-rounding method and the inspiration
- [Nerd Fonts](https://github.com/ryanoasis/nerd-fonts): icons
