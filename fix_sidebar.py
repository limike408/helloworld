# -*- coding: utf-8 -*-
import os
import re

# 所有模板文件
templates = [
    'E:\\DjangoProjects\\helloworld\\helloworld\\myApp\\templates\\index.html',
    'E:\\DjangoProjects\\helloworld\\helloworld\\myApp\\templates\\tableData.html',
    'E:\\DjangoProjects\\helloworld\\helloworld\\myApp\\templates\\collectData.html',
    'E:\\DjangoProjects\\helloworld\\helloworld\\myApp\\templates\\typeChart.html',
    'E:\\DjangoProjects\\helloworld\\helloworld\\myApp\\templates\\InfoChart.html',
]

# URL映射
url_mapping = [
    ('./dashboard.html', '/myApp/index/'),
    ('./icons.html', '/myApp/tableData/'),
    ('./map.html', '/myApp/collectData/'),
    ('./notifications.html', '/myApp/typeChart/'),
    ('./user.html', '/myApp/InfoChart/'),
    ('./tables.html', '/myApp/selfInfo/'),
    ('./typography.html', '/myApp/logOut/'),
]

# 为 index.html 特殊处理 - 侧边栏链接
def update_index_sidebar(content):
    # 侧边栏导航更新
    replacements = [
        ('<a href="./dashboard.html">', '<a href="/myApp/index/">'),
        ('<a href="./tables.html">', '<a href="/myApp/tableData/">'),
        ('<a href="./notifications.html">', '<a href="/myApp/collectData/">'),
        ('<a href="./user.html">', '<a href="/myApp/typeChart/">'),
        ('<a href="./icons.html">', '<a href="/myApp/InfoChart/">'),
    ]
    
    for old, new in replacements:
        content = content.replace(old, new)
    
    return content

# 为其他模板添加侧边栏（如果需要的话）
def add_sidebar(content, template_name):
    # 检查是否已有侧边栏
    if 'sidebar' in content.lower() or 'navbar' in content.lower():
        return content
    
    # 添加基本的导航栏
    sidebar = '''
      <!-- Sidebar -->
      <div class="sidebar" data="blue">
        <div class="sidebar-wrapper">
          <div class="logo">
            <a href="javascript:void(0)" class="simple-text logo-mini">
              CT
            </a>
            <a href="javascript:void(0)" class="simple-text logo-normal">
              小说数据分析
            </a>
          </div>
          <ul class="nav">
            <li>
              <a href="/myApp/index/">
                <i class="tim-icons icon-chart-pie-36"></i>
                <p>首页</p>
              </a>
            </li>
            <li>
              <a href="/myApp/tableData/">
                <i class="tim-icons icon-single-02"></i>
                <p>小说数据</p>
              </a>
            </li>
            <li>
              <a href="/myApp/collectData/">
                <i class="tim-icons icon-book-bookmark"></i>
                <p>我的收藏</p>
              </a>
            </li>
            <li>
              <a href="/myApp/typeChart/">
                <i class="tim-icons icon-align-center"></i>
                <p>类型图表</p>
              </a>
            </li>
            <li>
              <a href="/myApp/InfoChart/">
                <i class="tim-icons icon-atom"></i>
                <p>信息图表</p>
              </a>
            </li>
            <li>
              <a href="/myApp/selfInfo/">
                <i class="tim-icons icon-tag"></i>
                <p>个人中心</p>
              </a>
            </li>
            <li>
              <a href="/myApp/logOut/">
                <i class="tim-icons icon-time-alarm"></i>
                <p>退出登录</p>
              </a>
            </li>
          </ul>
        </div>
      </div>
    '''
    return content

for template_path in templates:
    if not os.path.exists(template_path):
        print(f'Not found: {template_path}')
        continue
    
    with open(template_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original = content
    
    # 特别处理 index.html
    if 'index.html' in template_path:
        content = update_index_sidebar(content)
        # 同时修复 body 标签，添加侧边栏类
        if 'class="wrapper"' in content:
            content = content.replace('class="wrapper"', 'class="wrapper" data="blue"')
    
    if original != content:
        with open(template_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f'Updated: {template_path}')
    else:
        print(f'No changes: {template_path}')

print('\nDone!')