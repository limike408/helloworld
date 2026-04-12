# -*- coding: utf-8 -*-
import re

with open(r'E:\DjangoProjects\helloworld\helloworld\myApp\templates\InfoChart.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 去掉 option 前面多余的空行
content = re.sub(r'var option;\s+option = {', 'var option;\noption = {', content)

with open(r'E:\DjangoProjects\helloworld\helloworld\myApp\templates\InfoChart.html', 'w', encoding='utf-8') as f:
    f.write(content)
print('Fixed')
