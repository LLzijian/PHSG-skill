# Word 与 MathType 操作

## 先检查源文件

工作前保留原稿。记录正文、表格、题注、图片、批注、书签、引用域及公式的位置。将每个独立公式的结构与编号对应，确定哪些符号是变量、矢量或名称。所有示例命令都在技能根目录运行，换成任务的真实路径，输出使用新文件名。

```powershell
python -X utf8 scripts/audit_docx.py input.docx
```

审核脚本只读，使用 Python 标准库。支持 `--json` 输出可检索的清单、`--units mTorr kcps` 补充单位和 `--strict` 在有疑点时返回非零状态。`chinese_spacing`定位中文混排多余空格，`unit_spacing`定位数字与单位之间缺少空格、多个空格或非标准空格。脚本合并同段可见文字再查，能跨字体、上下标、超链接和域结果识别相邻字符。重复空格、化学式或型号均需结合原文判断。脚本只检查可读文本和结构，不能代替公式语义、图中文字和最终版面的检查。

## 正文与行内符号

- 按[中文混排规则](spacing.md)逐段核对空格。检查实际文本和Word的中西文、中数字自动间距，标题和编号采用模板的段落与标签设置。

- 在 Word 中直接输入普通字符。选中角标部分使用“字体”中的上标或下标，输入结束即恢复基线。其他文字继承原段落格式。连续的负指数须把负号和数字一起设为上标。
- 批量处理 DOCX 时用独立的 `w:r` 表示不同字体。用 `w:i` 和 `w:b` 控制斜体与粗体，用 `w:vertAlign` 的 `subscript` 或 `superscript` 控制原生角标。行首、行尾的普通空格保留 `xml:space="preserve"`。保留文字所在的批注范围、书签、超链接和域边界，禁止覆盖整段纯文本。
- 例如，最大速度用斜体字母 v 加正体下标 max。速度矢量用粗斜体 u。面积单位用正体 m 加正体上标 2。二氧化氮用正体 NO 加正体下标 2。表示同一物理量的行内文字与独立公式应一致。

## 独立公式

优先使用已安装的 MathType 桌面版，在 Word 的 MathType 选项卡插入独立公式，或使用已验证的本地工作流。先用复杂样式试一条，确认有可编辑对象、完整预览和正确字形，再处理余下公式。

### 可选的 Windows 批量流程

适用环境为 Windows、64 位 PowerShell 7、Microsoft Word 桌面版和可正常使用的 MathType 7 桌面版。脚本使用本机 MathType 安装目录内的 Word 集成组件。为避免输入串入公式，运行期间不要在临时出现的 MathType 编辑窗口键入内容。无需修改全局偏好或允许文档宏。

1. 准备 UTF-8 JSON 数组。每项为 `{"type":"tex","value":"..."}` 或 `{"type":"mathml","value":"..."}`。示例见 [example-equations.json](example-equations.json)。依源公式顺序逐个录入。MathML 可用 `mathvariant="bold-italic"` 明确指定矢量，用 `normal` 标明微分、自然对数底和描述性下标。
2. 运行 [new_mathtype_bank.ps1](../scripts/new_mathtype_bank.ps1)，用 Word 和 MathType 生成新的临时公式文档和同名 PDF。它不会更改论文，不能把转换次数当作校验结果。
3. 检查 PDF 的每一个符号、括号、积分边界、上下标、分数线和根号范围。部分桌面版会把 U+27E8、U+27E9 显示成问号，可试 U+2329、U+232A 的运算符节点，或用 TeX 的 `\langle` 和 `\rangle` 后重新校样。粗体与粗斜体应分别核对。
4. 列式原来为 Word 内置公式时，用 [embed_mathtype.py](../scripts/embed_mathtype.py) 将已核实的 MathType 对象及对应预览嵌回副本。它需要 Python 和 lxml。默认检测段落样式 ID 为 Equation、含一条直接公式的正文段落。可用 `--style` 指定其他样式 ID，或用 `--paragraphs 12 25` 明确指定不计表内段落的正文序号，从 1 开始。脚本不猜公式位置，匹配数不符时停止。必要时用 `--select 1 3` 从已核对的公式文档中选取对象。每次使用一份自己生成并信任的本地公式文档。
5. 公式编号和对齐制表位留在 Word 段落内。已有的 SEQ、REF 域和书签应继续有效。若模板的正文字号小于公式默认字号，按实测字号比例选择 `--scale`，保持宽高比。新写文稿可从已检查的公式文档中复制可编辑对象到目标段落。逐个确认对象可由 MathType 编辑。

```powershell
pwsh.exe -NoProfile -STA -File scripts/new_mathtype_bank.ps1 -InputFile references/example-equations.json -OutputFile math-bank.docx
python -X utf8 scripts/embed_mathtype.py inline-ready.docx math-bank.docx reviewed.docx
python -X utf8 scripts/audit_docx.py reviewed.docx --expect-mathtype 2 --strict
```

示例按两条独立公式核对，实际使用时换成对应数量。内置公式转为普通行内文字需要先按含义处理，嵌入脚本只处理选定的独立公式。若未安装 MathType 或对象不可编辑，保留原有可编辑源式，说明尚缺的条件和公式范围。不要把图片、改写 ProgID 或仅有缓存的对象当成完成。

## 交付前

- 用 Word 只读打开新稿，更新必要的图、表、式编号和交叉引用。核对正文、标点与数量不变，检查批注和文献管理器域。检查隐藏修订后实际打印效果。
- 核对每个 MathType 对象有原生数据和预览，逐式比对源式。校样重点看希腊字母、减号、粗斜体、角标与行高。非预期的小方框或问号一律追查来源。
- 按页检查单位未被孤立到下一行，数字和单位间正好一个普通空格。
- 工具依据可查 [MathType 桌面版说明](https://docs.wiris.com/mathtype-7/mathtype-7-overview)、[Word 集成说明](https://docs.wiris.com/using-mathtype-other-applications-and-websites/mathtype-7-with-microsoft-office-2016-or-later)。本地接口可用性会随安装版本变化。
