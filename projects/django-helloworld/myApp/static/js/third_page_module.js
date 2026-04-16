(function (global) {
'use strict';
// ========== 增强版三级数据 (含平台发展历程 + 作家图片) ==========
    const eraData = {
        pioneer: {
            name: "🌱 拓荒纪元",
            year: "1998-2008",
            items: [
                { type: "platform", name: "起点中文网", imgUrl: "/static/assets/img/thirdPage专用图集/起点中文网.png", fallbackIcon: "fas fa-chart-line", desc: "VIP付费制度奠基者，网文商业化先驱.", detail: "2002年成立，2003年推出VIP付费，开创网文商业模式。孕育无数白金大神，作品《斗罗大陆》《斗破苍穹》等现象级IP。起点的发展史就是中国网文的商业化缩影。" },
                { type: "platform", name: "榕树下", imgUrl: "/static/assets/img/thirdPage专用图集/榕树下.png", fallbackIcon: "fas fa-tree", desc: "网络文学发源地，早期文学圣地.", detail: "1997年成立，承载一代人文学记忆，今何在《悟空传》在此诞生，开启网文实体出版先河。" },
                { type: "writer", name: "今何在", imgUrl: "/static/assets/img/thirdPage专用图集/今何在.png", fallbackIcon: "fas fa-feather-alt", desc: "《悟空传》现象级作家.", detail: "用解构主义点燃网络文学之火，被誉为网文第一代精神领袖，作品至今影响深远。" }
            ]
        },
        golden: {
            name: "⚔️ 黄金盛世",
            year: "2008-2015",
            items: [
                { type: "platform", name: "起点中文网", imgUrl: "/static/assets/img/thirdPage专用图集/起点中文网.png", fallbackIcon: "fas fa-chart-line", desc: "白金作家孵化器，奠定网文王朝.", detail: "2008-2015年，起点进入巅峰期，中原五白天蚕土豆、辰东、唐家三少、我吃西红柿、梦入神机统治榜单。作品IP改编热潮初现。" },
                { type: "platform", name: "飞卢小说网", imgUrl: "/static/assets/img/thirdPage专用图集/飞卢小说网.png", fallbackIcon: "fas fa-fire", desc: "2012年成立，脑洞爽文鼻祖，飞卢风席卷全网.", detail: "飞卢以'二次元、同人、系统流'为核心，独创天榜机制，日更万字，培养妖神级皮卡丘、秦家公子等大神，引领网文快节奏爽文潮流。" },
                { type: "platform", name: "17k小说网", imgUrl: "/static/assets/img/thirdPage专用图集/17k小说网.png", fallbackIcon: "fas fa-book", desc: "老牌平台，诞生《修罗武神》等经典.", detail: "17k曾与起点分庭抗礼，培养失落叶、烟雨江南等作家，后逐渐转型。" },
                { type: "writer", name: "天蚕土豆", imgUrl: "/static/assets/img/thirdPage专用图集/天蚕土豆.png", fallbackIcon: "fas fa-crown", desc: "《斗破苍穹》玄幻至高神，全网点击破百亿.", detail: "天蚕土豆，本名李虎。代表作《斗破苍穹》《武动乾坤》《大主宰》。退婚流、异火流开创者，网文史上最具影响力作家之一，作品长期霸占各大榜单，飞卢风鼻祖灵感来源。" },
                { type: "writer", name: "唐家三少", imgUrl: "/static/assets/img/thirdPage专用图集/唐家三少.png", fallbackIcon: "fas fa-trophy", desc: "《斗罗大陆》系列作家，作家富豪榜榜首.", detail: "唐家三少，连续多年蝉联网络作家富豪榜榜首。《斗罗大陆》系列改编动漫、游戏大获成功，是网文IP商业化最成功的作家之一，创作字数超4000万。" },
                { type: "writer", name: "辰东", imgUrl: "/static/assets/img/thirdPage专用图集/辰东.png", fallbackIcon: "fas fa-mountain", desc: "《遮天》《完美世界》宏大世界观缔造者.", detail: "辰东以悬念和热血著称，构建'辰东宇宙'，作品动画化播放量破百亿，粉丝称为'坑神'。" },
                { type: "platform", name: "番茄小说", imgUrl: "/static/assets/img/thirdPage专用图集/番茄小说网.png", fallbackIcon: "fab fa-readme", desc: "2019年崛起，免费阅读颠覆者.", detail: "字节跳动旗下免费阅读平台，日活超8000万，依托算法推荐迅速成为国民级App，捧红《我在精神病院学斩神》等爆款，重塑网文生态。" }
            ]
        },
        explosive: {
            name: "🔥 多元爆发",
            year: "2015-至今",
            items: [
                { type: "platform", name: "飞卢小说网", imgUrl: "/static/assets/img/thirdPage专用图集/飞卢小说网.png", fallbackIcon: "fas fa-bolt", desc: "脑洞宇宙霸主，天榜大神层出不穷.", detail: "飞卢天榜成为行业风向标，日更过万、题材裂变极快。代表作品《神豪：从零踏上世界巅峰》《综漫：从零开始组建神群》长期霸榜。飞卢风（系统流、数据流、无敌流）被全网模仿。" },
                { type: "platform", name: "番茄小说", imgUrl: "/static/assets/img/thirdPage专用图集/番茄小说网.png", fallbackIcon: "fab fa-readme", desc: "免费阅读霸主，新作者孵化器.", detail: "2020年后番茄小说日活持续增长，成为网文最大流量池。采用免费+广告模式，降低阅读门槛，大量新生代作者借此平台崭露头角。" },
                { type: "platform", name: "七猫小说", imgUrl: "/static/assets/img/thirdPage专用图集/七猫中文网.png", fallbackIcon: "fas fa-cat", desc: "免费阅读新势力，主打下沉市场.", detail: "七猫小说2018年上线，通过激励广告和红包裂变迅速扩张，日活超3000万。大量收购版权，与阅文、中文在线合作，成为免费阅读重要一极。" },
                { type: "writer", name: "会说话的肘子", imgUrl: "/static/assets/img/thirdPage专用图集/会说话的肘子.png", fallbackIcon: "fas fa-laugh", desc: "《大王饶命》破纪录，幽默吐槽流宗师.", detail: "肘子凭借《大王饶命》创造起点中文网首订纪录，幽默反套路风格深受年轻读者喜爱，开创'灵气复苏流'轻喜剧风格。" },
                { type: "writer", name: "卖报小郎君", imgUrl: "/static/assets/img/thirdPage专用图集/卖报的小郎君.png", fallbackIcon: "fas fa-ghost", desc: "《大奉打更人》现象级破圈作品.", detail: "《大奉打更人》2020年度现象级作品，融合探案、仙侠、轻喜剧，刷新起点多项订阅纪录，影视改编备受期待。" },
                { type: "trend", name: "飞卢天榜大神群", imgUrl: "/static/assets/img/thirdPage专用图集/飞卢天榜大神群.png", fallbackIcon: "fas fa-users", desc: "妖神级皮卡丘、秦家公子、白魔海…脑洞众神.", detail: "飞卢平台孵化新一代网文大神，以脑洞、系统、快节奏著称。妖神级皮卡丘《综漫：从零开始组建神群》、秦家公子《全球杀戮》、白魔海《神豪》长期霸占天榜，引领飞卢风潮。" }
            ]
        }
    };

    let currentEra = "golden";
    let chartInstance = null;   // 保存图表实例

    // 渲染一级标签
    function renderEras() {
        const container = document.getElementById('tpEraStrip');
        container.innerHTML = '';
        for (const [key, val] of Object.entries(eraData)) {
            const div = document.createElement('div');
            div.className = `era-card ${key === currentEra ? 'active' : ''}`;
            div.innerHTML = `
                <div class="era-icon">${val.name.charAt(0)}</div>
                <div class="era-name">${val.name}</div>
                <div class="era-year">${val.year}</div>
            `;
            div.addEventListener('click', () => {
                currentEra = key;
                renderEras();
                renderSecondaryItems();
                animateCards();
            });
            container.appendChild(div);
        }
    }

    // 渲染二级卡片
    function renderSecondaryItems() {
        const grid = document.getElementById('tpSecondaryGrid');
        const items = eraData[currentEra].items;
        grid.innerHTML = '';
        items.forEach((item) => {
            const card = document.createElement('div');
            card.className = 'glow-card';
            const imgHtml = `<div class="card-img"><img src="${item.imgUrl || '#'}" alt="${item.name}" style="width:100%;height:100%;object-fit:cover;" onerror="this.style.display='none'; this.parentNode.innerHTML='<i class=\'${item.fallbackIcon}\' style=\'font-size:3rem;color:#FFD966;\'></i>'"></div>`;
            card.innerHTML = `
                ${imgHtml}
                <div class="card-title">${item.name}</div>
                <div class="card-desc">${item.desc}</div>
                <div class="card-badge"><i class="fas fa-chevron-circle-right"></i> 点击燃爆详情</div>
            `;
            card.addEventListener('click', (e) => {
                e.stopPropagation();
                showModal(item);
            });
            grid.appendChild(card);
        });
    }

    // 三级模态框 (背景模糊图片 + 圆形头像)
    function showModal(item) {
        const modal = document.getElementById('tpDetailModal');
        const modalBgBlur = document.getElementById('tpModalBgBlur');
        const modalImgDiv = document.getElementById('tpModalImg');
        const modalTitle = document.getElementById('tpModalTitle');
        const modalDesc = document.getElementById('tpModalDesc');

        let bgImageUrl = item.imgUrl;
        if (!bgImageUrl || bgImageUrl === '#') bgImageUrl = null;

        if (bgImageUrl) {
            modalBgBlur.style.backgroundImage = `url('${bgImageUrl}')`;
            modalBgBlur.style.backgroundSize = 'cover';
            modalBgBlur.style.backgroundPosition = 'center';
        } else {
            modalBgBlur.style.backgroundImage = 'none';
        }

        let fullDetail = item.detail;
        if (item.name === '起点中文网') fullDetail = `📖 起点中文网发展历程：2002年成立，2003年推出VIP付费制度，奠定网文商业模式。孵化了天蚕土豆、辰东、唐家三少等大神，作品《斗罗大陆》《斗破苍穹》《诡秘之主》等成为经典。起点目前仍是付费阅读龙头，IP改编产量最高。`;
        else if (item.name === '飞卢小说网') fullDetail = `⚡ 飞卢小说网发展历程：2012年成立，独创"飞卢风"--快节奏、系统流、数据流。天榜机制激励作者日更过万。代表作品《全球杀戮》《综漫：从零开始组建神群》《神豪》。飞卢已经成为脑洞爽文的第一阵地，影响全网创作风格。`;
        else if (item.name === '番茄小说') fullDetail = `🍅 番茄小说发展历程：2019年字节跳动推出，免费阅读+广告模式，依托算法推荐迅速崛起。日活超8000万，捧红《我在精神病院学斩神》《开局地摊卖大力》等爆款。番茄以流量优势吸引大量作者入驻，成为新生代作家的首选平台。`;
        else if (item.name === '七猫小说') fullDetail = `🐱 七猫小说发展历程：2018年上线，主打免费阅读+激励广告，通过红包裂变迅速扩张。与阅文、中文在线等版权方合作，日活超3000万。七猫在下沉市场表现强劲，是免费阅读领域的重要力量。`;
        else if (item.name === '天蚕土豆') fullDetail = `👑 天蚕土豆（本名李虎）：代表作《斗破苍穹》《武动乾坤》《大主宰》《元尊》。其作品长期占据各大榜单首位，开创"退婚流""异火流""废柴逆袭"等经典套路。全网点击量数百亿，是玄幻网文无可争议的至高神。其写作风格深刻影响了飞卢及全网作者。`;
        else if (item.name === '唐家三少') fullDetail = `🏆 唐家三少（本名张威）：代表作《斗罗大陆》系列、《神印王座》《琴帝》。连续多年蝉联网络作家富豪榜榜首，作品《斗罗大陆》动画播放量破百亿，是网文IP商业化的标杆。创作总字数超4000万字，被称为"网文劳模"。`;
        else if (item.name === '辰东') fullDetail = `⛰️ 辰东（本名杨振东）：代表作《神墓》《遮天》《完美世界》《圣墟》。以宏大世界观、悬念迭起著称，构建"辰东宇宙"。作品多次登顶百度搜索风云榜，动画改编热度极高，粉丝粘性极强。`;
        else if (item.name === '会说话的肘子') fullDetail = `😂 会说话的肘子：代表作《大王饶命》《夜的命名术》。其中《大王饶命》创下起点中文网首订纪录，幽默吐槽风格独树一帜，开创"灵气复苏流"轻喜剧风，是新生代作家中的领军人物。`;
        else if (item.name === '卖报小郎君') fullDetail = `👻 卖报小郎君：代表作《大奉打更人》，融合探案、仙侠、轻喜剧，成为2020年度现象级爆款，刷新起点多项订阅纪录，影视改编备受期待。`;
        else if (item.name === '飞卢天榜大神群') fullDetail = `🌟 飞卢天榜众神：包括"妖神级皮卡丘"（《综漫：从零开始组建神群》）、"秦家公子"（《全球杀戮》）、"白魔海"（《神豪》）、"神刺"、"酣歌"等。他们以日更过万、极致脑洞著称，天榜作品成为行业风向标，引领飞卢风席卷全网。`;

        modalImgDiv.innerHTML = '';
        if (item.imgUrl) {
            const img = document.createElement('img');
            img.src = item.imgUrl;
            img.style.width = '100%';
            img.style.height = '100%';
            img.style.objectFit = 'cover';
            img.onerror = () => { modalImgDiv.innerHTML = `<i class="${item.fallbackIcon}" style="font-size:4rem;color:#FFD966;"></i>`; };
            modalImgDiv.appendChild(img);
        } else {
            modalImgDiv.innerHTML = `<i class="${item.fallbackIcon}" style="font-size:4rem;color:#FFD966;"></i>`;
        }
        modalTitle.innerHTML = item.name;
        modalDesc.innerHTML = fullDetail;
        modal.classList.add('active');
        gsap.fromTo('#tpModalContent', { scale: 0.8, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.4, ease: "back.out" });
    }

    function closeModal() {
        document.getElementById('tpDetailModal').classList.remove('active');
        document.getElementById('tpModalBgBlur').style.backgroundImage = 'none';
    }

    function animateCards() {
        const cards = document.querySelectorAll('#panel-timeline .glow-card');
        gsap.fromTo(cards, { y: 30, opacity: 0, stagger: 0.05 }, { y: 0, opacity: 1, duration: 0.6, stagger: 0.08, ease: "power2.out" });
    }

    // 粒子背景
    function initParticles() {
        const canvas = document.getElementById('tpParticleCanvas');
        const ctx = canvas.getContext('2d');
        let width = window.innerWidth, height = window.innerHeight;
        let particles = [];
        const PARTICLE_COUNT = 140;
        function resizeCanvas() {
            width = window.innerWidth;
            height = window.innerHeight;
            canvas.width = width;
            canvas.height = height;
        }
        window.addEventListener('resize', resizeCanvas);
        resizeCanvas();
        for (let i = 0; i < PARTICLE_COUNT; i++) {
            particles.push({
                x: Math.random() * width,
                y: Math.random() * height,
                radius: Math.random() * 2 + 1,
                alpha: Math.random() * 0.5 + 0.2,
                speedX: (Math.random() - 0.5) * 0.3,
                speedY: (Math.random() - 0.5) * 0.2,
            });
        }
        function draw() {
            if (!ctx) return;
            ctx.clearRect(0, 0, width, height);
            for (let p of particles) {
                ctx.beginPath();
                ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
                ctx.fillStyle = `rgba(99, 212, 212, ${p.alpha})`;
                ctx.fill();
                p.x += p.speedX;
                p.y += p.speedY;
                if (p.x < 0) p.x = width;
                if (p.x > width) p.x = 0;
                if (p.y < 0) p.y = height;
                if (p.y > height) p.y = 0;
            }
            requestAnimationFrame(draw);
        }
        draw();
    }

    // 图表初始化 + 交互筛选
    function initChart() {
        const chartDom = document.getElementById('tpTrendChart');
        chartInstance = echarts.init(chartDom);
        const years = ['2015', '2016', '2017', '2018', '2019', '2020', '2021', '2022', '2023', '2024', '2025'];
        const seriesMap = {
            market: { name: '网文市场规模(亿元)', data: [70, 90, 120, 160, 210, 280, 370, 420, 480, 540, 620], yAxisIndex: 0, color: '#63D4D4', type: 'line' },
            qidian: { name: '起点MAU(百万人)', data: [12, 14, 16, 18, 20, 22, 23, 24, 25, 26, 27], yAxisIndex: 1, color: '#4CAF50', type: 'line' },
            feilu: { name: '飞卢MAU(百万人)', data: [0.8, 1.2, 2.0, 3.5, 6.5, 12, 22, 35, 48, 62, 78], yAxisIndex: 1, color: '#FFB347', type: 'line' },
            fanqie: { name: '番茄MAU(百万人)', data: [0, 0, 0, 0, 2.5, 18, 42, 58, 72, 80, 85], yAxisIndex: 1, color: '#FF5E7E', type: 'line' },
            qimao: { name: '七猫MAU(百万人)', data: [0, 0, 0, 0, 0, 3, 12, 24, 30, 32, 34], yAxisIndex: 1, color: '#9C27B0', type: 'line' }
        };

        const allSeries = Object.values(seriesMap).map(s => ({
            name: s.name,
            type: s.type,
            smooth: true,
            symbol: s.name.includes('市场规模') ? 'circle' : (s.name.includes('起点') ? 'diamond' : (s.name.includes('番茄') ? 'roundRect' : 'circle')),
            symbolSize: 6,
            data: s.data,
            yAxisIndex: s.yAxisIndex,
            lineStyle: { width: 2.5, color: s.color, shadowBlur: 8 },
            areaStyle: s.name.includes('市场规模') ? { opacity: 0.15, color: s.color } : undefined,
            itemStyle: { color: s.color, borderColor: '#fff', borderWidth: 1 }
        }));

        const option = {
            backgroundColor: 'transparent',
            tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, backgroundColor: 'rgba(0,0,0,0.7)', borderColor: '#63D4D4', formatter: function(params) {
                let res = params[0].axisValue + '<br/>';
                params.forEach(p => { res += `${p.marker} ${p.seriesName}: ${p.value} ${p.seriesName.includes('市场规模') ? '亿元' : '百万人'}<br/>`; });
                return res;
            } },
            legend: { data: allSeries.map(s => s.name), textStyle: { color: '#f0f3ff' }, right: 10, top: 0 },
            grid: { left: '8%', right: '8%', top: '15%', bottom: '12%', containLabel: true },
            dataZoom: [{ type: 'inside', start: 0, end: 100 }, { type: 'slider', start: 0, end: 100, bottom: 10, handleSize: '80%', textStyle: { color: '#ccc' } }],
            xAxis: { type: 'category', data: years, axisLabel: { color: '#b8d8fc', rotate: 30 }, axisLine: { lineStyle: { color: '#63D4D4' } } },
            yAxis: [
                { type: 'value', name: '市场规模 (亿元)', nameTextStyle: { color: '#FFD966' }, axisLabel: { color: '#cce5ff' }, splitLine: { lineStyle: { color: '#2e4a6e' } } },
                { type: 'value', name: '月活用户 (百万人)', nameTextStyle: { color: '#FFB347' }, axisLabel: { color: '#FFE0A3' }, splitLine: { show: false } }
            ],
            series: allSeries
        };
        chartInstance.setOption(option);

        // 筛选按钮交互
        const filterChips = document.querySelectorAll('#tpChartFilterBar .filter-chip[data-series]');
        const resetBtn = document.getElementById('tpResetChartBtn');
        const seriesStatus = {
            market: true, qidian: true, feilu: true, fanqie: true, qimao: true
        };
        function updateChartByStatus() {
            const newSeries = [];
            for (let [key, visible] of Object.entries(seriesStatus)) {
                if (visible) {
                    const s = seriesMap[key];
                    newSeries.push({
                        name: s.name, type: s.type, smooth: true, symbolSize: 6, data: s.data,
                        yAxisIndex: s.yAxisIndex, lineStyle: { width: 2.5, color: s.color, shadowBlur: 8 },
                        areaStyle: s.name.includes('市场规模') ? { opacity: 0.15, color: s.color } : undefined,
                        itemStyle: { color: s.color, borderColor: '#fff', borderWidth: 1 }
                    });
                }
            }
            chartInstance.setOption({ series: newSeries }, { notMerge: false });
        }
        function refreshFilterUI() {
            filterChips.forEach(chip => {
                const seriesKey = chip.getAttribute('data-series');
                if (seriesStatus[seriesKey]) chip.classList.add('active');
                else chip.classList.remove('active');
            });
        }
        filterChips.forEach(chip => {
            chip.addEventListener('click', () => {
                const key = chip.getAttribute('data-series');
                seriesStatus[key] = !seriesStatus[key];
                updateChartByStatus();
                refreshFilterUI();
            });
        });
        resetBtn.addEventListener('click', () => {
            for (let k in seriesStatus) seriesStatus[k] = true;
            updateChartByStatus();
            refreshFilterUI();
            chartInstance.dispatchAction({ type: 'dataZoom', start: 0, end: 100 });
        });
        window.addEventListener('resize', () => chartInstance.resize());
    }

    // ========== 评论系统 ==========
    const COMMENT_PAGE = 'thirdPage';
    
    function loadComments() {
        fetch(`/myApp/getComments/?page=${COMMENT_PAGE}`)
            .then(res => res.json())
            .then(data => {
                if (data.code === 200) {
                    renderComments(data.data);
                }
            })
            .catch(err => console.error('加载评论失败:', err));
    }
    
    function escapeAttr(s) {
        if (s == null) return '';
        return String(s).replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/'/g, '&#39;');
    }
    
    function commentAvatarHtml(c) {
        const letter = c.username ? c.username.charAt(0).toUpperCase() : 'U';
        const url = (c.avatar || '').trim();
        if (url && url.indexOf('default-avatar') === -1) {
            return `<div class="comment-avatar has-img"><img src="${escapeAttr(url)}" alt="" onerror="this.onerror=null;this.parentElement.classList.remove('has-img');this.parentElement.textContent='${letter}';"></div>`;
        }
        return `<div class="comment-avatar">${letter}</div>`;
    }
    
    function renderComments(comments) {
        const list = document.getElementById('tpCommentList');
        if (!comments || comments.length === 0) {
            list.innerHTML = `
                <div class="no-comments">
                    <i class="fas fa-star"></i>
                    <div>暂无星语，来发表第一条吧！</div>
                </div>
            `;
            return;
        }
        
        list.innerHTML = comments.map(c => `
            <div class="comment-item">
                ${commentAvatarHtml(c)}
                <div class="comment-content">
                    <div class="comment-user">${c.username || '匿名用户'}</div>
                    <div class="comment-text">${escapeHtml(c.content)}</div>
                    <div class="comment-time">${c.time}</div>
                </div>
            </div>
        `).join('');
    }
    
    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
    
    document.getElementById('tpSubmitComment').addEventListener('click', function() {
        const input = document.getElementById('tpCommentInput');
        const content = input.value.trim();
        
        if (!content) {
            alert('请输入评论内容');
            return;
        }
        
        const formData = new FormData();
        formData.append('page', COMMENT_PAGE);
        formData.append('content', content);
        
        fetch('/myApp/addComment/', {
            method: 'POST',
            body: formData
        })
        .then(res => res.json())
        .then(data => {
            if (data.code === 200) {
                input.value = '';
                loadComments();
                alert('评论成功！');
            } else {
                alert(data.msg || '评论失败');
            }
        })
        .catch(err => {
            console.error('评论失败:', err);
            alert('评论失败，请稍后重试');
        });
    });
    
    // 页面加载时获取评论
    loadComments();

    function init() {
        initParticles();
        renderEras();
        renderSecondaryItems();
        initChart();
        animateCards();
        document.getElementById('tpCloseModalBtn').addEventListener('click', closeModal);
        window.addEventListener('click', (e) => { if (e.target === document.getElementById('tpDetailModal')) closeModal(); });
    }

  global.thirdPageModule = {
    _inited: false,
    init: function () {
      if (this._inited) return;
      this._inited = true;
      init();
    },
    resize: function () {
      try {
        if (chartInstance) chartInstance.resize();
      } catch (e) {}
    }
  };
})(window);
