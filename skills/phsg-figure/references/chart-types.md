# 图表类型配方（PHSG 风格）

每种图表类型都应用 `apply_phsg_style(ax)`，文本元素都用 `fontproperties=font_prop, weight='bold'`。字号经 FontProperties 的 size 设置，不经 fontsize（见 `font-setup.md`）。

## 柱状图（组间比较）

以下数值均为合成示例。运行前先加载 [Python 模板](../static/fragments/python.md)中的字体和样式函数。

```python
import numpy as np
fig, ax = plt.subplots(figsize=(6, 4))
groups = ['A', 'B', 'C']
means = [10, 20, 30]
sems  = [1, 2, 1]
x = np.arange(len(groups))
bars = ax.bar(x, means, yerr=sems, capsize=5, width=0.6,
              color=['#999999', '#3775BA', '#0F4D92'],
              edgecolor='black', linewidth=1.0)
ax.set_xticks(x)
ax.set_xticklabels(groups)
ax.set_ylabel('Response (%)', fontproperties=font_prop, weight='bold')
apply_phsg_style(ax)
plt.setp(ax.get_xticklabels(), fontproperties=tick_prop)
plt.setp(ax.get_yticklabels(), fontproperties=tick_prop)
# 误差棒说明：yerr=SEM，n 与检验写在图注
```

显著性标注（可选）：

```python
def sig_bar(ax, x1, x2, y, text):
    ax.plot([x1, x1, x2, x2], [y, y*1.02, y*1.02, y], lw=1, color='black')
    ax.text((x1+x2)/2, y*1.03, text, ha='center', va='bottom',
            fontproperties=font_prop)
```

## 折线图（时间趋势）

展示响应随时间的变化。

```python
fig, ax = plt.subplots(figsize=(6, 4))
t = np.array([0, 1, 2, 3, 4])
mean = np.array([40, 35, 30, 25, 20])
sem  = np.array([1, 2, 1, 2, 1])
ax.plot(t, mean, '-o', color='#0F4D92', lw=2, markersize=6,
        label='Series A', markeredgecolor='black')
ax.fill_between(t, mean-sem, mean+sem, color='#0F4D92', alpha=0.15)
ax.set_xlabel('Time (h)', fontproperties=font_prop, weight='bold')
ax.set_ylabel('Response (%)', fontproperties=font_prop, weight='bold')
ax.legend(loc='upper right', frameon=False, prop=tick_prop)
apply_phsg_style(ax)
plt.setp(ax.get_xticklabels(), fontproperties=tick_prop)
plt.setp(ax.get_yticklabels(), fontproperties=tick_prop)
```

## 散点图（相关性 / 单点）

```python
fig, ax = plt.subplots(figsize=(5, 5))
ax.scatter(x, y, s=40, c='#3775BA', edgecolors='black', linewidths=0.8, alpha=0.85)
ax.set_xlabel('Time (min)', fontproperties=font_prop, weight='bold')
ax.set_ylabel('Response (%)', fontproperties=font_prop, weight='bold')
apply_phsg_style(ax)
```

## 热图（刻度向外特例）

```python
fig, ax = plt.subplots(figsize=(6, 4))
im = ax.imshow(data, cmap='viridis', aspect='auto')
ax.tick_params(direction='out', which='both')   # 色图特例：向外
ax.set_xticks(np.arange(data.shape[1]))
ax.set_xticklabels(col_labels)
ax.set_yticks(np.arange(data.shape[0]))
ax.set_yticklabels(row_labels)
plt.setp(ax.get_xticklabels(), fontproperties=tick_prop, rotation=45, ha='right')
plt.setp(ax.get_yticklabels(), fontproperties=tick_prop)
cbar = fig.colorbar(im, ax=ax)
cbar.ax.tick_params(direction='out')
cbar.ax.set_ylabel('Intensity', fontproperties=font_prop, weight='bold')
plt.setp(cbar.ax.get_yticklabels(), fontproperties=tick_prop)
# 热图仍保持四边边框（apply_phsg_style 的边框部分）
for s in ['top','bottom','left','right']:
    ax.spines[s].set_visible(True)
ax.grid(False)
```

## 箱线图（分布）

```python
ax.boxplot(data_by_group, patch_artist=True,
           boxprops=dict(facecolor='#3775BA', edgecolor='black'),
           medianprops=dict(color='black'),
           whiskerprops=dict(color='black'),
           capprops=dict(color='black'),
           flierprops=dict(marker='o', markerfacecolor='black', markersize=3))
```

## Lissajous 图（两路周期信号）

```python
fig, ax = plt.subplots(figsize=(5, 5))
ax.plot(signal_x, signal_y, color='#0F4D92', lw=1.2)
ax.fill(signal_x, signal_y, color='#0F4D92', alpha=0.3)
ax.set_xlabel('Signal X (V)', fontproperties=font_prop, weight='bold')
ax.set_ylabel('Signal Y (V)', fontproperties=font_prop, weight='bold')
apply_phsg_style(ax)
```

## 配色（克制语义）

- 中性族（对照/背景）：`#999999` 灰。
- 信号族：`#0F4D92` 深蓝（主信号）、`#3775BA` 中蓝（次信号）、`#6AA8E1` 浅蓝。
- 方向/强调：绿 `#2E8B57` 增、红 `#C0392B` 减，仅用于增益/下降提示。
- 一个图最多一个中性族 + 一个信号族 + 一个强调色。
