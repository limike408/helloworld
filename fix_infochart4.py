# -*- coding: utf-8 -*-

with open(r'E:\DjangoProjects\helloworld\helloworld\myApp\templates\InfoChart.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 删除多余的 mainC 重复初始化块
old = '''}, 1000);

      myChart.setOption(option);



      var myChart = echarts.init(document.getElementById('mainC'));
      myChart.setOption(option);
      </script>
 <script>
     function typeChange(e){
         location.href="http://127.0.0.1:8000/myApp/InfoChart?typeName="+e.target.value
     }
 </script>'''

new = '''}, 1000);

      myChart.setOption(option);
      </script>
 <script>
     function typeChange(e){
         location.href="/myApp/InfoChart?typeName="+e.target.value
     }
 </script>'''

if old in content:
    content = content.replace(old, new)
    print('OK')
else:
    print('Not found')

with open(r'E:\DjangoProjects\helloworld\helloworld\myApp\templates\InfoChart.html', 'w', encoding='utf-8') as f:
    f.write(content)
