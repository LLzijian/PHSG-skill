# PHSG-skill 开发版

两项技能可独立使用，也可共用一份符号表，让正文、公式和图中的变量名称、字形与单位保持一致。

| 技能 | 用途 | 示例请求 |
|---|---|---|
| [phsg-figure](skills/phsg-figure/SKILL.md) | 用 Python 和 Matplotlib 绘制科研图，检查字体、刻度、图例与导出效果。 | `$phsg-figure 根据表格画三组折线图，导出 SVG 和 PNG。` |
| [phsg-writing](skills/phsg-writing/SKILL.md) | 检查 Word 论文中的中英文间距、数值与单位、符号正斜体、上下标和公式。 | `$phsg-writing 只读检查这份稿件，列出需要复核的位置。` |

## 安装与试用

把所需的技能目录复制或链接到客户端的技能根目录，确保客户端能直接找到 `phsg-figure/SKILL.md` 或 `phsg-writing/SKILL.md`。已有同名技能时，请在独立环境中试用开发版。

- 绘图需要 Matplotlib 和 NumPy。先检查 [字体设置](skills/phsg-figure/references/font-setup.md)，再运行[合成数据示例](skills/phsg-figure/references/tutorials.md)。
- 只读检查使用 Python 3 标准库。在仓库根目录运行 `python -X utf8 skills/phsg-writing/scripts/audit_docx.py input.docx --strict`。有疑点时退出码为 1，结合原文逐项复核。
- 批量生成可编辑公式需要 Windows、64 位 PowerShell 7、桌面版 Word 和 MathType 7。嵌入脚本还需要 lxml。详见 [Word 与 MathType 操作](skills/phsg-writing/references/word-mathtype.md)。

## 开发约定

每项技能从 `SKILL.md` 进入，`manifest.yaml` 列出所需文件。提交示例时使用合成数据，稿件、原始数据、导出图件和本地配置留在仓库外。

## 许可证

本项目采用 [MIT 许可证](LICENSE)。分发副本或实质性部分时请保留版权声明和许可声明。仓库不包含字体、Word 或 MathType。
