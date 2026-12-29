# 用合成数据绘制科研图

在空目录中运行示例，输出 demo.svg、demo.pdf 和 demo.png。用于实际稿件时，请换成自己的数据和误差估计。

## 柱状图

```python
import numpy as np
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

groups = ['A', 'B', 'C', 'D']
means = np.arange(1, 5) * 10
sems = np.array([1, 2, 1, 2])
x = np.arange(len(groups))

fig, ax = plt.subplots(figsize=(6, 4))
ax.bar(x, means, yerr=sems, capsize=5, width=0.6,
       color=['#999999', '#6AA8E1', '#0F4D92', '#3775BA'],
       edgecolor='black', linewidth=1.0)
ax.set_xticks(x)
ax.set_xticklabels(groups)
ax.set_ylabel('Response (%)', fontproperties=font_prop, weight='bold')

apply_phsg_style(ax)
plt.setp(ax.get_xticklabels(), fontproperties=tick_prop)
plt.setp(ax.get_yticklabels(), fontproperties=tick_prop)

fig.tight_layout()
fig.savefig('demo.svg', bbox_inches='tight')
fig.savefig('demo.pdf', bbox_inches='tight')
fig.savefig('demo.png', dpi=600, bbox_inches='tight')
```

## 验证要点

运行后核对：
1. 英文/数字是 Arial Narrow 窄体；中文若有应为雅黑。
2. 四边黑色边框齐全。
3. 刻度只在坐标轴侧（bottom/left）出现并朝内；top/right 边框可见但无刻度。
4. 无 grid。
5. 负号正常（无方块）。
6. SVG/PDF 文字可编辑（用矢量编辑器选中文字）。

## 改造成折线图

保留字体设置和样式函数，把柱状图的数据与绘图部分换成下段代码，再执行相同的导出步骤。

```python
fig, ax = plt.subplots(figsize=(6, 4))
t = np.arange(5)
mean = np.array([40, 35, 30, 25, 20])
sem  = np.array([1, 2, 1, 2, 1])
ax.plot(t, mean, '-o', color='#0F4D92', lw=2, markersize=6,
        markeredgecolor='black', label='Series A')
ax.fill_between(t, mean-sem, mean+sem, color='#0F4D92', alpha=0.15)
ax.set_xlabel('Time (h)', fontproperties=font_prop, weight='bold')
ax.set_ylabel('Response (%)', fontproperties=font_prop, weight='bold')
ax.legend(loc='upper right', frameon=False, prop=tick_prop)
apply_phsg_style(ax)
plt.setp(ax.get_xticklabels(), fontproperties=tick_prop)
plt.setp(ax.get_yticklabels(), fontproperties=tick_prop)
```

## 改造成热图（刻度向外）

```python
data = np.arange(40).reshape(5, 8)
fig, ax = plt.subplots(figsize=(7, 4))
im = ax.imshow(data, cmap='viridis', aspect='auto')
apply_phsg_style(ax, ticks_in=False)   # 色图特例：向外
plt.setp(ax.get_xticklabels(), fontproperties=tick_prop, rotation=45, ha='right')
plt.setp(ax.get_yticklabels(), fontproperties=tick_prop)
cbar = fig.colorbar(im, ax=ax)
cbar.ax.tick_params(direction='out')
cbar.ax.set_ylabel('Intensity', fontproperties=font_prop, weight='bold')
plt.setp(cbar.ax.get_yticklabels(), fontproperties=tick_prop)
```
