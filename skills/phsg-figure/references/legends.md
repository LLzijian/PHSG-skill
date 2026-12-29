# 图例（PHSG）

PHSG 规则：图例优先放**图片内部右上角**，**无边框**。

## 标准写法

```python
ax.legend(loc='upper right', frameon=False, prop=tick_prop)
```

- `loc='upper right'`：图内右上角。
- `frameon=False`：无边框，无背景框。
- `prop=tick_prop`：图例文字走 Arial Narrow（带 size 的 FontProperties，见 `font-setup.md`）。

## 退让策略

右上角与数据点/误差棒严重重叠时退让。优先级：

1. `loc='upper left'`（图内左上角）
2. `loc='best'`（matplotlib 自动选少重叠处）
3. `loc='lower right'` / `loc='lower left'`

退让时在交付说明里注明：「图例退至左上，因右上与 A 组误差棒重叠」。

**不要**退到图外（`bbox_to_anchor=(1.02, 1)` 之类）。PHSG 要求图例在图内。

## 直接标签替代

类别在 x 轴上空间固定（如柱状图按组排列）时，可不用图例，直接在柱顶标组名，更省视线：

```python
for x, y, lbl in zip(xs, ys, labels):
    ax.text(x, y, lbl, ha='center', va='bottom',
            fontproperties=font_prop, weight='bold')
```

但若多系列共存于同一 x 位置（分组柱、多条折线），仍需图例区分系列，此时用图内右上角无边框图例。

## colorbar 不算图例

colorbar 是色阶说明，默认贴在图右侧；PHSG 不要求它进图内，保持 colorbar 在图外右侧即可，刻度向外（见 `axes-spines.md` 热图特例）。

## 隐藏图例标题（可选）

```python
ax.legend(loc='upper right', frameon=False, prop=tick_prop, title='')
# 或不传 label 让图例为空；需要图例时给 plot 传 label= 再 legend()
```

## 多面板共享图例

多面板且共享同一系列含义时，只在主图或最右上角的一个子图画一次图例，其余子图不重复：
```python
axs[0].legend(loc='upper right', frameon=False, prop=tick_prop)
# axs[1:] 不再调用 legend
```
