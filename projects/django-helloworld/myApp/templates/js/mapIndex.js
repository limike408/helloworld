/**
 * mapIndex.js - ECharts map, pie, and trend chart initialization
 */
$(function() {
    // === China Map ===
    var mapDom = document.getElementById('map');
    if (mapDom && echarts) {
        var mapChart = echarts.init(mapDom);
        var mapOption = {
            tooltip: { trigger: 'item', formatter: '{b}<br/>閿€閲? {c}' },
            visualMap: { min: 0, max: 2000, text: ['楂?, '浣?], realtime: false,
                inRange: { color: ['#4FC3F7', '#0288D1', '#01579B'] },
                textStyle: { color: '#fff' }, right: 10, bottom: 10 },
            series: [{
                name: '閿€閲?, type: 'map', map: 'china',
                roam: false, zoom: 1.2,
                label: { show: false },
                itemStyle: { areaColor: 'rgba(0,150,243,0.15)', borderColor: 'rgba(0,150,243,0.4)', borderWidth: 1 },
                emphasis: { label: { show: true, color: '#fff' }, itemStyle: { areaColor: 'rgba(0,200,255,0.4)' } },
                data: [
                    { name: '鍖椾含', value: 580 }, { name: '涓婃捣', value: 1649 },
                    { name: '骞夸笢', value: 1420 }, { name: '娴欐睙', value: 667 },
                    { name: '姹熻嫃', value: 1203 }, { name: '鍥涘窛', value: 695 },
                    { name: '婀栧寳', value: 1225 }, { name: '婀栧崡', value: 1875 },
                    { name: '浜戝崡', value: 1396 }, { name: '姹熻タ', value: 1108 },
                    { name: '鍐呰挋鍙?, value: 740 }, { name: '灞变笢', value: 890 },
                    { name: '娌冲崡', value: 650 }, { name: '娌冲寳', value: 420 },
                    { name: '绂忓缓', value: 510 }, { name: '杈藉畞', value: 380 },
                    { name: '榛戦緳姹?, value: 290 }, { name: '鍚夋灄', value: 260 },
                    { name: '闄曡タ', value: 540 }, { name: '閲嶅簡', value: 470 },
                    { name: '澶╂触', value: 310 }, { name: '灞辫タ', value: 220 },
                    { name: '瀹夊窘', value: 480 }, { name: '骞胯タ', value: 360 },
                    { name: '娴峰崡', value: 180 }, { name: '璐靛窞', value: 310 },
                    { name: '鏂扮枂', value: 150 }, { name: '鐢樿們', value: 130 },
                    { name: '闈掓捣', value: 90 }, { name: '瀹佸', value: 85 },
                    { name: '瑗胯棌', value: 40 }, { name: '鍙版咕', value: 620 }
                ]
            }]
        };
        mapChart.setOption(mapOption);
    }

    // === Classification Sales Pie ===
    var pie1Dom = document.getElementById('pie1');
    if (pie1Dom && echarts) {
        var pie1 = echarts.init(pie1Dom);
        pie1.setOption({
            tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
            legend: { orient: 'vertical', right: 5, top: 'center',
                textStyle: { color: 'rgba(255,255,255,0.6)', fontSize: 10 }, itemWidth: 8, itemHeight: 8 },
            series: [{
                type: 'pie', radius: ['35%', '65%'],
                center: ['40%', '50%'],
                avoidLabelOverlap: false,
                label: { show: false },
                emphasis: { label: { show: true, fontSize: 12, fontWeight: 'bold', color: '#fff' } },
                data: [
                    { value: 35, name: '鏂囧', itemStyle: { color: '#4FC3F7' } },
                    { value: 22, name: '灏戝効', itemStyle: { color: '#FFA726' } },
                    { value: 18, name: '绀剧', itemStyle: { color: '#66BB6A' } },
                    { value: 12, name: '绉戞妧', itemStyle: { color: '#AB47BC' } },
                    { value: 8, name: '鐢熸椿', itemStyle: { color: '#EF5350' } },
                    { value: 5, name: '鑹烘湳', itemStyle: { color: '#26C6DA' } }
                ]
            }]
        });
    }

    // === Classification Stock Pie ===
    var pie2Dom = document.getElementById('pie2');
    if (pie2Dom && echarts) {
        var pie2 = echarts.init(pie2Dom);
        pie2.setOption({
            tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
            legend: { orient: 'vertical', right: 5, top: 'center',
                textStyle: { color: 'rgba(255,255,255,0.6)', fontSize: 10 }, itemWidth: 8, itemHeight: 8 },
            series: [{
                type: 'pie', radius: ['35%', '65%'],
                center: ['40%', '50%'],
                avoidLabelOverlap: false,
                label: { show: false },
                emphasis: { label: { show: true, fontSize: 12, fontWeight: 'bold', color: '#fff' } },
                data: [
                    { value: 30, name: '鏂囧', itemStyle: { color: '#4FC3F7' } },
                    { value: 25, name: '灏戝効', itemStyle: { color: '#FFA726' } },
                    { value: 20, name: '绀剧', itemStyle: { color: '#66BB6A' } },
                    { value: 13, name: '绉戞妧', itemStyle: { color: '#AB47BC' } },
                    { value: 7, name: '鐢熸椿', itemStyle: { color: '#EF5350' } },
                    { value: 5, name: '鑹烘湳', itemStyle: { color: '#26C6DA' } }
                ]
            }]
        });
    }

    // === National Sales Trend Bar ===
    var trendDom = document.getElementById('trendBar1');
    if (trendDom && echarts) {
        var trendChart = echarts.init(trendDom);
        trendChart.setOption({
            tooltip: { trigger: 'axis' },
            grid: { left: 40, right: 15, top: 10, bottom: 25 },
            xAxis: {
                type: 'category',
                data: ['1鏈?, '2鏈?, '3鏈?, '4鏈?, '5鏈?, '6鏈?, '7鏈?, '8鏈?, '9鏈?, '10鏈?, '11鏈?, '12鏈?],
                axisLine: { lineStyle: { color: 'rgba(0,150,255,0.2)' } },
                axisLabel: { color: 'rgba(255,255,255,0.4)', fontSize: 10 },
                axisTick: { show: false }
            },
            yAxis: {
                type: 'value', splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } },
                axisLine: { show: false }, axisLabel: { color: 'rgba(255,255,255,0.4)', fontSize: 10 }, axisTick: { show: false }
            },
            series: [{
                name: '閿€閲?, type: 'bar',
                data: [820, 932, 901, 1234, 1290, 1330, 1320, 1100, 980, 1150, 1280, 1380],
                itemStyle: {
                    color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                        { offset: 0, color: '#4FC3F7' },
                        { offset: 1, color: 'rgba(79,195,247,0.2)' }
                    ]),
                    borderRadius: [4, 4, 0, 0]
                }
            }]
        });
    }

    // === Number count-up ===
    if (typeof CountUp !== 'undefined') {
        var opts = { duration: 2, separator: ',' };
        var demo = new CountUp('book-data', 853, { duration: 2, separator: ',' });
        if (!demo.error) demo.start();
    }
});
