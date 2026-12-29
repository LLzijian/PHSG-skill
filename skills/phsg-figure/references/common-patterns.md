# 常见布局模式（PHSG）

## 主图 + 辅助子图

优先一个主图承载核心结论，其余小面板补充证据。

```python
fig = plt.figure(figsize=(12, 5), constrained_layout=True)
gs = fig.add_gridspec(1, 3, width_ratios=[2, 1, 1])
ax_hero = fig.add_subplot(gs[0])
ax_b1 = fig.add_subplot(gs[1])
ax_b2 = fig.add_subplot(gs[2])
for ax in (ax_hero, ax_b1, ax_b2):
    apply_phsg_style(ax)
```

## 共享 x/y 轴

多面板 x 轴一致时共享底轴，节省视线：

```python
fig, axs = plt.subplots(2, 1, figsize=(6, 6), sharex=True)
axs[0].plot(t, a)
axs[1].plot(t, b)
axs[1].set_xlabel('Time (h)', fontproperties=font_prop, weight='bold')
# 共享后只有最底子图有 x 刻度，符合预期
for ax in axs:
    apply_phsg_style(ax)
    plt.setp(ax.get_yticklabels(), fontproperties=tick_prop)
plt.setp(axs[-1].get_xticklabels(), fontproperties=tick_prop)
```

## panel label（面板小标签）

多面板用粗体小写字母/编号标在左上角内部，字体与正文一致：

```python
for ax, lbl in zip(axs, ['a', 'b', 'c']):
    ax.text(0.02, 0.97, lbl, transform=ax.transAxes,
            ha='left', va='top', fontproperties=font_prop, weight='bold')
```

## 多图例系列

一个轴上多条曲线时，传 `label=` 再统一 `legend`：

```python
for name, color, y in series:
    ax.plot(t, y, color=color, label=name)
ax.legend(loc='upper right', frameon=False, prop=tick_prop)
```

## 双 y 轴

```python
ax2 = ax.twinx()
apply_phsg_style(ax2)
ax2.tick_params(direction='in', which='both', top=False, right=True)
# twin y 轴把 y 轴放在了右边——右边现在「也是坐标轴」，故右刻度开启、朝内；其余非轴侧仍无刻度。
```

## 子图间距

用 `constrained_layout=True` 或 `fig.tight_layout()`，避免重叠。`tight_layout` 与 `savefig(bbox_inches='tight')` 配合。

## 尺寸约定

- 单栏宽约 89 mm（≈ 3.5 in），双栏约 183 mm（≈ 7.2 in）。
- 演示图与论文图都用较大字号（20–24），`figsize` 相应放大，最终导出 DPI 600。
- 高 DPI 用于位图（PNG/TIFF）；矢量（SVG/PDF）字号随缩放自适应。
