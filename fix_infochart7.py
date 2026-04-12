# -*- coding: utf-8 -*-

with open(r'E:\DjangoProjects\helloworld\helloworld\myApp\templates\InfoChart.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 重构整个 script 区域
# 保留 part 10（mainB 的完整配置）
# 保留 part 12 的 typeChange 函数
# 删除 part 11（mainC 的残留初始化）

# 找到 mainB 的 setOption 结束位置
mainB_end = '      myChart.setOption(option);\n      </script>\n'

# 找到残留 mainC init 块开始
residual_start = '      var myChart = echarts.init(document.getElementById(\'mainC\'));\n      myChart.setOption(option);\n      </script>\n <script>\n     function typeChange;'

# 找到 typeChange 函数应该有的完整形式
typechange_func = '''      </script>
 <script>
     function typeChange(e){
         location.href="/myApp/InfoChart?typeName="+e.target.value
     }
 </script>
</body>'''

if mainB_end in content and residual_start in content:
    # 替换: mainB_end + residual_start -> mainB_end + typechange_func
    old = mainB_end + residual_start
    new = mainB_end + typechange_func.replace('\n      </script>\n', '\n')
    
    # 更简单的方法：直接重建
    # 找 mainB setOption 后面的所有内容
    idx = content.find('var myChart = echarts.init(document.getElementById(\'mainC\'));\n      myChart.setOption(option);\n      </script>\n <script>\n     function typeChange;')
    
    if idx != -1:
        # 保留 mainB 之前的所有内容
        before = content[:idx]
        # 加上正确的结尾
        after = '''      </script>
 <script>
     function typeChange(e){
         location.href="/myApp/InfoChart?typeName="+e.target.value
     }
 </script>
</body>
</html>'''
        content = before + after
        print('Cleaned! Removed residual mainC init')
    else:
        print('Residual pattern not found')
else:
    print('Markers not found')

with open(r'E:\DjangoProjects\helloworld\helloworld\myApp\templates\InfoChart.html', 'w', encoding='utf-8') as f:
    f.write(content)

# 验证
with open(r'E:\DjangoProjects\helloworld\helloworld\myApp\templates\InfoChart.html', 'r', encoding='utf-8') as f:
    content = f.read()
inits = content.count('echarts.init')
scripts = content.count('<script>')
print(f'Remaining echarts.init: {inits}')
print(f'Remaining <script>: {scripts}')
