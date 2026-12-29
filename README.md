# 可控的复杂性

> 软件工程的方法、机制与品位 —— 从需求到架构，从门禁到品位

《可控的复杂性》是一本写给已经写过一些代码、并被“改不动”困扰过的工程师的书。全书不按工具或语言组织，而按“问题的形状”组织：从意图、规格与实现的缺口出发，讨论边界、接缝、时间与重算，再到门禁、交付、供应链与智能体协作，最后回到不可外包的取舍与品位。

全书共五部二十一章、结语与致谢、四篇附录、23 幅概念图，约 7.9 万汉字。

## 全书结构

**关于本书：复杂度治理的四个 Level · 前言**

- **第一部　问题**（复杂性为什么不会消失）
  - 第 1 章　逻辑制品：软件为什么并不“软”
  - 第 2 章　缺口：意图、规格与实现
  - 第 3 章　复杂性的解剖：本质与附带
  - 第 4 章　债务的动力学：需求如何撕裂结构
- **第二部　规格**（把意图变成可验收的约束）
  - 第 5 章　可验收的意图：规格的写法
  - 第 6 章　验证优先：让对错可判定
  - 第 7 章　演进式交付：最小可用与两次实现
  - 第 8 章　可追溯：把依赖关系显式化
- **第三部　结构**（用约束减少出错的形状）
  - 第 9 章　架构：设计一片解空间
  - 第 10 章　边界：信息隐藏与变化传播
  - 第 11 章　接缝：分层、契约与抽象
  - 第 12 章　时间：状态、事件与历史
  - 第 13 章　重算：从状态一致到计算正确
- **第四部　工程**（把规范变成可证伪的机制）
  - 第 14 章　变更的原子性：版本控制的第一性原理
  - 第 15 章　门禁：把规范固化成机制
  - 第 16 章　质量的谱系：从测试到证明
  - 第 17 章　交付：可验证的发布与渐进的运维
  - 第 18 章　供应链：依赖、许可与信任
- **第五部　主体**（判定、授权与不可外包的品位）
  - 第 19 章　智能体：当实现变得便宜
  - 第 20 章　组织与品位：复杂性的社会面
  - 第 21 章　取舍：值不值得做，谁来负责

**结语　三条可以带走的判断 · 致谢**

**附录**

- 附录 A　方法索引（全书方法触发索引；行业标准解法交叉对照）
- 附录 B　可运行的练习（B1–B7 完整脚本；B8–B19 五分钟检查）
- 附录 C　样本索引（C.1 公开样本；C.2 样本与方法；C.3 S 样本索引）
- 附录 D　两张可填写的清单

## 在线阅读与 PDF

- 出版级 PDF：[pdf/controllable-complexity.pdf](pdf/controllable-complexity.pdf)（B5 开本 176×250 mm，177 页；宋体正文、奇偶页眉、三级点线目录与 PDF 书签、23 幅概念图，字体全部嵌入）
- 在线阅读器（随作者门户发布）：<https://www.superhubs.cn/book.html>

## 仓库内容

本仓库只包含书稿及排版所需文件，不包含任何项目代码或门户代码。

```text
book.md                        书稿正文（Markdown 源，GFM）
assets/figures/                23 幅概念图（1920px PNG）
typst/template.typ             Typst 出版样式模板（B5、镜像页边距、页眉页脚、样本框、三线表）
typst/main.typ                 由 book.md 生成的 Typst 正文源
typst/toc-data.typ             目录条目与锚点数据
pdf/controllable-complexity.pdf 出版级 PDF
tools/build_pdf.py             由 book.md 重建 Typst 源并编译 PDF 的脚本
```

## 重新构建 PDF

依赖 `pandoc >= 3.1` 与 `typst >= 0.13`（macOS：`brew install typst`）。排版使用 macOS 系统字体 `Songti SC` / `PingFang SC` / `Kaiti SC` / `Menlo` 及 Typst 内置 `Libertinus Serif`，在非 macOS 环境重新排版时需替换对应字体或安装同名字体。

```bash
# 从 book.md 重新生成 Typst 源并编译 PDF
python3 tools/build_pdf.py

# 或直接编译仓库中已生成的 Typst 源（插图位于 ../assets/figures/，需 --root ..）
cd typst
typst compile --root .. main.typ ../pdf/controllable-complexity.pdf --pdf-standard 1.7
```

## License

Licensed under the **MIT + NO CLAUDE License (MITNC-1.0)** — see [LICENSE](LICENSE).

- SPDX identifier: `LicenseRef-MITNC-1.0`
- MIT-style permissive terms for everyone except Anthropic, PBC, its affiliates, and Claude / Claude Code / ClaudeBot, which are excluded from the license grant (applies to the manuscript, PDF, Typst source and all other files in this repository).
- Because of the party exclusion, MITNC-1.0 is source-available and not OSI-approved open source.
