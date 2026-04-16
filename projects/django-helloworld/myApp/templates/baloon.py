# -*- coding: utf-8 -*-
"""
动态气泡图 (Animated Bubble Chart)
使用 Plotly Express 的 gapminder 数据集展示各国人均GDP、预期寿命与人口的关系。
气泡大小 = 人口，气泡颜色 = 大洲，X轴 = 人均GDP，Y轴 = 预期寿命，动画帧 = 年份。
运行后自动在浏览器中打开交互式图表，支持播放/暂停、悬停查看详情。
"""

import plotly.express as px
import webbrowser
import os

# 1. 加载内置数据集 gapminder（包含国家、年份、人均GDP、预期寿命、人口、大洲）
df = px.data.gapminder()

# 2. 创建动态气泡图
fig = px.scatter(
    df,
    x="gdpPercap",          # X轴：人均GDP
    y="lifeExp",            # Y轴：预期寿命
    size="pop",             # 气泡大小：人口
    color="continent",      # 气泡颜色：大洲
    hover_name="country",   # 悬停显示国家名称
    log_x=True,             # X轴对数刻度（因GDP分布范围广）
    size_max=60,            # 最大气泡直径（像素）
    range_x=[200, 60000],   # X轴范围
    range_y=[25, 90],       # Y轴范围
    animation_frame="year", # 动画帧：年份
    animation_group="country",
    title="世界各国动态气泡图 (1952-2007)<br>人均GDP vs 预期寿命 | 气泡大小=人口"
)

# 3. 调整布局，提升可读性
fig.update_layout(
    template="plotly_dark",          # 深色主题，更炫酷
    xaxis_title="人均GDP (美元，对数刻度)",
    yaxis_title="预期寿命 (岁)",
    font=dict(family="Arial, sans-serif", size=12, color="white"),
    hoverlabel=dict(bgcolor="black", font_size=12, font_family="monospace"),
    updatemenus=[
        dict(
            type="buttons",
            showactive=False,
            buttons=[
                dict(label="播放",
                     method="animate",
                     args=[None, {"frame": {"duration": 500, "redraw": True},
                                  "fromcurrent": True, "transition": {"duration": 300}}]),
                dict(label="暂停",
                     method="animate",
                     args=[[None], {"frame": {"duration": 0, "redraw": False},
                                    "mode": "immediate", "transition": {"duration": 0}}])
            ]
        )
    ]
)

# 4. 优化动画帧的滑动条样式
fig.update_layout(
    sliders=[{
        "active": 0,
        "yanchor": "top",
        "xanchor": "left",
        "currentvalue": {
            "font": {"size": 16, "color": "white"},
            "prefix": "年份：",
            "visible": True,
            "xanchor": "right"
        },
        "transition": {"duration": 300, "easing": "cubic-in-out"},
        "pad": {"b": 10, "t": 50},
        "len": 0.9,
        "x": 0.1,
        "y": 0
    }]
)

# 5. 保存为 HTML 文件，并自动在浏览器中打开
html_file = "dynamic_bubble_chart.html"
fig.write_html(html_file)

# 获取文件的绝对路径，并用默认浏览器打开
file_path = "file://" + os.path.abspath(html_file)
webbrowser.open(file_path)

print(f"✅ 动态气泡图已生成！\n文件保存在：{os.path.abspath(html_file)}\n浏览器应自动打开，如未打开请手动访问上述路径。")