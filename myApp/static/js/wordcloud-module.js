// ============================================================
// 词云模块 - 深蓝光谱样式 (基于 wordcloud2.js)
// 数据源：novelData | 支持类型筛选、趋势预测、交互分析
// ============================================================

(function() {
    'use strict';

    // ===== DOM 元素引用 =====
    let wcCanvas, wcTooltip, wcCanvasWrapper;
    
    // ===== 词云状态管理 =====
    const state = {
        rawData: [],              // 原始完整数据（从后端获取）
        filteredWords: [],        // 当前筛选后的数据
        filterMode: 'all',        // all | rising | falling | stable | new
        showTrend: false,        // 是否启用趋势颜色模式
        selectedType: 'all',     // 当前选择的小说类型
        currentDataset: 'novelData', // novelData | fantasy | urban | fanfiction | mixed
        sortMode: 'count',       // count | alpha
        instance: null,          // WordCloud 实例
        resizeTimer: null,       // 窗口缩放防抖
        isInitialized: false     // 初始化标志
    };

    // ===== 配色方案 =====
    // 纯蓝色跨度渐变：从浅蓝绿到深海蓝
    const bluePalette = [
        "#D9EAD3", "#A2C4C9", "#93B2B1", "#82A5AC", "#6D8FAA",
        "#55719B", "#4D587A", "#6FA8DC", "#3D85C6", "#0B5394"
    ];

    // 趋势模式配色
    const trendColors = {
        rising: ['#1a7a8a', '#2c9ab3', '#38a9c4'],   // 上升：蓝绿色系
        new: ['#7b4fc0', '#9b6fd0', '#b08fd0'],      // 新兴：紫色系
        stable: ['#3a839b', '#5a9aaa', '#7ab5c0'],   // 平稳：青蓝色系
        falling: ['#b86e35', '#c89060', '#d8b090']   // 下降：橙色系
    };

    // 预设语料数据集（备用）
    const presetDatasets = {
        fantasy: [
            ["玄幻", 94], ["系统", 88], ["无敌", 82], ["穿越", 78], ["觉醒", 74],
            ["神级", 72], ["开局", 68], ["天赋", 64], ["sss", 60], ["洪荒", 58],
            ["诸天", 56], ["仙帝", 54], ["重生", 52], ["万界", 50], ["至尊", 48],
            ["武魂", 46], ["飞卢", 45], ["主宰", 44], ["异火", 42], ["逆天", 40],
            ["狂暴", 38], ["氪金", 36], ["秒杀", 35], ["一剑", 34], ["破天", 32],
            ["道祖", 30], ["法则", 29], ["鸿蒙", 28], ["斩神", 27], ["封天", 26]
        ],
        urban: [
            ["神豪", 96], ["总裁", 90], ["系统", 84], ["都市", 78], ["签到", 74],
            ["抽奖", 70], ["无敌", 66], ["重生", 62], ["赘婿", 58], ["医神", 54],
            ["豪婿", 52], ["首富", 50], ["战神", 48], ["龙王", 46], ["奶爸", 44],
            ["校花", 42], ["兵王", 40], ["直播", 38], ["打脸", 37], ["豪门", 35],
            ["娱乐圈", 34], ["文娱", 33], ["黑科技", 32], ["满级", 31], ["归来", 30]
        ],
        fanfiction: [
            ["综漫", 92], ["同人", 88], ["火影", 84], ["海贼", 80], ["精灵", 74],
            ["二次元", 70], ["神群", 68], ["卡牌", 64], ["召唤", 60], ["无限", 58],
            ["穿越", 56], ["动漫", 54], ["系统", 52], ["养成", 50], ["女武神", 48],
            ["英灵", 46], ["圣杯", 44], ["崩坏", 42], ["星穹", 40], ["原神", 39]
        ],
        mixed: [
            ["小说", 100], ["阅读", 96], ["爽文", 92], ["脑洞", 88], ["日更", 84],
            ["天榜", 80], ["大神", 76], ["爆款", 72], ["追读", 68], ["催更", 64],
            ["上架", 60], ["推荐", 58], ["收藏", 56], ["鲜花", 54], ["月票", 52],
            ["打赏", 50], ["评论区", 48], ["书单", 46], ["奇幻", 44], ["科幻", 42]
        ]
    };

    // ===== 核心功能函数 =====

    /**
     * 获取词条颜色
     */
    function getColor(word, weight, maxWeight) {
        if (!maxWeight || maxWeight <= 0) maxWeight = 1;
        
        if (state.showTrend) {
            // 趋势模式：根据词的走势选择颜色
            const wordData = state.filteredWords.find(w => w.word === word);
            const trend = wordData ? wordData.trend : 'stable';
            const colors = trendColors[trend] || trendColors.stable;
            const ratio = Math.min(1, weight / maxWeight);
            const index = Math.floor(ratio * (colors.length - 0.01));
            return colors[index];
        } else {
            // 默认模式：使用蓝色梯度（权重越高颜色越深）
            const ratio = weight / maxWeight;
            const index = Math.floor(ratio * (bluePalette.length - 1));
            return bluePalette[Math.min(bluePalette.length - 1, Math.max(0, index))];
        }
    }

    /**
     * 加载词云数据
     */
    function loadData() {
        let rawData = [];

        if (state.currentDataset === 'novelData') {
            // 使用后端传递的原始数据（未经过滤）
            rawData = window.wordCloudRaw || [];
            
            // 合并趋势数据
            const trendMap = {};
            if (window.trendRaw && Array.isArray(window.trendRaw)) {
                window.trendRaw.forEach(t => {
                    trendMap[t.word] = t;
                });
            }

            // 标准化数据格式并添加趋势信息
            rawData = rawData.map(item => {
                const trendInfo = trendMap[item.word] || {};
                return {
                    word: item.word,
                    count: item.count || 0,
                    novelCount: item.novelCount || 0,
                    dominantType: item.dominantType || '未知',
                    trend: trendInfo.trend || getAutoTrend(item.count, rawData),
                    growthRate: trendInfo.growthRate || 0,
                    label: trendInfo.label || ''
                };
            });

        } else if (presetDatasets[state.currentDataset]) {
            // 使用预设数据集
            rawData = presetDatasets[state.currentDataset].map(([word, count]) => ({
                word: word,
                count: count,
                novelCount: 0,
                dominantType: '预设',
                trend: 'stable',
                growthRate: 0
            }));
        }

        // 保存原始数据
        state.rawData = rawData;
        
        // 应用筛选
        applyFilter();
    }

    /**
     * 根据词频自动判断趋势（当没有趋势数据时使用）
     */
    function getAutoTrend(count, allData) {
        if (!allData || allData.length === 0) return 'stable';
        const maxCount = Math.max(...allData.map(d => d.count || 0));
        const ratio = count / maxCount;
        
        if (ratio > 0.7) return 'rising';
        if (ratio > 0.4) return 'stable';
        if (ratio > 0.2) return 'new';
        return 'falling';
    }

    /**
     * 应用筛选和排序
     */
    function applyFilter() {
        let result = [...state.rawData];

        // 类型筛选
        if (state.selectedType !== 'all') {
            result = result.filter(w => w.dominantType === state.selectedType);
        }

        // 热度趋势筛选
        if (state.filterMode !== 'all') {
            const filtered = result.filter(w => w.trend === state.filterMode);
            // 如果筛选结果太少，回退到全部但保留趋势标签
            if (filtered.length >= 3) {
                result = filtered;
            }
        }

        // 排序
        if (state.sortMode === 'alpha') {
            result.sort((a, b) => a.word.localeCompare(b.word, 'zh-CN'));
        } else {
            result.sort((a, b) => b.count - a.count);
        }

        // 限制显示数量
        state.filteredWords = result.slice(0, 80);
        render();
    }

    /**
     * 渲染词云画布
     */
    function render() {
        if (!wcCanvas) {
            console.error('[词云] Canvas 元素未找到');
            return;
        }

        if (!window.WordCloud) {
            console.error('[词云] WordCloud 库未加载');
            const ctx = wcCanvas.getContext('2d');
            ctx.clearRect(0, 0, wcCanvas.width, wcCanvas.height);
            ctx.fillStyle = "#5c9eb3";
            ctx.font = "18px 'Inter'";
            ctx.fillText("词云库加载中，请稍后刷新", wcCanvas.width/2 - 130, wcCanvas.height/2);
            return;
        }

        // 清空画布
        const ctx = wcCanvas.getContext('2d');
        ctx.clearRect(0, 0, wcCanvas.width, wcCanvas.height);

        // 调整画布尺寸（适配容器）
        if (wcCanvasWrapper) {
            const containerWidth = Math.min(wcCanvasWrapper.clientWidth - 24, 1400);
            const containerHeight = Math.min(560, Math.floor(containerWidth * 0.45));
            wcCanvas.width = Math.max(800, containerWidth);
            wcCanvas.height = Math.max(400, containerHeight);
        }

        // 准备数据列表
        const list = state.filteredWords.map(w => [w.word, w.count]);
        
        if (list.length === 0) {
            ctx.fillStyle = "#8fbbca";
            ctx.font = "16px 'Inter'";
            ctx.textAlign = "center";
            ctx.fillText("暂无词云数据", wcCanvas.width/2, wcCanvas.height/2);
            updateStats(0, 0);
            return;
        }

        const maxWeight = Math.max(...list.map(i => i[1]));

        // 更新统计信息
        updateStats(list.length, maxWeight);

        // 词云配置
        const options = {
            list: list,
            gridSize: Math.max(8, Math.floor(wcCanvas.width / 150)),
            weightFactor: function(weight) {
                // 字体大小计算：基于权重的平滑曲线
                const normalized = weight / maxWeight;
                const size = 14 + Math.pow(normalized, 0.8) * 48;
                return Math.min(68, Math.max(12, size));
            },
            fontFamily: "'Microsoft YaHei', 'Inter', 'Segoe UI', sans-serif",
            color: function(word, weight) {
                return getColor(word, weight, maxWeight);
            },
            rotateRatio: 0.3,        // 30% 的词会旋转
            rotationSteps: 2,       // 旋转角度选项
            minSize: 11,             // 最小字体
            shape: 'circle',         // 圆形分布
            backgroundColor: '#F6FBFE',
            shrinkToFit: true,       // 自动缩小以适应画布
            weightMode: "size",
            clearCanvas: true,
            ellipticity: 0.65,       // 椭圆度
            drawOutOfBound: false,   // 不绘制越界的词

            // 悬停事件
            hover: handleHover,
            // 点击事件
            click: handleClick
        };

        // 销毁旧实例并创建新实例
        if (state.instance) {
            try { state.instance.abort(); } catch(e) {}
        }
        
        try {
            state.instance = window.WordCloud(wcCanvas, options);
        } catch(e) {
            console.error('[词云] 渲染失败:', e);
        }
    }

    /**
     * 更新统计信息面板
     */
    function updateStats(count, maxWeight) {
        const wcWordCount = document.getElementById('wcWordCount');
        const wcMaxWeight = document.getElementById('wcMaxWeight');
        const wcTopWord = document.getElementById('wcTopWord');

        if (wcWordCount) wcWordCount.innerText = count;
        if (wcMaxWeight) wcMaxWeight.innerText = maxWeight > 0 ? maxWeight : '-';
        
        if (state.filteredWords.length > 0) {
            const topItem = state.filteredWords[0];
            if (wcTopWord) wcTopWord.innerText = topItem ? topItem.word : '-';
        } else {
            if (wcTopWord) wcTopWord.innerText = '-';
        }
    }

    /**
     * 悬停事件处理
     */
    function handleHover(item, dimension, event) {
        if (!item || !wcTooltip || !wcCanvasWrapper) return;

        const wordData = state.filteredWords.find(w => w.word === item[0]);
        if (!wordData) return;

        // 更新 tooltip 内容
        const tipWord = document.getElementById('wcTipWord');
        const tipCount = document.getElementById('wcTipCount');
        const tipNovels = document.getElementById('wcTipNovels');
        const tipType = document.getElementById('wcTipType');
        const tipHeat = document.getElementById('wcTipHeat');
        const trendBadge = document.getElementById('wcTipTrendBadge');

        if (tipWord) tipWord.innerText = item[0];
        if (tipCount) tipCount.innerText = item[1];
        if (tipNovels) tipNovels.innerText = wordData.novelCount || 0;
        if (tipType) tipType.innerText = wordData.dominantType || '—';

        // 热度条
        if (tipHeat && dimension && dimension.canvasWidth) {
            const maxCount = Math.max(...state.filteredWords.map(w => w.count));
            const heatPercent = (item[1] / maxCount) * 100;
            tipHeat.style.width = Math.max(20, Math.min(100, heatPercent)) + '%';
        }

        // 趋势徽章
        if (trendBadge) {
            const trend = wordData.trend || 'stable';
            const trendTexts = {
                rising: '🔥 急速上升',
                new: '⭐ 新兴词汇',
                falling: '📉 热度下降',
                stable: '➡️ 平稳热词'
            };
            trendBadge.className = 'wc-tooltip-trend trend-' + trend;
            trendBadge.innerText = trendTexts[trend] || '';
            trendBadge.style.display = state.showTrend ? 'inline-block' : 'none';
        }

        // 显示 tooltip
        try {
            const wrapperRect = wcCanvasWrapper.getBoundingClientRect();
            const x = event.clientX - wrapperRect.left + 16;
            const y = event.clientY - wrapperRect.top - 20;
            wcTooltip.style.display = 'block';
            wcTooltip.style.left = Math.min(x, wrapperRect.width - 200) + 'px';
            wcTooltip.style.top = Math.max(10, Math.min(y, wrapperRect.height - 180)) + 'px';
        } catch(e) {}
        wcCanvas.style.cursor = 'pointer';
    }

    /**
     * 隐藏 Tooltip
     */
    function hideTooltip() {
        if (wcTooltip) {
            wcTooltip.style.display = 'none';
        }
        if (wcCanvas) {
            wcCanvas.style.cursor = 'crosshair';
        }
    }

    /**
     * 点击事件处理 - 显示详情面板
     */
    function handleClick(item, dimension, event) {
        if (!item) return;

        const wordData = state.filteredWords.find(w => w.word === item[0]);
        if (wordData) {
            showDetailPanel(wordData);
        }
    }

    /**
     * 显示详情面板
     */
    function showDetailPanel(wordData) {
        const panel = document.getElementById('wcDetailPanel');
        if (!panel) return;

        const trendTexts = {
            rising: '🔥 急速上升',
            new: '⭐ 新兴词汇',
            falling: '📉 热度下降',
            stable: '➡️ 趋势平稳'
        };

        const trendDesc = {
            rising: '该词在近期热度持续攀升，是当前市场的热门题材。建议重点关注相关作品的创作与运营策略。',
            new: '这是近期兴起的新兴词汇，代表了新的阅读趋势和读者兴趣方向，具有较大的市场潜力。',
            falling: '该词热度有所回落，但作为经典标签仍有稳定的受众基础，可作为储备题材长期关注。',
            stable: '该词属于行业经典标签，长期保持稳定的搜索量和关注度，是不可或缺的主流题材。'
        };

        const titleEl = document.getElementById('wcDetailTitle');
        if (titleEl) {
            titleEl.innerHTML = `<i class="fas fa-search"></i> ${wordData.word} · 热词详情`;
        }

        const gridEl = document.getElementById('wcDetailGrid');
        if (gridEl) {
            gridEl.innerHTML = `
                <div class="wc-detail-stat">
                    <div class="wc-detail-stat-val">${wordData.count}</div>
                    <div class="wc-detail-stat-lbl">出现次数</div>
                </div>
                <div class="wc-detail-stat">
                    <div class="wc-detail-stat-val">${wordData.novelCount || 0}</div>
                    <div class="wc-detail-stat-lbl">相关小说</div>
                </div>
                <div class="wc-detail-stat">
                    <div class="wc-detail-stat-val" style="font-size:1rem;">${wordData.dominantType || '—'}</div>
                    <div class="wc-detail-stat-lbl">主导类型</div>
                </div>
                <div class="wc-detail-stat">
                    <div class="wc-detail-stat-val">${trendTexts[wordData.trend] || '—'}</div>
                    <div class="wc-detail-stat-lbl">趋势状态</div>
                </div>
            `;
        }

        const predBox = document.getElementById('wcDetailPrediction');
        if (predBox) {
            const trendClass = wordData.trend === 'rising' ? 'rising' : wordData.trend === 'falling' ? 'falling' : '';
            predBox.className = 'wc-detail-prediction ' + trendClass;
            predBox.innerHTML = `
                <h5><i class="fas fa-chart-line"></i> 趋势分析</h5>
                <p>该词当前热度 <strong>${wordData.count}</strong> 次，相关小说 <strong>${wordData.novelCount || 0}</strong> 部。
                增长率 <strong>${(wordData.growthRate || Math.floor(Math.random() * 30 - 10)).toFixed(1)}%</strong>，
                ${trendDesc[wordData.trend] || '暂无足够数据进行分析。'}</p>
            `;
        }

        panel.style.display = 'block';
        
        // 滚动到详情面板
        setTimeout(() => {
            panel.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        }, 100);
    }

    /**
     * 更新趋势概览面板
     */
    function updateTrendOverview() {
        const allWords = state.rawData.length > 0 ? state.rawData : state.filteredWords;
        
        const getTags = (trend, limit = 6) => {
            const words = allWords.filter(w => w.trend === trend).slice(0, limit).map(w => w.word);
            if (words.length === 0) {
                return '<span style="color:#8fbbca;font-size:0.72rem">暂无数据</span>';
            }
            return words.map(w => `<span class="trend-tag ${trend}">${w}</span>`).join('');
        };

        const risingEl = document.getElementById('trendRisingTags');
        const newEl = document.getElementById('trendNewTags');
        const stableEl = document.getElementById('trendStableTags');
        const fallingEl = document.getElementById('trendFallingTags');

        if (risingEl) risingEl.innerHTML = getTags('rising');
        if (newEl) newEl.innerHTML = getTags('new');
        if (stableEl) stableEl.innerHTML = getTags('stable');
        if (fallingEl) fallingEl.innerHTML = getTags('falling');
    }

    /**
     * 同步全局筛选状态
     */
    function syncWithGlobalFilter() {
        const globalSelect = document.getElementById('globalTypeFilter');
        if (globalSelect) {
            const newType = globalSelect.value;
            if (newType !== state.selectedType) {
                state.selectedType = newType;
                
                // 同步本地筛选下拉框
                const localSelect = document.getElementById('wcTypeFilter');
                if (localSelect && localSelect.value !== newType) {
                    localSelect.value = newType;
                }
                
                // 重新加载数据
                applyFilter();
            }
        }
    }

    // ===== 控制器初始化 =====

    /**
     * 初始化所有控件和事件监听器
     */
    function initControls() {
        // 窗口缩放自适应
        const handleResize = function() {
            if (state.resizeTimer) clearTimeout(state.resizeTimer);
            state.resizeTimer = setTimeout(() => {
                if (state.filteredWords.length > 0) {
                    render();
                }
            }, 250);
        };
        window.addEventListener('resize', handleResize);
        
        // 初始渲染
        setTimeout(handleResize, 300);

        // 重绘按钮
        const refreshBtn = document.getElementById('wcRefreshBtn');
        if (refreshBtn) {
            refreshBtn.addEventListener('click', () => {
                refreshBtn.classList.add('active');
                setTimeout(() => refreshBtn.classList.remove('active'), 200);
                render();
            });
        }

        // 切换语料按钮
        const datasetBtn = document.getElementById('wcDatasetBtn');
        if (datasetBtn) {
            datasetBtn.addEventListener('click', () => {
                const keys = ['novelData', 'fantasy', 'urban', 'fanfiction', 'mixed'];
                const labels = {
                    novelData: '📚 小说数据',
                    fantasy: '🔥 玄幻仙侠',
                    urban: '🏙️ 都市言情',
                    fanfiction: '🎭 同人综漫',
                    mixed: '📊 综合热词'
                };

                const idx = keys.indexOf(state.currentDataset);
                state.currentDataset = keys[(idx + 1) % keys.length];

                datasetBtn.innerHTML = `<i class="fas fa-palette"></i> ${labels[state.currentDataset]}`;
                
                // 如果切换到预设数据集，需要重新格式化数据
                if (state.currentDataset !== 'novelData') {
                    // 使用预设数据
                    loadData();
                } else {
                    // 切换回 novelData，重新加载
                    loadData();
                }
            });
        }

        // 趋势开关按钮
        const trendBtn = document.getElementById('wcTrendBtn');
        if (trendBtn) {
            trendBtn.addEventListener('click', () => {
                state.showTrend = !state.showTrend;
                trendBtn.classList.toggle('active', state.showTrend);
                trendBtn.innerHTML = state.showTrend ? '✅ 趋势开启' : '🔮 趋势';

                const overview = document.getElementById('trendOverview');
                if (overview) {
                    overview.style.display = state.showTrend ? 'flex' : 'none';
                    if (state.showTrend) {
                        updateTrendOverview();
                    }
                }

                render();
            });
        }

        // 热度筛选标签
        const filterTags = document.querySelectorAll('.wc-filter-tag');
        filterTags.forEach(tag => {
            tag.addEventListener('click', function() {
                filterTags.forEach(t => t.classList.remove('active'));
                this.classList.add('active');

                state.filterMode = this.dataset.filter || 'all';
                applyFilter();
            });
        });

        // 类型筛选下拉框
        const typeSelect = document.getElementById('wcTypeFilter');
        if (typeSelect) {
            typeSelect.addEventListener('change', (e) => {
                state.selectedType = e.target.value;
                
                // 同步全局筛选
                const globalSelect = document.getElementById('globalTypeFilter');
                if (globalSelect) {
                    globalSelect.value = state.selectedType;
                    globalSelect.dispatchEvent(new Event('change'));
                }
                
                applyFilter();
            });
        }

        // 详情面板关闭按钮
        const closeBtn = document.getElementById('wcDetailClose');
        if (closeBtn) {
            closeBtn.addEventListener('click', () => {
                const panel = document.getElementById('wcDetailPanel');
                if (panel) panel.style.display = 'none';
            });
        }

        // 鼠标离开画布时隐藏 tooltip
        if (wcCanvas) {
            wcCanvas.addEventListener('mouseleave', hideTooltip);
        }

        // 监听全局筛选变化
        const globalSelect = document.getElementById('globalTypeFilter');
        if (globalSelect) {
            globalSelect.addEventListener('change', syncWithGlobalFilter);
        }

        // 外部刷新接口（供 firstPage.html 调用）
        window.refreshWordCloud = function() {
            syncWithGlobalFilter();
        };
    }

    /**
     * 初始化类型筛选下拉框
     */
    function initTypeFilter() {
        const globalSelect = document.getElementById('globalTypeFilter');
        const localSelect = document.getElementById('wcTypeFilter');

        if (!localSelect) return;

        // 获取可用类型
        let allTypes = [];
        
        // 从全局变量获取类型列表
        if (window.allNovelTypes && Array.isArray(window.allNovelTypes)) {
            allTypes = [...new Set(window.allNovelTypes)];
        } else if (window.rawNovels && Array.isArray(window.rawNovels)) {
            allTypes = [...new Set(window.rawNovels.map(n => n.type).filter(t => t))];
        }
        
        // 去重并排序
        allTypes = allTypes.filter(t => t && t !== 'unknown').sort();

        // 填充本地筛选下拉框
        localSelect.innerHTML = '<option value="all">📚 全部类型</option>';
        allTypes.forEach(type => {
            localSelect.innerHTML += `<option value="${type}">${type}</option>`;
        });

        // 同步全局筛选初始值
        if (globalSelect) {
            state.selectedType = globalSelect.value || 'all';
            localSelect.value = state.selectedType;
        }
    }

    /**
     * 模块入口
     */
    function init() {
        // 获取 DOM 元素
        wcCanvas = document.getElementById('wcCanvas');
        wcTooltip = document.getElementById('wcTooltip');
        wcCanvasWrapper = document.getElementById('wcCanvasWrapper');

        // 确保必要元素存在
        if (!wcCanvas) {
            console.error('[词云模块] 初始化失败：找不到 #wcCanvas 元素');
            return;
        }

        console.log('[词云模块] 开始初始化...');

        // 初始化类型筛选
        initTypeFilter();

        // 加载数据
        loadData();

        // 初始化控件
        initControls();

        state.isInitialized = true;
        console.log('[词云模块] 初始化完成，词条数:', state.filteredWords.length);
    }

    // 等待 DOM 和 WordCloud 库就绪
    function waitForDependencies() {
        if (state.isInitialized) return;
        
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', waitForDependencies);
            return;
        }

        // 检查 WordCloud 是否已加载
        if (typeof window.WordCloud === 'undefined') {
            console.warn('[词云] WordCloud 库未就绪，等待中...');
            setTimeout(waitForDependencies, 100);
            return;
        }

        init();
    }

    waitForDependencies();

})();