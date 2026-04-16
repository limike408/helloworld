/**
 * 读者地域分布独立页：ECharts GL map3D
 * 左键旋转、右键平移、滚轮缩放；悬停/点击标签：读者占比：xx%
 */
(function () {
    'use strict';

    var chartEl = document.getElementById('readerGeoChart');
    var detailEl = document.getElementById('rgDetailText');
    var heroNoteEl = document.getElementById('rgHeroNote');
    var sourceLinkEl = document.getElementById('rgSourceLink');
    var chart = null;
    var mapRegistered = false;
    var valuesLookup = {};

    function getPayload() {
        return window.READER_GEO_MAP || {};
    }

    function buildSeriesData(values) {
        var out = [];
        Object.keys(values || {}).forEach(function (name) {
            out.push({ name: name, value: values[name] });
        });
        return out;
    }

    function prepareGeoJson(geoJson) {
        if (!geoJson || !geoJson.features) return geoJson;
        var fs = geoJson.features.filter(function (f) {
            var n = f.properties && f.properties.name;
            return n && String(n).trim() !== '';
        });
        return { type: 'FeatureCollection', features: fs };
    }

    /** 统一取「读者占比」数值（map3D 的 value 可能为对象含 height） */
    function pickValue(param) {
        if (!param) return null;
        var name = param.name;
        var v = param.value;
        if (v != null && typeof v === 'object' && !Array.isArray(v)) {
            if (typeof v.value === 'number') return v.value;
        }
        if (typeof v === 'number' && !isNaN(v)) return v;
        if (param.data && typeof param.data.value === 'number') return param.data.value;
        if (name && valuesLookup[name] != null) return valuesLookup[name];
        return null;
    }

    function formatPct(num) {
        if (num == null || isNaN(num)) return '—';
        return Number(num).toFixed(2);
    }

    function tooltipHtml(name, pct) {
        if (!name) return '';
        return (
            '<div style="padding:6px 4px;line-height:1.65;font-size:13px;">' +
            '<strong style="font-size:14px;color:#f8fafc;">' +
            name +
            '</strong><br/>' +
            '<span style="color:#a5b4fc;">读者占比：</span>' +
            '<span style="color:#e0e7ff;font-weight:700;">' +
            formatPct(pct) +
            '%</span></div>'
        );
    }

    function setDetail(name, pct) {
        if (!detailEl) return;
        if (!name) {
            detailEl.innerHTML = '在地图上移动鼠标或点击某一省份，查看<strong class="pct">读者占比</strong>。';
            return;
        }
        detailEl.innerHTML =
            '「<strong>' +
            name +
            '</strong>」<span class="pct">读者占比：' +
            formatPct(pct) +
            '%</span>';
    }

    function renderChart(data, vmax, meta) {
        var data3d = data.map(function (d) {
            var h = 0.9 + (d.value / vmax) * 5.2;
            return { name: d.name, value: d.value, height: h };
        });

        var colors = ['#1e1b4b', '#4338ca', '#6366f1', '#a5b4fc', '#e0e7ff'];

        if (!chart) chart = echarts.init(chartEl);

        chart.setOption({
            backgroundColor: 'transparent',
            tooltip: {
                trigger: 'item',
                enterable: true,
                confine: true,
                backgroundColor: 'rgba(15, 23, 42, 0.92)',
                borderColor: 'rgba(129, 140, 248, 0.45)',
                borderWidth: 1,
                padding: [10, 14],
                formatter: function (p) {
                    var pct = pickValue(p);
                    return tooltipHtml(p.name, pct);
                },
            },
            visualMap: {
                show: true,
                min: 0,
                max: Math.ceil(vmax * 10) / 10,
                text: ['高', '低'],
                realtime: false,
                calculable: true,
                inRange: { color: colors },
                textStyle: { color: '#cbd5e1' },
                left: 20,
                bottom: 28,
            },
            series: [
                {
                    name: '读者占比',
                    type: 'map3D',
                    map: 'china_reader',
                    shading: 'lambert',
                    regionHeight: 1.85,
                    groundPlane: {
                        show: true,
                        color: 'rgba(2, 6, 23, 0.94)',
                    },
                    postEffect: {
                        enable: true,
                        SSAO: {
                            enable: true,
                            radius: 1.6,
                            intensity: 0.7,
                        },
                    },
                    light: {
                        main: {
                            intensity: 1.45,
                            shadow: true,
                            shadowQuality: 'medium',
                            alpha: 35,
                            beta: 22,
                        },
                        ambient: { intensity: 0.48 },
                    },
                    viewControl: {
                        projection: 'perspective',
                        autoRotate: false,
                        damping: 0.88,
                        distance: 96,
                        minDistance: 42,
                        maxDistance: 340,
                        alpha: 38,
                        beta: 0,
                        minAlpha: 2,
                        maxAlpha: 88,
                        minBeta: -360,
                        maxBeta: 360,
                        rotateMouseButton: 'left',
                        panMouseButton: 'right',
                        zoomSensitivity: 1.2,
                    },
                    itemStyle: {
                        borderWidth: 0.55,
                        borderColor: 'rgba(255,255,255,0.9)',
                    },
                    label: {
                        show: false,
                    },
                    emphasis: {
                        label: {
                            show: true,
                            distance: 4,
                            formatter: function (p) {
                                var pct = pickValue(p);
                                return (
                                    (p.name || '') +
                                    '\n读者占比：' +
                                    formatPct(pct) +
                                    '%'
                                );
                            },
                            textStyle: {
                                color: '#f8fafc',
                                fontSize: 12,
                                fontWeight: 600,
                                lineHeight: 18,
                                backgroundColor: 'rgba(15, 23, 42, 0.82)',
                                padding: [8, 12],
                                borderRadius: 10,
                                borderColor: 'rgba(129, 140, 248, 0.5)',
                                borderWidth: 1,
                            },
                        },
                        itemStyle: {
                            color: '#fbbf24',
                        },
                    },
                    data: data3d,
                },
            ],
        });

        chart.off('mouseover');
        chart.off('click');

        chart.on('mouseover', function (p) {
            if (p && p.name) {
                var pct = pickValue(p);
                setDetail(p.name, pct);
            }
        });
        chart.on('click', function (p) {
            if (p && p.name) {
                var pct = pickValue(p);
                setDetail(p.name, pct);
            }
        });
    }

    function syncMeta(meta) {
        if (heroNoteEl && meta.note) heroNoteEl.textContent = meta.note;
        if (sourceLinkEl && meta.source_url) sourceLinkEl.href = meta.source_url;
    }

    function boot() {
        if (!chartEl || typeof echarts === 'undefined') return;

        var payload = getPayload();
        var values = payload.values || {};
        var meta = payload.meta || {};
        valuesLookup = values;

        syncMeta(meta);

        var data = buildSeriesData(values);
        if (data.length === 0) {
            chartEl.innerHTML =
                '<p style="padding:40px;text-align:center;color:#94a3b8;">暂无数据</p>';
            return;
        }

        var vmax = 0;
        data.forEach(function (d) {
            if (d.value > vmax) vmax = d.value;
        });
        if (vmax <= 0) vmax = 10;

        var url = window.READER_GEO_MAP_JSON_URL;
        if (!url) return;

        fetch(url, { credentials: 'same-origin' })
            .then(function (r) {
                return r.json();
            })
            .then(function (geoJson) {
                if (!mapRegistered) {
                    echarts.registerMap('china_reader', prepareGeoJson(geoJson));
                    mapRegistered = true;
                }
                renderChart(data, vmax, meta);
            })
            .catch(function (e) {
                console.error('[读者地域] 地图加载失败', e);
                chartEl.innerHTML =
                    '<p style="padding:40px;text-align:center;color:#f87171;">地图数据加载失败</p>';
            });
    }

    window.addEventListener('load', boot);
    window.addEventListener('resize', function () {
        if (chart) chart.resize();
    });
})();
