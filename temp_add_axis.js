const fs = require('fs');
const path = require('path');

const templatesPath = 'E:/DjangoProjects/helloworld/helloworld/myApp/templates/';

// 图表页面和对应的坐标轴配置
const chartConfigs = {
  'index.html': [
    { id: 'mainA', xAxisName: '月份', yAxisName: '数量' },
    { id: 'mainB', xAxisName: '排名', yAxisName: '月票数' },
    { id: 'mainC', xAxisName: '类型', yAxisName: '阅读量' },
    { id: 'mainE', xAxisName: '排名', yAxisName: '数量' }
  ],
  'typeChart.html': [
    { id: 'mainA', xAxisName: '类型', yAxisName: '数量' },
    { id: 'mainB', xAxisName: '排名', yAxisName: '分享数' },
    { id: 'mainC', xAxisName: '类型', yAxisName: '占比' }
  ],
  'InfoChart.html': [
    { id: 'mainB', xAxisName: '阅读量区间', yAxisName: '小说数量' },
    { id: 'mainC', xAxisName: '字数区间', yAxisName: '小说数量' }
  ],
  'radar.html': [
    { id: 'mainA', isRadar: true }  // 雷达图不需要坐标轴
  ],
  'visualization.html': [
    { id: 'mainA', isRelation: true }  // 关系图不需要坐标轴
  ],
  'wordCloud.html': [
    { id: 'mainA', isWordCloud: true }  // 词云不需要坐标轴
  ]
};

// 为yAxis添加name属性的函数
function addYAxisName(content, chartId, yAxisName) {
  // 匹配 yAxis 配置，添加 name 属性
  // 模式1: yAxis: [{ ... }]
  const yAxisPattern1 = new RegExp(
    `(yAxis:\\s*\\[\\s*\\{[^\\]]*?)(axisLabel:\\s*\\{)`,
    'gs'
  );
  
  // 简单替换：在 yAxis 的 type: 'value' 后添加 name
  const yAxisTypePattern = new RegExp(
    `(yAxis:\\s*\\[\\s*\\{[\\s\\S]*?type:\\s*['"]value['"])`,
    'g'
  );
  
  return content;
}

// 处理单个文件
function processFile(filename) {
  const filePath = path.join(templatesPath, filename);
  let content = fs.readFileSync(filePath, 'utf8');
  let modified = false;
  
  const configs = chartConfigs[filename];
  if (!configs) return;
  
  configs.forEach(config => {
    if (config.isRadar || config.isRelation || config.isWordCloud) return;
    
    // 为 xAxis 添加 name
    const xAxisPattern = /xAxis:\s*\[\s*\{[\s\S]*?type:\s*['"]category['"]/g;
    if (xAxisPattern.test(content)) {
      // 检查是否已有 name
      if (!/xAxis:[\s\S]*?name:\s*['"]/.test(content)) {
        // 在 xAxis 的 type: 'category' 后添加 name
        content = content.replace(
          /(xAxis:\s*\[\s*\{[\s\S]*?type:\s*['"]category['"])/,
          `$1,\n        name: '${config.xAxisName}'`
        );
        modified = true;
      }
    }
    
    // 为 yAxis 添加 name
    const yAxisPattern = /yAxis:\s*\[\s*\{[\s\S]*?type:\s*['"]value['"]/g;
    if (yAxisPattern.test(content)) {
      if (!/yAxis:[\s\S]*?name:\s*['"]/.test(content)) {
        content = content.replace(
          /(yAxis:\s*\[\s*\{[\s\S]*?type:\s*['"]value['"])/,
          `$1,\n        name: '${config.yAxisName}'`
        );
        modified = true;
      }
    }
  });
  
  if (modified) {
    fs.writeFileSync(filePath, content, 'utf8');
    console.log(`${filename}: ✓ 已添加坐标轴名称`);
  } else {
    console.log(`${filename}: 无需修改或已存在`);
  }
}

// 处理所有文件
Object.keys(chartConfigs).forEach(processFile);

console.log('\n处理完成！');
