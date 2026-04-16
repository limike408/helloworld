# -*- coding: utf-8 -*-

with open(r'E:\DjangoProjects\helloworld\helloworld\myApp\templates\InfoChart.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 删除残留的"标准化"图表配置块
old = '''      myChart.setOption(option);
      </script>
      var myChart =echarts.init(chartDom);
      var option;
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
    tooltip: {
        trigger: 'axis',
        show: false,
        axisPointer: { // 坐标轴指示器，坐标轴触发有效
            type: 'shadow' // 默认为直线，可选为：'line' | 'shadow'
        },
    },
    legend: {
        data: ['标准化'],
        top: '0%',
        selectedMode: false,
        textStyle:{
            color:"#2C3E50"
        }
    },
    grid: {
        left: '3%',
        right: '4%',
        bottom: '3%',
        containLabel: true
    },
    xAxis: [{'''

new = '''      myChart.setOption(option);
      </script>
 <script>'''

if old in content:
    content = content.replace(old, new)
    print('Step 1: OK')
else:
    print('Step 1: Not found')

# 删除从 xAxis 开始到 setTimeout 结束的残留代码
old2 = '''xAxis: [{
        splitLine: {
            show: false
        },
        type: 'value',
        show: false,
    }],
    yAxis: [{
        splitLine: {
            show: false
        },
        axisLine: { //y轴
            show: false
        },
        type: 'category',
        axisTick: {
            show: false
        },
        data: {{xData2|safe}},
        axisLabel: {

        }
    }],
    series: [{
        name: '标准化',
        type: 'bar',
        barWidth: 30, // 柱子宽度
        label: {
            show: true,
            position: 'right', // 位置
            color: '#1CD8A8',
            fontSize: 14,
            fontWeight: 'bold', // 加粗
            distance: 5 // 距离
        }, // 柱子上方的数值
        itemStyle: {
            barBorderRadius: [0, 20, 20, 0], // 圆角（左上、右上、右下、左下）
            color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
                '#2FAEF2', '#1CD8A8'
            ].map((color, offset) => ({
                color,
                offset
            }))), // 渐变
        },
        data: {{yData2|safe}}
    }, ]
};
myChart.setOption(option);

setTimeout(function() {
    myChart.on('mouseover', function(params) {
        if (params.name == ydata[0].name) {
            myChart.dispatchAction({
                type: 'highlight',
                seriesIndex: 0,
                dataIndex: 0
            });
        } else {
            myChart.dispatchAction({
                type: 'downplay',
                seriesIndex: 0,
                dataIndex: 0
            });
        }
    });

    myChart.on('mouseout', function(params) {
        myChart.dispatchAction({
            type: 'highlight',
            seriesIndex: 0,
            dataIndex: 0
        });
    });
    myChart.dispatchAction({
        type: 'highlight',
        seriesIndex: 0,
        dataIndex: 0
    });
}, 1000);

      myChart.setOption(option);
      </script>
 <script>'''

new2 = ''' <script>'''

if old2 in content:
    content = content.replace(old2, new2)
    print('Step 2: OK')
else:
    print('Step 2: Not found')

with open(r'E:\DjangoProjects\helloworld\helloworld\myApp\templates\InfoChart.html', 'w', encoding='utf-8') as f:
    f.write(content)

print('Done!')
