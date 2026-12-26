# Dora Code

[![version 1.200](https://img.shields.io/badge/version-1.200-c8792b?style=flat-square)](../../releases) [![SIL OFL 1.1](https://img.shields.io/badge/license-SIL%20OFL%201.1-5b3a1e?style=flat-square)](OFL.txt) [![based on Fira Code](https://img.shields.io/badge/based%20on-Fira%20Code%206.002-c8792b?style=flat-square)](https://github.com/tonsky/FiraCode)

**中文 | [English](README.en.md)**

![demo](images/demo.gif)

**Dora Code** 是一款圆角等宽字体，面向终端和代码编辑器。西文是倒了圆角的 [Fira Code](https://github.com/tonsky/FiraCode)，保留它的连字和可选样式；中日文汉字与假名是同样倒了圆角的 [Noto Sans CJK](https://github.com/notofonts/noto-cjk)，正好占 2 格；另外内置 [Nerd Fonts](https://github.com/ryanoasis/nerd-fonts) 图标。

名字来自铜锣烧「ちょぼどら」：两面圆圆的，中间有馅。

> 本项目是非官方修改版，与 Fira Code、Noto、Nerd Fonts 的作者均无隶属关系。问题请提到本仓库，不要打扰原作者。

## 特点

![preview](images/preview.png)

- **小圆角**：Retina 字重的外角半径为 0.040 em，小字号下观感柔和，放大后能看到清楚的圆角
- **连字接缝不断**：`=>`、`===` 等由多段拼成的连字，拼接处保持直边
- **中日文齐全**：GB 2312、Big5 常用字、JIS 第一与第二水准汉字全部收录
- **图标**：10,610 个 Nerd Fonts 图标，外加盲文点阵和常用终端符号
- **文字在色块里居中**：适合 oh-my-posh、Starship 等带背景色的提示符
- **四个字重，各有斜体**：Regular 400、Retina 450、Medium 500、Bold 700，均带 hinting

![compare](images/compare.png)

## 与 Fira Code 的差异

| 项目 | Fira Code Nerd Font Mono | Dora Code v1.200 |
| --- | --- | --- |
| 笔画转角 | 直角 | 圆角 |
| 汉字、假名 | 无，由系统后备字体代替 | 内置，占 2 格 |
| 格宽、行高 | 0.615 em、1.231 em | 相同 |
| 行框位置（上 / 下） | 1800 / −600 | 1872 / −528，文字在色块里上下居中 |
| `<=` `>=` | 默认斜线式，`ss02` 换水平式 | 默认水平式，`ss02` 换斜线式 |
| 单层 `g` | `cv02` | `cv02` 或 `ss11` |
| 叠加重音与下附标（如 `Ổ` `ș`） | 部分伸出行外 | 压缩到行内，字母主体不变形 |
| `⚡` `🌐` | 单色图形 | 不收录，由系统显示彩色 emoji |
| 斜体 | 无，由软件推斜正体 | 四个字重都有，默认单层 `a` `g` |
| 码位总数 | 12,439 | 32,390 |

除上表所列，59 个 OpenType 特性的字形替换结果与 Fira Code 一致。

色块居中效果：

![centered](images/centered.png)

## 选哪个版本

| 家族 | 汉字、假名 | 图标 | 适合 |
| --- | --- | --- | --- |
| **Dora Code** | 有 | 1 格 | 大多数终端和编辑器（默认推荐） |
| **Dora Code NF** | 有 | 标准尺寸，可伸到第 2 格 | Neovide、Neovim 等图标后留有空格的界面 |
| **Dora Code EN** | 无 | 1 格 | 想搭配其他中文字体 |
| **Dora Code EN NF** | 无 | 标准尺寸，可伸到第 2 格 | 以上两者都需要 |

![icons](images/icons.png)

四个家族的文字、连字和字宽完全相同，可以同时安装。NF 与 EN 系列在 [Releases](../../releases) 下载，仓库的 `fonts/` 只放默认版本。

标准尺寸的图标后面如果紧跟文字，会与文字重叠；遇到这种情况请用默认版本。

搭配其他中文字体时，把它写在后面，例如 VS Code：

```json
"editor.fontFamily": "'Dora Code EN', '你的中文字体', monospace"
```

其他中文字体不一定正好占 2 格，中英文混排时可能对不齐。

## 字重

![weights](images/weights.png)

2.5K、4K 屏幕推荐 Retina。

## 斜体

![italic](images/italic.png)

- 字母、数字和标点右倾 10°，`a` `g` 默认为单层写法，并修正了倾斜造成的粗细变化
- 汉字、假名、图标和制表符保持直立；`=>` `===` 等运算符也保持直立，`//` `/* */` `##` 随文字倾斜
- 字宽与正体相同，混排不会错位

编辑器和终端遇到斜体文字时会自动使用，无需设置。

## 连字

白色为 Dora Code，橙色为 Fira Code：

![ligatures](images/ligatures.png)

## 可选样式

白色为默认，黄色为开启后的效果。这里只列出一部分，完整的 `cv01`–`cv32` 见 [Fira Code 的说明](https://github.com/tonsky/FiraCode/wiki/How-to-enable-stylistic-sets)：

![styles](images/styles.png)

## 中日文

![cjk](images/cjk.png)

中日共用的汉字（如 直、骨、海）采用中国大陆字形。

## 安装

在 [`fonts/`](fonts) 或 [Releases](../../releases) 下载 `.otf`，选中全部 8 个文件后安装。Windows 建议选“**为所有用户安装**”，否则部分软件读不到。升级时请先卸载旧版，再重启终端或编辑器。

**Windows Terminal**，在 `settings.json` 的 `profiles.defaults` 中：

```json
"font": {
    "face": "Dora Code",
    "size": 12,
    "weight": 450,
    "features": { "ss11": 1 }
}
```

`features` 可省略，这里的 `ss11` 表示使用单层 `g`。

**VS Code**：

```json
"editor.fontFamily": "'Dora Code', monospace",
"editor.fontWeight": "450",
"editor.fontLigatures": true
```

需要可选样式时，把最后一行改为 `"editor.fontLigatures": "'calt', 'ss11'"`。

**JetBrains IDE**：在“编辑器 → 字体”中选择，并勾选“启用连字”。450 字重可能单独列为 `Dora Code Retina`；找不到时取消“仅显示等宽字体”。

## 自己构建

hinting 一步需要 Linux 或 WSL。

```bash
pip install -r build/requirements.txt

# fira/  : FiraCodeNerdFontMono-{Regular,Retina,Medium,Bold}.ttf（Nerd Fonts 3.5.1）
# noto/  : NotoSansCJKsc-VF.otf 与 NotoSansCJK-Regular.ttc（2.004）
# mochi/ : Mochi Mono Term v1.502 的 MochiMonoLoose-*.otf
mkdir -p b h
python3 build/build_dora.py fira noto/NotoSansCJKsc-VF.otf noto/NotoSansCJK-Regular.ttc mochi b
for f in b/*.otf; do python3 build/hint_dora.py "$f" "h/$(basename "$f")" 8; done
```

结果在 `h/`。NF 与 EN 系列由成品派生，`nf/` 放 `FiraCodeNerdFont-{Regular,Retina,Medium,Bold}.ttf`：

```bash
python3 build/variants.py h nf out
```

圆角大小由 `build/build_dora.py` 中的 `STYLES` 控制，依次为字重、外角半径、内角半径（千分之一 em）和汉字粗细；斜体倾角由 `SLANT` 控制。

## 已知限制

- 斜体中少数字母（如 `Ơ` `ď`）的右上角会略微伸进旁边一格。
- 不含韩文谚文和生僻汉字。
- `“”`、`…` 按终端规则只占 1 格，中文长文里会显得窄。
- `Ǘ` `ǘ` 这类叠加附标在小字号下较挤。
- 多行拼接用的数学括号（如 `⎛ ⎝`）会略微伸出行外，这样上下才能接上。
- 目前只在 Windows Terminal 上实际使用过，其他软件欢迎反馈。

## 授权与致谢

以 [SIL Open Font License 1.1](OFL.txt) 发布，可免费用于个人和商业用途，但不得单独出售字体文件。来源与版权明细见 [NOTICES.md](NOTICES.md)，更新记录见 [CHANGELOG.md](CHANGELOG.md)。

- [Fira Code](https://github.com/tonsky/FiraCode)：西文、连字与可选样式
- [Noto Sans CJK](https://github.com/notofonts/noto-cjk) 与 [Noto Fonts](https://github.com/notofonts)：汉字、假名与补充符号
- [Mochi Mono](https://github.com/Euphrosina/mochi-mono)：圆角算法与灵感来源
- [Nerd Fonts](https://github.com/ryanoasis/nerd-fonts)：图标
