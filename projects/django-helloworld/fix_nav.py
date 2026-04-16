# -*- coding: utf-8 -*-
import os

# 侧边栏导航配置 - 6个按钮
sidebar_nav = '''          <ul class="nav">
            <li class="active ">
              <a href="/myApp/index/">
                <i class="tim-icons icon-chart-pie-36"></i>
                <p>首页</p>
              </a>
            </li>
            <li>
              <a href="/myApp/selfInfo/">
                <i class="tim-icons icon-single-02"></i>
                <p>个人信息修改</p>
              </a>
            </li>
            <li>
              <a href="/myApp/collectData/">
                <i class="tim-icons icon-book-bookmark"></i>
                <p>用户收藏</p>
              </a>
            </li>
            <li>
              <a href="/myApp/typeChart/">
                <i class="tim-icons icon-align-center"></i>
                <p>类型分析</p>
              </a>
            </li>
            <li>
              <a href="/myApp/tableData/">
                <i class="tim-icons icon-book-bookmark"></i>
                <p>小说数据浏览</p>
              </a>
            </li>
            <li>
              <a href="/myApp/InfoChart/">
                <i class="tim-icons icon-atom"></i>
                <p>小说信息分析</p>
              </a>
            </li>
          </ul>'''

# 需要处理的模板文件
templates = [
    'index.html',
    'tableData.html', 
    'collectData.html',
    'typeChart.html',
    'InfoChart.html',
    'selfInfo.html',
]

base_path = r'E:\DjangoProjects\helloworld\helloworld\myApp\templates'

for template_name in templates:
    file_path = os.path.join(base_path, template_name)
    if not os.path.exists(file_path):
        print(f'{template_name}: 文件不存在')
        continue
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 查找侧边栏中的 ul 标签并替换
    # 查找 <ul class="nav"> 到 </ul> 的内容
    
    import re
    
    # 匹配 <ul class="nav">...</ul> 模式
    pattern = r'<ul class="nav">[\s\S]*?</ul>'
    
    # 检查是否已有侧边栏导航
    if '<ul class="nav">' in content:
        # 替换整个侧边栏导航
        content = re.sub(pattern, sidebar_nav, content)
        print(f'{template_name}: 已更新侧边栏')
    else:
        # 如果没有找到，尝试其他方式
        print(f'{template_name}: 未找到侧边栏')
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)

print('\n全部完成!')