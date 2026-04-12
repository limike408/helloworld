# -*- coding: utf-8 -*-
import os

base_path = r'E:\DjangoProjects\helloworld\helloworld\myApp\templates'
css_link = '  <link href="/static/assets/css/lake-theme.css" rel="stylesheet" />'

templates = [
    'tableData.html',
    'collectData.html',
    'typeChart.html',
    'InfoChart.html',
    'selfInfo.html',
]

for template_name in templates:
    file_path = os.path.join(base_path, template_name)
    if not os.path.exists(file_path):
        print(f'{template_name}: not found')
        continue
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否已经有 lake-theme
    if 'lake-theme.css' in content:
        print(f'{template_name}: already has theme')
        continue
    
    # 在 demo.css 后面插入
    if 'demo.css' in content:
        content = content.replace(
            '<link href="/static/assets/demo/demo.css" rel="stylesheet" />',
            '<link href="/static/assets/demo/demo.css" rel="stylesheet" />\n  <link href="/static/assets/css/lake-theme.css" rel="stylesheet" />'
        )
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f'{template_name}: done')
    else:
        # 在 </head> 前插入
        content = content.replace(
            '</head>',
            css_link + '\n</head>'
        )
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f'{template_name}: done (before </head>)')

print('\nAll done!')