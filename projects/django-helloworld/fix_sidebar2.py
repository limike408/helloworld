# -*- coding: utf-8 -*-
import os
import re

# 读取模板文件
template_path = r'E:\DjangoProjects\helloworld\helloworld\myApp\templates\tableData.html'

with open(template_path, 'r', encoding='utf-8') as f:
    content = f.read()

# 替换侧边栏链接
replacements = [
    ('<a href="./dashboard.html">', '<a href="/myApp/index/">'),
    ('<a href="./icons.html">', '<a href="/myApp/tableData/">'),
    ('<a href="./map.html">', '<a href="/myApp/collectData/">'),
    ('<a href="./notifications.html">', '<a href="/myApp/typeChart/">'),
    ('<a href="./user.html">', '<a href="/myApp/InfoChart/">'),
    ('<a href="./tables.html">', '<a href="/myApp/selfInfo/">'),
    ('<a href="./typography.html">', '<a href="/myApp/logOut/">'),
    ('<a href="./rtl.html">', '<a href="/myApp/logOut/">'),
    ('<a href="./upgrade.html">', '<a href="/myApp/logOut/">'),
]

count = 0
for old, new in replacements:
    if old in content:
        content = content.replace(old, new)
        count += 1

print(f'tableData.html: 替换了 {count} 个链接')

# 保存
with open(template_path, 'w', encoding='utf-8') as f:
    f.write(content)

# 处理其他模板
templates = {
    'collectData.html': [
        ('<a href="./dashboard.html">', '<a href="/myApp/index/">'),
        ('<a href="./icons.html">', '<a href="/myApp/tableData/">'),
        ('<a href="./map.html">', '<a href="/myApp/collectData/">'),
        ('<a href="./notifications.html">', '<a href="/myApp/typeChart/">'),
        ('<a href="./user.html">', '<a href="/myApp/InfoChart/">'),
        ('<a href="./tables.html">', '<a href="/myApp/selfInfo/">'),
        ('<a href="./typography.html">', '<a href="/myApp/logOut/">'),
        ('<a href="./rtl.html">', '<a href="/myApp/logOut/">'),
        ('<a href="./upgrade.html">', '<a href="/myApp/logOut/">'),
    ],
    'typeChart.html': [
        ('<a href="./dashboard.html">', '<a href="/myApp/index/">'),
        ('<a href="./icons.html">', '<a href="/myApp/tableData/">'),
        ('<a href="./map.html">', '<a href="/myApp/collectData/">'),
        ('<a href="./notifications.html">', '<a href="/myApp/typeChart/">'),
        ('<a href="./user.html">', '<a href="/myApp/InfoChart/">'),
        ('<a href="./tables.html">', '<a href="/myApp/selfInfo/">'),
        ('<a href="./typography.html">', '<a href="/myApp/logOut/">'),
        ('<a href="./rtl.html">', '<a href="/myApp/logOut/">'),
        ('<a href="./upgrade.html">', '<a href="/myApp/logOut/">'),
    ],
    'InfoChart.html': [
        ('<a href="./dashboard.html">', '<a href="/myApp/index/">'),
        ('<a href="./icons.html">', '<a href="/myApp/tableData/">'),
        ('<a href="./map.html">', '<a href="/myApp/collectData/">'),
        ('<a href="./notifications.html">', '<a href="/myApp/typeChart/">'),
        ('<a href="./user.html">', '<a href="/myApp/InfoChart/">'),
        ('<a href="./tables.html">', '<a href="/myApp/selfInfo/">'),
        ('<a href="./typography.html">', '<a href="/myApp/logOut/">'),
        ('<a href="./rtl.html">', '<a href="/myApp/logOut/">'),
        ('<a href="./upgrade.html">', '<a href="/myApp/logOut/">'),
    ],
}

base_path = r'E:\DjangoProjects\helloworld\helloworld\myApp\templates'

for template_name, repl_list in templates.items():
    file_path = os.path.join(base_path, template_name)
    if not os.path.exists(file_path):
        print(f'{template_name}: 文件不存在')
        continue
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    count = 0
    for old, new in repl_list:
        if old in content:
            content = content.replace(old, new)
            count += 1
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f'{template_name}: 替换了 {count} 个链接')

print('\n全部完成!')