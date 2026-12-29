# Python 绘图模板

使用 Matplotlib，需要时配合 seaborn。在设置主题后运行下面的代码。中文图先确认系统可用微软雅黑，见[字体设置](../../references/font-setup.md)。

```python
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

# 部分系统把 Arial Narrow 登记为 Arial 的窄体字形。
faces = {(font.name, font.stretch) for font in fm.fontManager.ttflist}
latin = 'Arial Narrow' if any(name == 'Arial Narrow' for name, _ in faces) else 'Arial'
if latin == 'Arial' and ('Arial', 'condensed') not in faces:
    raise RuntimeError('Arial Narrow is required')
families = [latin]
if any(name == 'Microsoft YaHei' for name, _ in faces):
    families.append('Microsoft YaHei')
font_prop = fm.FontProperties(family=families, stretch='condensed', size=20, weight='bold')
tick_prop = font_prop
plt.rcParams.update({
    'font.family': families, 'font.stretch': 'condensed',
    'axes.unicode_minus': False, 'axes.grid': False,
    'svg.fonttype': 'none', 'pdf.fonttype': 42,
})

def apply_phsg_style(ax, ticks_in=True):
    for s in ['top', 'bottom', 'left', 'right']:
        ax.spines[s].set_visible(True)
        ax.spines[s].set_linewidth(1.2)
        ax.spines[s].set_color('black')
    ax.grid(False)
    ax.tick_params(direction='in' if ticks_in else 'out', which='both',
                   top=False, right=False, width=1.2, length=5)
    return ax

def save_pub_py(fig, filename, dpi=600):
    """同时导出 SVG（可编辑）、PDF（可编辑）、PNG 预览。"""
    fig.savefig(f"{filename}.svg", bbox_inches='tight')
    fig.savefig(f"{filename}.pdf", bbox_inches='tight')
    fig.savefig(f"{filename}.png", dpi=dpi, bbox_inches='tight')
```


## 最小示例

```python
fig, ax = plt.subplots(figsize=(6, 4))
ax.bar(['A', 'B', 'C'], [10, 20, 30], color=['#999999', '#3775BA', '#0F4D92'])
ax.set_ylabel('Response (%)', fontproperties=font_prop)
apply_phsg_style(ax)
plt.setp(ax.get_xticklabels() + ax.get_yticklabels(), fontproperties=tick_prop)
fig.tight_layout()
save_pub_py(fig, 'demo')
```

需要图例时调用 `ax.legend(loc='upper right', frameon=False, prop=tick_prop)`。热图用 `apply_phsg_style(ax, ticks_in=False)`，色条刻度也向外。完整示例见[教程](../../references/tutorials.md)。
