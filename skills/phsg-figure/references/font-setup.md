# 字体设置

英文和数字用 Arial Narrow，中文用 Microsoft YaHei（微软雅黑）。[Python 模板](../static/fragments/python.md)按系统登记的字族和宽度选择字体。中文图先检查 `'Microsoft YaHei' in families`。字体缺失时先说明缺少哪种字体，再按用户提供的字体文件或同意的替代方案处理。

## 核对实际字体

使用 `fm.findfont(font_prop, fallback_to_default=False)` 查看西文字体文件。若文件已存在但尚未被识别，可先用 `fm.fontManager.addfont(font_path)` 注册，再执行模板。混排文本用字族列表，避免用 `fname` 把全部字符限定到一个字体文件。

## 设置刻度与图例

```python
tick_prop = font_prop.copy()
tick_prop.set_size(18)
plt.setp(ax.get_xticklabels() + ax.get_yticklabels(), fontproperties=tick_prop)
ax.set_xlabel('时间 (s)', fontproperties=font_prop)
ax.legend(loc='upper right', frameon=False, prop=tick_prop)
```

用 FontProperties 统一控制字号和字重，避免同时传入多套字号。检查输出中的中文、负号和单位。SVG 保留文本时，在查看设备上也要检查字体是否被替换。
