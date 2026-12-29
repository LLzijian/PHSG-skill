---
name: phsg-figure
description: 用 Python 和 Matplotlib 创建、修改或审阅 PHSG 风格的科研图。适用于论文配图、多面板布局、柱状图、折线图、散点图、热图和 SVG、PDF、PNG 导出。
---

# PHSG Figure

1. 根据[设计原则](static/core/stance.md)明确图要回答的问题、数据来源、各子图的作用和最终成图尺寸。
2. 按[绘图规范](static/core/contract.md)检查字体、刻度、四边边框、图例和网格。使用 [Python 模板](static/fragments/python.md)设置样式并导出。修改现有图时保留原数据和计算过程。
3. 按 [manifest.yaml](manifest.yaml) 中的条件查阅相应示例。需要独立脚本时使用[完整示例](references/tutorials.md)。
4. 交付前按[检查表](references/qa-contract.md)复核成图、统计说明和导出文件。说明缺失的字体或数据，以及会影响读图的调整。
