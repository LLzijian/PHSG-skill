# 坐标轴刻度与边框（PHSG）

PHSG 要求：四边边框齐全、刻度只在坐标轴侧(b=bottom/l=left)且朝内、无 grid；热图特例刻度向外。

## 四边边框

显式打开四条边框，避免主题覆盖样式。

```python
for spine in ['top', 'bottom', 'left', 'right']:
    ax.spines[spine].set_visible(True)
```

或全局 rcParams：

```python
plt.rcParams['axes.spines.top'] = True
plt.rcParams['axes.spines.right'] = True
plt.rcParams['axes.spines.bottom'] = True
plt.rcParams['axes.spines.left'] = True
```

可统一边框线宽与颜色：

```python
for spine in ax.spines.values():
    spine.set_linewidth(1.2)
    spine.set_color('black')
```

## 刻度只在坐标轴侧、且朝内

PHSG 规则：**只有坐标轴所在的边带刻度**。标准子图 x 轴在 `bottom`、y 轴在 `left`，所以刻度只在 bottom/left；top/right 两边**只显示边框、不带刻度**。

```python
ax.tick_params(direction='in', which='both', top=False, right=False)
```

- `direction='in'`：主刻度朝内。
- `which='both'`：主刻度+次刻度都朝内。
- `top=False, right=False`：顶/右两边有边框但**不显示刻度**，刻度只在坐标轴侧（bottom/left）。
- 若某个轴通过 `ax.xaxis.tick_top()` / `ax.yaxis.tick_right()` 移到了顶/右边，则刻度自动跟随到该侧，另一侧保持无刻度——这正是「除非它也是坐标轴」的情形。

全局（注意 top/right 关掉）：

```python
plt.rcParams['xtick.direction'] = 'in'
plt.rcParams['ytick.direction'] = 'in'
plt.rcParams['xtick.top'] = False
plt.rcParams['ytick.right'] = False
```

## 热图/色图特例：刻度向外

`imshow`/`pcolormesh`/`hexbin` 等绘制的色图内部有颜色填充，朝内的刻度线会与色块冲突，刻度可向外：

```python
im = ax.imshow(data, cmap='viridis', aspect='auto')
ax.tick_params(direction='out', which='both')   # 仅热图轴特例

cbar = fig.colorbar(im, ax=ax)
cbar.ax.tick_params(direction='out')
```

判断标准：绘图区是否被数据色块填满。填满 → 向外；普通折线/柱/散图轴留白 → 朝内。

## 无 grid

```python
plt.rcParams['axes.grid'] = False
ax.grid(False)   # 显式再关一次，防止 seaborn 等主题默认开 grid
```

若用 seaborn：

```python
sns.set_style('white')        # 无 grid 的主题
# 不要用 sns.set_style('whitegrid') 或 'darkgrid'
```

seaborn 主题会改 rcParams，调用 seaborn 后应重新设置 PHSG 的字体、边框、刻度参数，或在 seaborn 调用后显式 `apply_phsg_style(ax)`。

## 次刻度（可选）

若需要次刻度增加可读性，次刻度同样朝内：

```python
from matplotlib.ticker import AutoMinorLocator
ax.xaxis.set_minor_locator(AutoMinorLocator())
ax.yaxis.set_minor_locator(AutoMinorLocator())
ax.tick_params(which='minor', direction='in', length=3)
ax.tick_params(which='major', direction='in', length=5)
```

## 完整风格应用片段

```python
def apply_phsg_style(ax, ticks_in=True):
    for s in ['top', 'bottom', 'left', 'right']:
        ax.spines[s].set_visible(True)
        ax.spines[s].set_linewidth(1.2)
    ax.grid(False)
    direction = 'in' if ticks_in else 'out'
    ax.tick_params(direction=direction, which='both', top=False, right=False,
                   width=1.2, length=5)
    # 字号通过 fontproperties 设置，见 font-setup.md
    return ax
```
