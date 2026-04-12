# -*- coding: utf-8 -*-

with open(r'E:\DjangoProjects\helloworld\helloworld\myApp\templates\InfoChart.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 找到第2个 </script> 到最后一个 <script> 之间的残留代码
# 模式: </script>\n <script>\n        splitLine:...
# 删除中间残留部分

import re

# 找到 "myChart.setOption(option);\n      </script>\n <script>\n        splitLine" 
# 到 "myChart.setOption(option);\n      </script>\n <script>\n     function typeChange"
start_marker = '      myChart.setOption(option);\n      </script>\n <script>\n        splitLine'
end_marker = 'myChart.setOption(option);\n      </script>\n <script>\n     function typeChange'

start_idx = content.find(start_marker)
end_idx = content.find(end_marker)

if start_idx != -1 and end_idx != -1:
    # 保留从 start_marker 开始到 </script>\n 之前的部分
    keep = content[:start_idx] + '      myChart.setOption(option);\n      </script>\n <script>\n     function typeChange'
    # 加上 end_marker 之后的部分
    keep += content[end_idx + len('myChart.setOption(option)'):]
    content = keep
    print('Removed residual code - OK')
else:
    print(f'Start: {start_idx}, End: {end_idx}')
    # 尝试另一种方式
    # 找第二个 </script> 后面的残留
    parts = content.split('</script>')
    if len(parts) > 3:
        # parts[2] 是第2个script结束后的残留
        # 找到 typeChange 函数的位置
        for i in range(3, len(parts)):
            if 'function typeChange' in parts[i]:
                # 保留 parts[2] 到 </script>，然后拼接 typeChange 那个 script
                content = '</script>'.join(parts[:3]) + '</script>\n <script>\n     function typeChange' + 'function typeChange'.join(parts[i].split('function typeChange')[1:])
                print(f'Cleaned using method 2 - removed parts between script {3} and {i}')
                break

with open(r'E:\DjangoProjects\helloworld\helloworld\myApp\templates\InfoChart.html', 'w', encoding='utf-8') as f:
    f.write(content)

# 验证
with open(r'E:\DjangoProjects\helloworld\helloworld\myApp\templates\InfoChart.html', 'r', encoding='utf-8') as f:
    content = f.read()

inits = content.count('echarts.init')
scripts = content.count('<script>')
print(f'Remaining echarts.init: {inits}')
print(f'Remaining <script>: {scripts}')
