---
name: phsg-writing
description: 按 PHSG 规范撰写、修订或检查中文及英文科技论文的 Word 排版。适用于 PHSG 论文写作、校稿、中文与英文或数字混排、单位空格、公式和符号正斜体、行内上下标、独立 MathType 公式及 DOCX 交付检查。只画图时使用 phsg-figure。
---

# PHSG Writing

处理 Word 论文时先读 [五项排版规范](static/core/contract.md)。用户只要求改格式时，保留文意、数据、图件、原有批注、交叉引用、文献域和模板。撰写或润色论文时，以研究问题、方法和证据组织正文，区分观察、计算和推断。

- 中文混排遵循[空格规则与实例](references/spacing.md)。正文与数字、英文和单位相邻时紧排，数值与计量单位之间留一个普通空格。如“图1中A组每隔5 s记录一次”。同时检查图题、表格、摘要、批注和Word自动间距。
- 按[符号正斜体规则](references/symbols.md)给每种符号确定含义。对同一字母兼有多种用途的情况逐处判断。用户提供了新版规则时先核对原文。
- 修改 Word 或生成 MathType 公式时读 [Word 与 MathType 操作](references/word-mathtype.md)。先在副本上验证一个有代表性的公式。只有在源式、目标位置与数量相符后才批量嵌入。
- 用 [audit_docx.py](scripts/audit_docx.py) 对比改前、改后文件，再用 Word 将交付稿渲染并逐页检查。校样中逐式核对负号、括号、上下限、上下标和加粗斜体。报告实际完成的格式、需人工确认的符号和未能转换的位置。
- 涉及重新绘制论文图时，配合 PHSG-skill 系列的 `phsg-figure`。单纯修改 Word 排版时，保留原图。
