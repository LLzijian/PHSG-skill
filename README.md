# PHSG-skill 开发版

三项技能可独立使用，分别用于设计研究方法、绘制科研图和检查论文排版。绘图和写作可共用一份符号表，让正文、公式和图中的变量名称、字形与单位保持一致。

| 技能 | 用途 | 示例请求 |
|---|---|---|
| [PHSG-brainstorm](skills/phsg-brainstorm/SKILL.md) | 提出不同研究假设，核对相近工作，设计能区分假设的实验。 | `$phsg-brainstorm 同一现象有哪些不同解释？怎样用一次低成本测量区分它们？` |
| [phsg-figure](skills/phsg-figure/SKILL.md) | 用 Python 和 Matplotlib 绘制科研图，检查字体、刻度、图例与导出效果。 | `$phsg-figure 根据表格画三组折线图，导出 SVG 和 PNG。` |
| [phsg-writing](skills/phsg-writing/SKILL.md) | 检查 Word 论文中的中英文间距、数值与单位、符号正斜体、上下标和公式。 | `$phsg-writing 只读检查这份稿件，列出需要复核的位置。` |

## 安装与试用

把 `skills/` 下所需的技能目录完整复制或链接到客户端的技能根目录，确保客户端能直接找到 `<技能名>/SKILL.md`。已有同名技能时，请在独立环境中试用开发版。

- 科研头脑风暴无需安装 Python 包。多智能体独立提案需要客户端支持新建不继承对话的会话。单会话也可做多视角分析。核实论文需要检索工具或用户提供原文。
- 绘图需要 Matplotlib 和 NumPy。先检查 [字体设置](skills/phsg-figure/references/font-setup.md)，再运行[合成数据示例](skills/phsg-figure/references/tutorials.md)。
- 只读检查使用 Python 3 标准库。在仓库根目录运行 `python -X utf8 skills/phsg-writing/scripts/audit_docx.py input.docx --strict`。有疑点时退出码为 1，结合原文逐项复核。
- 批量生成可编辑公式需要 Windows、64 位 PowerShell 7、桌面版 Word 和 MathType 7。嵌入脚本还需要 lxml。详见 [Word 与 MathType 操作](skills/phsg-writing/references/word-mathtype.md)。

## 用 PHSG-brainstorm 设计研究方法

在仓库根目录运行以下命令之一，将技能链接到已有的 `~/.agents/skills` 目录。重新打开会话后用 `$phsg-brainstorm` 调用。

```powershell
# Windows PowerShell
New-Item -ItemType Junction -Path "$HOME/.agents/skills/phsg-brainstorm" -Target (Resolve-Path ./skills/phsg-brainstorm).Path
```

```sh
# macOS / Linux
ln -s "$PWD/skills/phsg-brainstorm" "$HOME/.agents/skills/phsg-brainstorm"
```

试试这个虚构问题。

> $phsg-brainstorm 仪器读数连续一周升高。我们怀疑样品发生了变化，但每天只能多测一次。请独立提出不同解释，给出各自的预测，设计一次最有区分力的验证。先不运行实验。

主持人保留研究历史，先让提案者围绕相同的观测与约束独立构思，再对照既有研究和反例筛选。比如，样品变化和仪器漂移都能解释上升趋势，穿插测量稳定的参考样可以让两种解释给出不同预测。详见[研究者分工](skills/phsg-brainstorm/references/roles.md)和[合成示例与判断依据](skills/phsg-brainstorm/references/evidence.md)。

设计参考了 [Google EGM](https://github.com/google/elephant-goldfish-model/tree/main/skills/egm-brainstorm) 的独立评审、[NoviScl AI-Researcher](https://github.com/NoviScl/AI-Researcher) 的提案去重与相近论文比对，以及 [Sakana AI Scientist](https://github.com/SakanaAI/AI-Scientist/blob/main/ai_scientist/generate_ideas.py) 在资源约束下构思实验的做法。PHSG-brainstorm 按机制与可观测预测比较方案，可独立使用。

## 开发约定

每项技能从 `SKILL.md` 进入，`manifest.yaml` 列出所需文件。提交示例时使用合成数据，稿件、原始数据、导出图件和本地配置留在仓库外。

## 许可证

本项目采用 [MIT 许可证](LICENSE)。分发副本或实质性部分时请保留版权声明和许可声明。仓库不包含字体、Word 或 MathType。
