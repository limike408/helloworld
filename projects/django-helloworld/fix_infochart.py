# -*- coding: utf-8 -*-

with open(r'E:\DjangoProjects\helloworld\helloworld\myApp\templates\InfoChart.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 修复 mainC 图表 - 添加标题
old = '''      var option;




option = {
    tooltip: {'''

new = '''      var option;

option = {
    title: {
        text: '{{ defaultType }} 字数区间分析',
        textStyle: {
            align: 'center',
            color: '#2C3E50',
            fontSize: 16,
        },
        top: '2%',
        left: 'center',
    },
    tooltip: {'''

if old in content:
    content = content.replace(old, new)
    print('Step 1: OK')
else:
    print('Step 1: Not found')

with open(r'E:\DjangoProjects\helloworld\helloworld\myApp\templates\InfoChart.html', 'w', encoding='utf-8') as f:
    f.write(content)

print('Done!')