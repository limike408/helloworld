# -*- coding: utf-8 -*-
import os
import re
import pandas as pd
import traceback
import jieba
# 缓存数据
_novelData = None
# 字典列表只构建一次，避免每次请求对整表 iterrows（aiChat 等会多次调用 getnovelData）
_novelData_list_cache = None

# firstPage：词云/趋势/分类图表通过 Django 缓存跨 worker 共享（CSV mtime + 版本号参与 key）
_FIRSTPAGE_TCACHE_VER = 2


def _novel_csv_mtime():
    try:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        csv_path = os.path.join(base_dir, 'novelData.csv')
        return int(os.path.getmtime(csv_path))
    except OSError:
        return 0


def _fp_django_cache_key(kind, *parts):
    return f'fp:{_FIRSTPAGE_TCACHE_VER}:{_novel_csv_mtime()}:{kind}:{":".join(str(p) for p in parts)}'


def _fp_cache_get(key):
    try:
        from django.core.cache import cache
        return cache.get(key)
    except Exception:
        return None


def _fp_cache_set(key, value, timeout=None):
    try:
        from django.core.cache import cache
        cache.set(key, value, timeout or 86400 * 7)
    except Exception:
        pass

def _load_data():
    """加载 CSV 数据，自动检测编码"""
    global _novelData
    if _novelData is None:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        csv_path = os.path.join(base_dir, 'novelData.csv')
        # 先尝试 utf-8，失败则尝试 gbk（中文 Windows 常见）
        for enc in ['utf-8', 'gbk', 'gb18030', 'utf-8-sig']:
            try:
                _novelData = pd.read_csv(csv_path, encoding=enc)
                print(f"[getPublicData] CSV 加载成功，编码: {enc}，共 {len(_novelData)} 条数据")
                break
            except UnicodeDecodeError:
                continue
        # 为每条数据补充 id（从 1 开始，使用 detailLink 作为唯一标识）
        if 'detailLink' in _novelData.columns:
            # 用 detailLink 的 hash 作为 id
            _novelData['_internal_id'] = range(1, len(_novelData) + 1)
    # 始终返回副本，避免各统计函数对 DataFrame 原地赋值污染全局缓存
    return _novelData.copy()

def getnovelData():
    """获取小说数据 - 返回字典列表供 Django 模板使用（结果内存缓存，勿原地修改列表）"""
    global _novelData_list_cache
    if _novelData_list_cache is not None:
        return _novelData_list_cache
    try:
        df = _load_data()
        # 转换为字典列表，每行一个字典，并添加 id 字段
        data_list = []
        for idx, row in df.iterrows():
            d = row.to_dict()
            # 用 _internal_id 作为 id
            d['id'] = d.get('_internal_id', idx + 1)
            data_list.append(d)
        _novelData_list_cache = data_list
        return data_list
    except Exception as e:
        print(f"getnovelData 错误: {e}")
        traceback.print_exc()
        return []

def getTopRead():
    """总阅读量Top10"""
    try:
        df = _load_data()
        result = df.nlargest(10, 'allRead')[['title', 'author', 'allRead', 'type']]
        return result.values.tolist()
    except Exception as e:
        print(f"getTopRead error: {e}")
        return []

def getTopReward():
    """总赞赏Top10"""
    try:
        df = _load_data()
        # 获取赞赏最多的作者，包含更多信息
        result = df.nlargest(10, 'reward')[['authorImg', 'author', 'authorWork', 'authorWords', 'authorDays', 'reward']]
        return result.values.tolist()
    except Exception as e:
        print(f"getTopReward error: {e}")
        return []

def gettypeAvgRead():
    """各类型平均阅读量"""
    try:
        df = _load_data()
        result = df.groupby('type')['allRead'].mean().reset_index()
        result = result.sort_values('allRead', ascending=False)
        return result.values.tolist()
    except Exception as e:
        print(f"gettypeAvgRead error: {e}")
        return []

def getTopMTicket():
    """最高月票Top10"""
    try:
        df = _load_data()
        result = df.nlargest(10, 'monthTicket')[['title', 'author', 'monthTicket', 'type']]
        return result.values.tolist()
    except Exception as e:
        print(f"getTopMTicket error: {e}")
        return []

def getnovelTypeMRF():
    """各类型最大阅读和鲜花"""
    try:
        df = _load_data()
        if 'allFlower' not in df.columns:
            return []
        # 按类型分组，找到最大阅读量
        idx = df.groupby('type')['allRead'].idxmax()
        result = df.loc[idx, ['type', 'title', 'author', 'allRead', 'allFlower']]
        return result.values.tolist()
    except Exception as e:
        print(f"getnovelTypeMRF error: {e}")
        return []

def getnovelMaxshare():
    """各类型最大分享"""
    try:
        df = _load_data()
        if 'shareNum' not in df.columns:
            return []
        idx = df.groupby('type')['shareNum'].idxmax()
        result = df.loc[idx, ['type', 'title', 'author', 'shareNum']]
        return result.values.tolist()
    except Exception as e:
        print(f"getnovelMaxShare error: {e}")
        return []

def getnovelType():
    """各类型小说数量"""
    try:
        df = _load_data()
        result = df.groupby('type').size().reset_index(name='count')
        result = result.sort_values('count', ascending=False)
        return result.values.tolist()
    except Exception as e:
        print(f"getnovelType error: {e}")
        return []

def getnovelReadRange():
    """阅读量分布"""
    try:
        df = _load_data()
        bins = [0, 10000, 100000, 1000000, 10000000, float('inf')]
        labels = ['0-1万', '1-10万', '10-100万', '100-1000万', '1000万以上']
        df['read_range'] = pd.cut(df['allRead'], bins=bins, labels=labels, include_lowest=True)
        result = df.groupby('read_range', observed=False).size().reset_index(name='count')
        return result.values.tolist()
    except Exception as e:
        print(f"getnovelReadRange error: {e}")
        return []

def getnovelWordNumRange():
    """字数分布"""
    try:
        df = _load_data()
        bins = [0, 100000, 500000, 1000000, 2000000, float('inf')]
        labels = ['0-10万', '10-50万', '50-100万', '100-200万', '200万以上']
        df['word_range'] = pd.cut(df['wordNum'], bins=bins, labels=labels, include_lowest=True)
        result = df.groupby('word_range', observed=False).size().reset_index(name='count')
        return result.values.tolist()
    except Exception as e:
        print(f"getnovelWordNumRange error: {e}")
        return []

def getnovelallFlowerTop():
    """各类型鲜花Top"""
    try:
        df = _load_data()
        if 'allFlower' not in df.columns:
            return []
        idx = df.groupby('type')['allFlower'].idxmax()
        result = df.loc[idx, ['type', 'title', 'author', 'allFlower']]
        return result.values.tolist()
    except Exception as e:
        print(f"getnovelallFlowerTop error: {e}")
        return []

def getauthorDayTop():
    """作者创作天数Top10"""
    try:
        df = _load_data()
        if 'updateTime' in df.columns:
            result = df.nlargest(10, 'authorDays')[['author', 'authorDays']]
        else:
            result = df.groupby('author').size().reset_index(name='count')
            result = result.nlargest(10, 'count')
        return result.values.tolist()
    except Exception as e:
        print(f"getauthorDayTop error: {e}")
        return []

def getauthorMaxWord():
    """各类型作者最大字数"""
    try:
        df = _load_data()
        author_words = df.groupby(['type', 'author'])['wordNum'].sum().reset_index()
        idx = author_words.groupby('type')['wordNum'].idxmax()
        result = author_words.loc[idx]
        return result.values.tolist()
    except Exception as e:
        print(f"getauthorMaxWord error: {e}")
        return []

def getnovelMonthCount():
    """月度统计"""
    try:
        df = _load_data()
        if 'updateTime' not in df.columns:
            return []
        df['month'] = pd.to_datetime(df['updateTime']).dt.to_period('M')
        result = df.groupby('month').size().reset_index(name='count')
        return result.values.tolist()
    except Exception as e:
        print(f"getnovelMonthCount error: {e}")
        return []

def getnovelMonthRead():
    """月度最大阅读"""
    try:
        df = _load_data()
        if 'updateTime' not in df.columns:
            return []
        df['month'] = pd.to_datetime(df['updateTime']).dt.to_period('M')
        idx = df.groupby('month')['allRead'].idxmax()
        result = df.loc[idx, ['month', 'title', 'author', 'allRead']]
        return result.values.tolist()
    except Exception as e:
        print(f"getnovelMonthRead error: {e}")
        return []

def getnovelYearRead():
    """年度最大阅读"""
    try:
        df = _load_data()
        if 'updateTime' not in df.columns:
            return []
        df['year'] = pd.to_datetime(df['updateTime']).dt.year
        idx = df.groupby('year')['allRead'].idxmax()
        result = df.loc[idx, ['year', 'title', 'author', 'allRead']]
        return result.values.tolist()
    except Exception as e:
        print(f"getnovelYearRead error: {e}")
        return []

def getnovelReadRangeByType(novel_type):
    """指定类型的阅读量分布"""
    try:
        df = _load_data()
        # 筛选指定类型
        df = df[df['type'] == novel_type]
        if len(df) == 0:
            return []
        
        bins = [0, 10000, 100000, 1000000, 10000000, float('inf')]
        labels = ['0-1万', '1-10万', '10-100万', '100-1000万', '1000万以上']
        df['read_range'] = pd.cut(df['allRead'], bins=bins, labels=labels, include_lowest=True)
        result = df.groupby('read_range', observed=False).size().reset_index(name='count')
        return result.values.tolist()
    except Exception as e:
        print(f"getnovelReadRangeByType error: {e}")
        return []

def getNovelTitleWordCloud(top_n=150):
    """从所有小说名称中提取高频词，用于词云展示"""

    try:
        df = _load_data()
        titles = df['title'].tolist()

        # 停用词
        stop_words = set([
            '的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一',
            '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看',
            '好', '自己', '这', '他', '她', '它', '们', '那', '被', '从', '把', '得',
            '让', '用', '对', '还', '而', '与', '能', '什么', '吗', '吧', '呢', '啊',
            '哦', '呀', '么', '哈', '嗯', '但', '却', '又', '只', '已', '之', '以',
            '所', '其', '及', '或', '如', '中', '大', '为', '个', '这个', '那个',
            '一个', '之', '也', '来', '做', '给', '过', '当', '下', '可', '最',
            '比', '更', '些', '才', '将', '因', '此', '等', '则', '每', '向',
            '后', '里', '出', '多', '时', '年', '种', '长', '间', '后', '方',
            '前', '生', '二', '三', '四', '五', '六', '七', '八', '九', '十',
            '百', '千', '万', '第', '几', '如何', '怎么', '这样', '那样', '可以',
            '应该', '可能', '已经', '虽然', '如果', '因为', '所以', '但是', '不过',
            '开始', '现在', '然后', '于是', '同时', '之后', '以前', '之间', '进行',
            '以上', '以下', '通过', '关于', '以及', '或者', '而且', '但是', '因此',
            '可以', '不是', '没有', '自己', '我们', '他们', '你们', '她们',
            '这', '那个', '什么', '这么', '那么', '哪里', '谁', '多少',
            '：', '，', '。', '！', '？', '、', '；', '"', '"', '（', '）', '【',
            '】', '《', '》', '…', '—', '\n', '\t', ' ', '：',
        ])
        stop_words |= set(_get_feilu_wordcloud_extra_stop())

        # 分词统计
        word_count = {}
        for title in titles:
            if not isinstance(title, str):
                continue
            title = _strip_feilu_disclaimer(title)
            if not title:
                continue
            words = jieba.lcut(title)
            for w in words:
                w = w.strip()
                # 不再过滤单字，保留所有词和字（除了停用词）
                if w in stop_words:
                    continue
                word_count[w] = word_count.get(w, 0) + 1

        # 排序取 top_n
        sorted_words = sorted(word_count.items(), key=lambda x: x[1], reverse=True)[:top_n]
        # 转成前端需要的格式 [{name, value}, ...]
        result = [{"name": w, "value": c} for w, c in sorted_words]
        return result
    except Exception as e:
        print(f"getNovelTitleWordCloud error: {e}")
        import traceback
        traceback.print_exc()
        return []

def predictTrendingWords(top_n=20):
    """
    热词预测：基于小说标题文本挖掘，预测未来趋势热词。
    策略：
    1. 识别新兴领域词汇（近半年内出现的词）
    2. 计算词汇上升指数（出现频率的增长斜率）
    3. 识别热点题材关键词（当前热门主题）
    """
    try:
        import re
        from datetime import datetime, timedelta

        df = _load_data()

        # 获取时间列（如果有的话，用updateTime；否则根据行顺序估算）
        if 'updateTime' in df.columns:
            df['updateTime'] = pd.to_datetime(df['updateTime'], errors='coerce')
            latest_date = df['updateTime'].max()
            six_months_ago = latest_date - timedelta(days=180)

            # 按月份分组统计词频
            df['month'] = df['updateTime'].dt.to_period('M')
            all_months = sorted(df['month'].dropna().unique())
            if len(all_months) < 2:
                # 数据不足，使用整体频率
                return getNovelTitleWordCloud(top_n=top_n)

            recent_months = [m for m in all_months if m >= pd.Period(six_months_ago, freq='M')]
            if len(recent_months) < 1:
                recent_months = all_months[-3:]

            # 近期词频 vs 早期词频（计算增长率）
            stop_words = set([
                '的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一',
                '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看',
                '好', '自己', '这', '他', '她', '它', '们', '那', '被', '从', '把', '得',
                '让', '用', '对', '还', '而', '与', '能', '什么', '吗', '吧', '呢', '啊',
                '哦', '呀', '么', '哈', '嗯', '但', '却', '又', '只', '已', '之', '以',
                '所', '其', '及', '或', '如', '中', '大', '为', '个', '这个', '那个',
                '一个', '来', '做', '给', '过', '当', '下', '可', '最',
                '比', '更', '些', '才', '将', '因', '此', '等', '则', '每', '向',
                '后', '里', '出', '多', '时', '年', '种', '长', '间', '方',
                '前', '生', '二', '三', '四', '五', '六', '七', '八', '九', '十',
                '百', '千', '万', '第', '几', '如何', '怎么', '这样', '那样', '可以',
                '应该', '可能', '已经', '虽然', '如果', '因为', '所以', '但是', '不过',
                '开始', '现在', '然后', '于是', '同时', '之后', '以前', '之间', '进行',
                '以上', '以下', '通过', '关于', '以及', '或者', '而且', '因此',
                '不是', '没有', '自己', '我们', '他们', '你们', '她们',
                '那个', '什么', '这么', '那么', '哪里', '谁', '多少',
                '：', '，', '。', '！', '？', '、', '；', '"', '"', '（', '）', '【',
                '】', '《', '》', '…', '—', '\n', '\t', ' ',
            ])
            stop_words |= set(_get_feilu_wordcloud_extra_stop())

            # 近3个月词频
            recent_period = recent_months[-1] if recent_months else all_months[-1]
            early_period = recent_months[0] if len(recent_months) >= 2 else all_months[0]

            recent_df = df[df['month'] == recent_period]
            early_df = df[df['month'] == early_period]

            recent_titles = recent_df['title'].dropna().tolist()
            early_titles = early_df['title'].dropna().tolist()

            def count_words(titles):
                wc = {}
                for title in titles:
                    if not isinstance(title, str):
                        continue
                    title = _strip_feilu_disclaimer(title)
                    if not title:
                        continue
                    words = jieba.lcut(title)
                    for w in words:
                        w = w.strip()
                        if w in stop_words or len(w) < 2:
                            continue
                        wc[w] = wc.get(w, 0) + 1
                return wc

            recent_wc = count_words(recent_titles)
            early_wc = count_words(early_titles)

            # 计算上升指数 = (近期频率 + 1) / (早期频率 + 1)
            all_words = set(recent_wc.keys()) | set(early_wc.keys())
            scores = {}
            for w in all_words:
                r = recent_wc.get(w, 0)
                e = early_wc.get(w, 0)
                # 上升指数：近期出现次数 * (1 + 增长率)
                if e == 0:
                    growth = r * 2 if r > 0 else 0
                else:
                    growth = (r - e) / e
                # 得分 = 近期频率 * 增长系数
                score = r * (1 + max(growth, 0))
                scores[w] = {'score': score, 'recent': r, 'early': e, 'growth': growth}

            # 取TOP词
            sorted_words = sorted(scores.items(), key=lambda x: x[1]['score'], reverse=True)[:top_n]
            result = [
                {
                    "name": w,
                    "value": int(s['recent']),
                    "earlyValue": int(s['early']),
                    "growthRate": round(s['growth'] * 100, 1),
                    "trend": "up" if s['growth'] > 0 else ("new" if s['early'] == 0 else "down"),
                    "predictLabel": "🔥 热门" if s['growth'] > 0.5 else ("⭐ 新兴" if s['early'] == 0 else ("→ 平稳" if s['growth'] >= -0.1 else "↓ 下降"))
                }
                for w, s in sorted_words
            ]
            return result
        else:
            # 无时间数据，返回常规热词
            return getNovelTitleWordCloud(top_n=top_n)
    except Exception as e:
        print(f"predictTrendingWords error: {e}")
        import traceback
        traceback.print_exc()
        return []

def getnovelWordNumRangeByType(novel_type):
    """指定类型的字数分布"""
    try:
        df = _load_data()
        # 筛选指定类型
        df = df[df['type'] == novel_type]
        if len(df) == 0:
            return []
        
        bins = [0, 100000, 500000, 1000000, 2000000, float('inf')]
        labels = ['0-10万', '10-50万', '50-100万', '100-200万', '200万以上']
        df['word_range'] = pd.cut(df['wordNum'], bins=bins, labels=labels, include_lowest=True)
        result = df.groupby('word_range', observed=False).size().reset_index(name='count')
        return result.values.tolist()
    except Exception as e:
        print(f"getnovelWordNumRangeByType error: {e}")
        return []


# ============================================================
#  词云专用数据接口（支持按类型筛选 + 趋势预测）
# ============================================================

# 飞卢小说网简介/标题中反复出现的免责声明（整段剥离 + 分词停用）
_FEILU_DISCLAIMER_FULL_STRIPS = (
    '【飞卢小说网独家签约小说：飞卢小说网提醒您：本小说及人物纯属虚构，如有雷同，纯属巧合，切勿模仿。',
    '飞卢小说网独家签约小说：飞卢小说网提醒您：本小说及人物纯属虚构，如有雷同，纯属巧合，切勿模仿。',
    '飞卢小说网提醒您：本小说及人物纯属虚构，如有雷同，纯属巧合，切勿模仿。',
    '本小说及人物纯属虚构，如有雷同，纯属巧合，切勿模仿。',
)
_FEILU_DISCLAIMER_PREFIX_STRIPS = (
    '【飞卢小说网独家签约小说：',
    '飞卢小说网独家签约小说：',
)
_FEILU_WORDCLOUD_STOP_CACHE = None


def _strip_feilu_disclaimer(text):
    """从标题/简介中移除飞卢免责声明，减少词云与词频中的模板词。"""
    if not isinstance(text, str):
        return ''
    s = text.strip()
    if not s:
        return ''
    for frag in _FEILU_DISCLAIMER_FULL_STRIPS:
        s = s.replace(frag, '')
    for frag in _FEILU_DISCLAIMER_PREFIX_STRIPS:
        s = s.replace(frag, '')
    # 残余「飞卢小说网提醒您：……」整句
    s = re.sub(r'飞卢小说网提醒您：[^。\n]*(?:。|$)', '', s)
    return s.strip()


def _get_feilu_wordcloud_extra_stop():
    """
    免责声明全文经 jieba 切分得到的词 + 品牌短语，一律不进词云。
    排除「小说」「人物」：否则全库正文高频词会被误杀；这两字主要靠 _strip_feilu_disclaimer 去掉模板来源。
    """
    global _FEILU_WORDCLOUD_STOP_CACHE
    if _FEILU_WORDCLOUD_STOP_CACHE is not None:
        return _FEILU_WORDCLOUD_STOP_CACHE
    disclaimer = (
        '【飞卢小说网独家签约小说：飞卢小说网提醒您：本小说及人物纯属虚构，'
        '如有雷同，纯属巧合，切勿模仿。'
    )
    skip_too_generic = frozenset({'小说', '人物'})
    words = set()
    for w in jieba.lcut(disclaimer):
        w = w.strip()
        if len(w) >= 2 and w not in skip_too_generic:
            words.add(w)
    words.update([
        '飞卢小说网', '飞卢小说', '独家签约', '签约小说', '小说网',
        '飞卢小说网独家签约小说', '飞卢小说网提醒您', '本小说及人物纯属虚构',
        '纯属虚构', '如有雷同', '纯属巧合', '切勿模仿', '提醒您',
    ])
    _FEILU_WORDCLOUD_STOP_CACHE = frozenset(words)
    return _FEILU_WORDCLOUD_STOP_CACHE


def _get_stop_words():
    """通用停用词表"""
    base = set([
        '的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一',
        '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看',
        '好', '自己', '这', '他', '她', '它', '们', '那', '被', '从', '把', '得',
        '让', '用', '对', '还', '而', '与', '能', '什么', '吗', '吧', '呢', '啊',
        '哦', '呀', '么', '哈', '嗯', '但', '却', '又', '只', '已', '之', '以',
        '所', '其', '及', '或', '如', '中', '大', '为', '个', '这个', '那个',
        '一个', '来', '做', '给', '过', '当', '下', '可', '最',
        '比', '更', '些', '才', '将', '因', '此', '等', '则', '每', '向',
        '后', '里', '出', '多', '时', '年', '种', '长', '间', '方',
        '前', '生', '二', '三', '四', '五', '六', '七', '八', '九', '十',
        '百', '千', '万', '第', '几', '如何', '怎么', '这样', '那样', '可以',
        '应该', '可能', '已经', '虽然', '如果', '因为', '所以', '但是', '不过',
        '开始', '现在', '然后', '于是', '同时', '之后', '以前', '之间', '进行',
        '以上', '以下', '通过', '关于', '以及', '或者', '而且', '因此',
        '不是', '没有', '自己', '我们', '他们', '你们', '她们',
        '那个', '什么', '这么', '那么', '哪里', '谁', '多少',
        '：', '，', '。', '！', '？', '、', '；', '"', '"', '（', '）', '【',
        '】', '《', '》', '…', '—', '\n', '\t', ' ',
    ])
    base |= set(_get_feilu_wordcloud_extra_stop())
    return base


def _tokenize_titles(titles, min_len=2):
    """对标题列表进行分词统计"""
    stop = _get_stop_words()
    wc = {}
    for title in titles:
        if not isinstance(title, str):
            continue
        title = _strip_feilu_disclaimer(title)
        if not title:
            continue
        words = jieba.lcut(title)
        for w in words:
            w = w.strip()
            if w in stop or len(w) < min_len:
                continue
            wc[w] = wc.get(w, 0) + 1
    return wc


def _row_texts_from_df(df):
    """每行：标题 + 简介全文，与 CSV 全量一致（词云/趋势共用）。"""
    texts = []
    has_intro = '简介' in df.columns
    for _, row in df.iterrows():
        title = row.get('title')
        if pd.isna(title):
            continue
        title = _strip_feilu_disclaimer(str(title).strip())
        if not title:
            continue
        intro = ''
        if has_intro:
            raw_intro = row.get('简介')
            if pd.notna(raw_intro):
                intro = _strip_feilu_disclaimer(str(raw_intro).strip())
        texts.append(f'{title} {intro}'.strip())
    return texts


def _tokenize_corpus(texts):
    """与 getWordCloudData 相同规则的分词统计（全文语料）。"""
    stop = _get_stop_words()
    wc = {}
    for text in texts:
        if not isinstance(text, str) or not text.strip():
            continue
        for w in jieba.lcut(text):
            w = w.strip()
            if len(w) < 2 or w in stop:
                continue
            wc[w] = wc.get(w, 0) + 1
    return wc


def _subset_rows_containing_word(df, w):
    """标题或简介包含该词的作品子集（趋势加权用）。"""
    try:
        if '简介' in df.columns:
            comb = df['title'].fillna('').astype(str) + ' ' + df['简介'].fillna('').astype(str)
        else:
            comb = df['title'].fillna('').astype(str)
        return df[comb.str.contains(w, regex=False, na=False)]
    except Exception:
        return df[df['title'].fillna('').astype(str).str.contains(w, regex=False, na=False)]


def get_word_cloud_by_all_types(top_n=400):
    """
    单次遍历 novelData：对「全部」及每个 type 分别用「小说标题 + 简介全文」分词统计。
    返回 dict: {'all': [...], '玄幻奇幻': [...], ...}，键与 CSV 的 type 列一致。
    前端按筛选类型直接取对应列表，避免用 dominantType 二次过滤导致该类型词大量丢失。
    """
    ck = _fp_django_cache_key('wc', top_n)
    cached = _fp_cache_get(ck)
    if cached is not None:
        return cached
    from collections import defaultdict

    try:
        df = _load_data()
        stop = _get_stop_words()
        wc_all = {}
        word_novels_all = defaultdict(set)
        word_type_freq = defaultdict(lambda: defaultdict(int))

        per_type_wc = defaultdict(lambda: defaultdict(int))
        per_type_word_books = defaultdict(lambda: defaultdict(set))

        for _, row in df.iterrows():
            title = row.get('title')
            if pd.isna(title):
                continue
            title = _strip_feilu_disclaimer(str(title).strip())
            if not title:
                continue
            intro = ''
            if '简介' in df.columns:
                raw_intro = row.get('简介')
                if pd.notna(raw_intro):
                    intro = _strip_feilu_disclaimer(str(raw_intro).strip())
            text = f'{title} {intro}'.strip()
            book_id = row.get('detailLink') or title
            typ = str(row.get('type', '未知') or '未知')

            words = jieba.lcut(text)
            seen_in_book = set()
            for w in words:
                w = w.strip()
                if len(w) < 2 or w in stop:
                    continue
                wc_all[w] = wc_all.get(w, 0) + 1
                word_type_freq[w][typ] += 1
                per_type_wc[typ][w] += 1
                if w not in seen_in_book:
                    word_novels_all[w].add(book_id)
                    per_type_word_books[typ][w].add(book_id)
                    seen_in_book.add(w)

        def build_list(wc_dict, novel_sets_map, top_n_local, dom_override=None):
            if not wc_dict:
                return []
            sorted_words = sorted(wc_dict.items(), key=lambda x: x[1], reverse=True)[:top_n_local]
            out = []
            for word, count in sorted_words:
                if dom_override is not None:
                    dom = dom_override
                else:
                    dom = '未知'
                    if word_type_freq[word]:
                        dom = max(word_type_freq[word], key=word_type_freq[word].get)
                out.append({
                    'word': word,
                    'count': int(count),
                    'novelCount': len(novel_sets_map.get(word, set())),
                    'dominantType': dom,
                })
            return out

        result = {'all': build_list(wc_all, word_novels_all, top_n)}

        for typ in sorted(per_type_wc.keys()):
            wc_t = dict(per_type_wc[typ])
            df_t = df[df['type'] == typ] if 'type' in df.columns else df.iloc[0:0]
            if not wc_t and len(df_t) > 0:
                tname = str(typ).strip()
                if len(tname) >= 2:
                    bids = set()
                    for _, r in df_t.iterrows():
                        bids.add(r.get('detailLink') or r.get('title'))
                    wc_t = {tname: len(df_t)}
                    ns = {tname: bids}
                    result[typ] = build_list(wc_t, ns, top_n, dom_override=str(typ))
                else:
                    result[typ] = []
                continue

            novel_sets = {w: per_type_word_books[typ][w] for w in wc_t}
            result[typ] = build_list(wc_t, novel_sets, top_n, dom_override=str(typ))

        _fp_cache_set(ck, result)
        return result
    except Exception as e:
        print(f"get_word_cloud_by_all_types error: {e}")
        import traceback
        traceback.print_exc()
        return {'all': []}


def getWordCloudData(novel_type='all', top_n=120):
    """
    获取词云数据，支持按小说类型筛选。
    基于标题 + 简介全文分词，保证有 CSV 即有词条。
    """
    try:
        df = _load_data()
        if novel_type != 'all' and novel_type:
            df = df[df['type'] == novel_type].copy()

        stop = _get_stop_words()
        wc = {}
        word_novels = {}
        word_types = {}

        for _, row in df.iterrows():
            title = row.get('title')
            if pd.isna(title):
                continue
            title = _strip_feilu_disclaimer(str(title).strip())
            if not title:
                continue
            intro = ''
            if '简介' in df.columns:
                raw_intro = row.get('简介')
                if pd.notna(raw_intro):
                    intro = _strip_feilu_disclaimer(str(raw_intro).strip())
            text = f'{title} {intro}'.strip()
            book_id = row.get('detailLink') or title
            typ = str(row.get('type', '未知'))

            words = jieba.lcut(text)
            seen_in_book = set()
            for w in words:
                w = w.strip()
                if len(w) < 2 or w in stop:
                    continue
                wc[w] = wc.get(w, 0) + 1
                if w not in word_types:
                    word_types[w] = {}
                word_types[w][typ] = word_types[w].get(typ, 0) + 1
                if w not in seen_in_book:
                    word_novels.setdefault(w, set()).add(book_id)
                    seen_in_book.add(w)

        # 分词仍为空时，用类型名作为兜底词云
        if not wc and len(df) > 0:
            for _, row in df.iterrows():
                t = str(row.get('type', '') or '').strip()
                if len(t) < 2:
                    continue
                wc[t] = wc.get(t, 0) + 1
                bid = row.get('detailLink') or row.get('title')
                word_novels.setdefault(t, set()).add(bid)
                if t not in word_types:
                    word_types[t] = {}
                word_types[t][t] = word_types[t].get(t, 0) + 1

        dominant = {}
        for w, type_counts in word_types.items():
            if type_counts:
                dominant[w] = max(type_counts, key=type_counts.get)
            else:
                dominant[w] = '未知'

        sorted_words = sorted(wc.items(), key=lambda x: x[1], reverse=True)[:top_n]

        result = []
        for w, count in sorted_words:
            result.append({
                'word': w,
                'count': int(count),
                'novelCount': len(word_novels.get(w, set())),
                'dominantType': dominant.get(w, '未知'),
            })

        return result
    except Exception as e:
        print(f"getWordCloudData error: {e}")
        import traceback
        traceback.print_exc()
        return []


def getWordCloudTrend(top_n=30):
    """
    获取词云热词的上升/下降趋势预测。
    策略：
    1. 有时间数据 → 比较近期 vs 早期词频增长率
    2. 无时间数据 → 用小说阅读量作为权重估算热度
    返回格式：
    [
        {
            'word': '神豪',
            'trend': 'rising',       # rising | falling | stable | new
            'growthRate': 35.6,      # 增长率 %
            'label': '🔥 急速上升',
            'recentCount': 45,
        },
        ...
    ]
    """
    ck = _fp_django_cache_key('trend', top_n)
    cached = _fp_cache_get(ck)
    if cached is not None:
        return cached
    try:
        from datetime import datetime, timedelta

        df = _load_data()

        # 标题+简介全文作为基准（与 getWordCloudData 语料一致）
        all_wc = _tokenize_corpus(_row_texts_from_df(df))
        sorted_all = sorted(all_wc.items(), key=lambda x: x[1], reverse=True)
        top_words = [w for w, _ in sorted_all[:top_n * 2]]

        result = []

        # 方案A：有 updateTime 列
        if 'updateTime' in df.columns:
            df['updateTime'] = pd.to_datetime(df['updateTime'], errors='coerce')
            latest = df['updateTime'].max()
            cutoff = latest - timedelta(days=180)
            df['month'] = df['updateTime'].dt.to_period('M')
            months = sorted(df['month'].dropna().unique())
            if len(months) >= 2:
                recent_month = months[-1]
                early_month = months[0]
                recent_df = df[df['month'] == recent_month]
                early_df = df[df['month'] == early_month]

                recent_wc = _tokenize_corpus(_row_texts_from_df(recent_df))
                early_wc = _tokenize_corpus(_row_texts_from_df(early_df))

                for w in top_words:
                    r = recent_wc.get(w, 0)
                    e = early_wc.get(w, 0)
                    if e == 0:
                        growth = r * 200 if r > 0 else 0
                        trend = 'new'
                    else:
                        growth = round((r - e) / e * 100, 1)
                        trend = 'rising' if growth > 10 else ('falling' if growth < -10 else 'stable')

                    label_map = {
                        'rising': f'🔥 急速上升 +{growth}%',
                        'falling': f'📉 热度下降 {growth}%',
                        'stable': f'➡️ 趋势平稳',
                        'new': f'⭐ 新兴词汇',
                    }
                    result.append({
                        'word': w,
                        'trend': trend,
                        'growthRate': growth,
                        'label': label_map.get(trend, ''),
                        'recentCount': r,
                    })
            else:
                result = _trend_by_read_weight(top_words, df, all_wc)

        # 方案B：无时间数据 → 用阅读量加权
        else:
            result = _trend_by_read_weight(top_words, df, all_wc)

        # 按增长率排序取 top_n
        result.sort(key=lambda x: x['growthRate'], reverse=True)
        out = result[:top_n]
        _fp_cache_set(ck, out)
        return out

    except Exception as e:
        print(f"getWordCloudTrend error: {e}")
        import traceback
        traceback.print_exc()
        return []


def _trend_by_read_weight(top_words, df, all_wc):
    """
    无时间数据时，基于阅读量计算热词趋势权重。
    高阅读量 + 低出现率 → 上升潜力词
    """
    try:
        result = []
        if '简介' in df.columns:
            comb_col = df['title'].fillna('').astype(str) + ' ' + df['简介'].fillna('').astype(str)
        else:
            comb_col = df['title'].fillna('').astype(str)
        for w in top_words:
            count = all_wc.get(w, 0)
            subset = df[comb_col.str.contains(w, regex=False, na=False)]
            if len(subset) == 0:
                continue
            # 平均阅读量作为热度代理
            if 'allRead' in subset.columns:
                avg_read = float(pd.to_numeric(subset['allRead'], errors='coerce').fillna(0).mean())
            else:
                avg_read = 0.0
            # 综合得分：出现次数 * log(平均阅读量)
            score = count * (1 + (avg_read / 1e8))
            growth = round(score / 10, 1)
            trend = 'rising' if growth > 20 else ('stable' if growth > 5 else 'falling')
            label_map = {
                'rising': f'🔥 急速上升 +{growth}%',
                'falling': f'📉 热度下降 {growth}%',
                'stable': f'➡️ 趋势平稳',
            }
            result.append({
                'word': w,
                'trend': trend,
                'growthRate': growth,
                'label': label_map.get(trend, ''),
                'recentCount': count,
            })
        return result
    except Exception as e:
        print(f"_trend_by_read_weight error: {e}")
        return []


# ============================================================
#  firstPage 分类切换专用数据接口
# ============================================================

def _compute_reading_distribution(df):
    """已筛选类型且非空的 DataFrame，返回阅读量区间分布。"""
    try:
        d = df.copy()
        bins = [0, 10000, 100000, 500000, 1000000, 5000000, float('inf')]
        labels = ['1万以下', '1-10万', '10-50万', '50-100万', '100-500万', '500万以上']
        d['range'] = pd.cut(d['allRead'], bins=bins, labels=labels, include_lowest=True)
        result = d.groupby('range', observed=False).size().reset_index(name='count')
        return [(str(row['range']), int(row['count'])) for _, row in result.iterrows()]
    except Exception as e:
        print(f"_compute_reading_distribution error: {e}")
        return []


def _compute_wordcount_distribution(df):
    try:
        d = df.copy()
        bins = [0, 100000, 300000, 500000, 1000000, 2000000, float('inf')]
        labels = ['10万以下', '10-30万', '30-50万', '50-100万', '100-200万', '200万以上']
        d['range'] = pd.cut(d['wordNum'], bins=bins, labels=labels, include_lowest=True)
        result = d.groupby('range', observed=False).size().reset_index(name='count')
        return [(str(row['range']), int(row['count'])) for _, row in result.iterrows()]
    except Exception as e:
        print(f"_compute_wordcount_distribution error: {e}")
        return []


def _compute_score_distribution(df):
    try:
        d = df.copy()
        bins = [0, 7, 7.5, 8, 8.5, 9, 10.1]
        labels = ['7分以下', '7-7.5分', '7.5-8分', '8-8.5分', '8.5-9分', '9分以上']
        d['range'] = pd.cut(d['rate'], bins=bins, labels=labels, include_lowest=True)
        result = d.groupby('range', observed=False).size().reset_index(name='count')
        return [(str(row['range']), int(row['count'])) for _, row in result.iterrows()]
    except Exception as e:
        print(f"_compute_score_distribution error: {e}")
        return []


def _is_placeholder_author_name(author):
    """CSV 常见占位作者，参与排行会盖住真实作者（如「--」合计阅读常居第一）。"""
    if author is None or (isinstance(author, float) and pd.isna(author)):
        return True
    s = str(author).strip()
    if not s:
        return True
    low = s.lower()
    if low in ('nan', 'none', 'null', '#n/a'):
        return True
    if s in ('--', '—', '－', '-', '未知', '未知作者', '佚名', '无'):
        return True
    if set(s) <= {'-', '—', '－', ' '}:  # 仅横杠与空白
        return True
    return False


def _compute_top_authors(df, metric='allRead', top_n=5):
    try:
        author_map = {}
        for _, row in df.iterrows():
            a = str(row.get('author', '未知作者')).strip()
            if _is_placeholder_author_name(a):
                continue
            if a not in author_map:
                author_map[a] = {'read': 0, 'flower': 0, 'works': 0}
            author_map[a]['read'] += int(row.get('allRead', 0) or 0)
            author_map[a]['flower'] += int(row.get('allFlower', 0) or 0)
            author_map[a]['works'] += 1
        sort_key = 'read' if metric == 'allRead' else 'flower'
        sorted_authors = sorted(author_map.items(), key=lambda x: x[1][sort_key], reverse=True)[:top_n]
        return [
            {'author': str(a), 'read': int(s['read']), 'flower': int(s['flower']), 'works': int(s['works'])}
            for a, s in sorted_authors
        ]
    except Exception as e:
        print(f"_compute_top_authors error: {e}")
        return []


def _compute_top_novels(df, metric='allRead', top_n=5):
    try:
        field = 'allRead' if metric == 'allRead' else 'allFlower'
        df_sorted = df.nlargest(top_n, field)
        return [
            {
                'title': str(row.get('title', '')),
                'author': str(row.get('author', '')),
                'read': int(row.get('allRead', 0) or 0),
                'flower': int(row.get('allFlower', 0) or 0),
                'rate': float(row.get('rate', 0) or 0),
            }
            for _, row in df_sorted.iterrows()
        ]
    except Exception as e:
        print(f"_compute_top_novels error: {e}")
        return []


def _compute_month_ticket_dist(df, top_n=10):
    try:
        df_dedup = df.sort_values('monthTicket', ascending=False).drop_duplicates(subset=['title'], keep='first')
        df_sorted = df_dedup.nlargest(min(top_n, len(df_dedup)), 'monthTicket')
        result = []
        for _, row in df_sorted.iterrows():
            result.append({
                'title': str(row.get('title', '')),
                'monthTicket': int(row.get('monthTicket', 0) or 0),
                'monthRead': int(row.get('monthRead', 0) or 0),
                'monthFlower': int(row.get('monthFlower', 0) or 0),
            })
        return result
    except Exception as e:
        print(f"_compute_month_ticket_dist error: {e}")
        return []


def _compute_author_days_dist(df, top_n=10):
    try:
        df_dedup = df.sort_values('authorDays', ascending=False).drop_duplicates(subset=['title'], keep='first')
        df_sorted = df_dedup.nlargest(min(top_n, len(df_dedup)), 'authorDays')
        result = []
        for _, row in df_sorted.iterrows():
            result.append({
                'title': str(row.get('title', '')),
                'author': str(row.get('author', '')),
                'authorDays': int(row.get('authorDays', 0) or 0),
                'wordNum': int(row.get('wordNum', 0) or 0),
            })
        return result
    except Exception as e:
        print(f"_compute_author_days_dist error: {e}")
        return []


def _compute_month_ticket_range(df):
    try:
        d = df.copy()
        bins = [0, 100, 500, 1000, 5000, 10000, 50000, float('inf')]
        labels = ['100以下', '100-500', '500-1千', '1千-5千', '5千-1万', '1万-5万', '5万以上']
        d['range'] = pd.cut(d['monthTicket'], bins=bins, labels=labels, include_lowest=True)
        result = d.groupby('range', observed=False).size().reset_index(name='count')
        return [(str(row['range']), int(row['count'])) for _, row in result.iterrows()]
    except Exception as e:
        print(f"_compute_month_ticket_range error: {e}")
        return []


def _compute_author_days_range(df):
    try:
        d = df.copy()
        bins = [0, 100, 365, 730, 1000, 1500, 2000, float('inf')]
        labels = ['100天以下', '100-365天', '1-2年', '2-3年', '3-4年', '4-5年', '5年以上']
        d['range'] = pd.cut(d['authorDays'], bins=bins, labels=labels, include_lowest=True)
        result = d.groupby('range', observed=False).size().reset_index(name='count')
        return [(str(row['range']), int(row['count'])) for _, row in result.iterrows()]
    except Exception as e:
        print(f"_compute_author_days_range error: {e}")
        return []


def get_firstpage_type_chart_data():
    """
    firstPage 专用：一次加载 CSV，按类型批量生成分类图表数据（避免每个指标重复 _load_data）。
    结果跨进程缓存，与单条 getType* 接口数值一致。
    """
    ck = _fp_django_cache_key('tc')
    cached = _fp_cache_get(ck)
    if cached is not None:
        return cached
    empty_block = {
        'readDist': [], 'wordDist': [], 'scoreDist': [],
        'topAuthors': [], 'topNovels': [],
        'monthTicketTop': [], 'authorDaysTop': [],
        'monthTicketRange': [], 'authorDaysRange': [],
    }
    try:
        df = _load_data()
        if len(df) == 0:
            _fp_cache_set(ck, {})
            return {}
        types = sorted({str(t).strip() for t in df['type'].dropna() if t and str(t).strip()})
        all_types = ['all'] + types
        out = {}
        for t in all_types:
            df_t = df if t == 'all' else df[df['type'] == t]
            if len(df_t) == 0:
                out[t] = dict(empty_block)
                continue
            out[t] = {
                'readDist': _compute_reading_distribution(df_t),
                'wordDist': _compute_wordcount_distribution(df_t),
                'scoreDist': _compute_score_distribution(df_t),
                'topAuthors': _compute_top_authors(df_t, metric='allRead', top_n=10),
                'topNovels': _compute_top_novels(df_t, metric='allRead', top_n=10),
                'monthTicketTop': _compute_month_ticket_dist(df_t, top_n=10),
                'authorDaysTop': _compute_author_days_dist(df_t, top_n=10),
                'monthTicketRange': _compute_month_ticket_range(df_t),
                'authorDaysRange': _compute_author_days_range(df_t),
            }
        _fp_cache_set(ck, out)
        return out
    except Exception as e:
        print(f"get_firstpage_type_chart_data error: {e}")
        traceback.print_exc()
        return {}


def getTypeReadingDistribution(novel_type='all'):
    """
    获取指定类型的阅读量分布区间（用于分类页替换'类型分布'图）
    返回: [(区间名, 数量), ...]
    """
    try:
        df = _load_data()
        if novel_type != 'all' and novel_type:
            df = df[df['type'] == novel_type].copy()
        if len(df) == 0:
            return []
        return _compute_reading_distribution(df)
    except Exception as e:
        print(f"getTypeReadingDistribution error: {e}")
        return []


def getTypeWordCountDistribution(novel_type='all'):
    """
    获取指定类型的字数区间分布（用于分类页替换'各类型平均阅读量'图）
    返回: [(区间名, 数量), ...]
    """
    try:
        df = _load_data()
        if novel_type != 'all' and novel_type:
            df = df[df['type'] == novel_type].copy()
        if len(df) == 0:
            return []
        return _compute_wordcount_distribution(df)
    except Exception as e:
        print(f"getTypeWordCountDistribution error: {e}")
        return []


def getTypeTopAuthors(novel_type='all', metric='allRead', top_n=5):
    """
    获取指定类型的 TOP 作者（按累计阅读/鲜花排序）
    返回: [{author, read, flower, works}, ...]
    """
    try:
        df = _load_data()
        if novel_type != 'all' and novel_type:
            df = df[df['type'] == novel_type]
        if len(df) == 0:
            return []
        return _compute_top_authors(df, metric=metric, top_n=top_n)
    except Exception as e:
        print(f"getTypeTopAuthors error: {e}")
        return []


def getTypeTopNovels(novel_type='all', metric='allRead', top_n=5):
    """
    获取指定类型的 TOP 小说
    返回: [{title, author, read, flower, rate}, ...]
    """
    try:
        df = _load_data()
        if novel_type != 'all' and novel_type:
            df = df[df['type'] == novel_type]
        if len(df) == 0:
            return []
        return _compute_top_novels(df, metric=metric, top_n=top_n)
    except Exception as e:
        print(f"getTypeTopNovels error: {e}")
        return []


def getTypeMonthTicketDist(novel_type='all', top_n=10):
    """
    获取指定类型的月票TOP10小说（用于分类筛选后的月票分析图）
    返回: [{title, monthTicket, monthRead, monthFlower}, ...]
    """
    try:
        df = _load_data()
        if novel_type != 'all' and novel_type:
            df = df[df['type'] == novel_type]
        if len(df) == 0:
            return []
        return _compute_month_ticket_dist(df, top_n=top_n)
    except Exception as e:
        print(f"getTypeMonthTicketDist error: {e}")
        return []


def getTypeAuthorDaysDist(novel_type='all', top_n=10):
    """
    获取指定类型的连更天数TOP10小说（用于分类筛选后的连更天数分析图）
    返回: [{title, author, authorDays, wordNum}, ...]
    """
    try:
        df = _load_data()
        if novel_type != 'all' and novel_type:
            df = df[df['type'] == novel_type]
        if len(df) == 0:
            return []
        return _compute_author_days_dist(df, top_n=top_n)
    except Exception as e:
        print(f"getTypeAuthorDaysDist error: {e}")
        return []


def getTypeMonthTicketRange(novel_type='all'):
    """
    获取指定类型的月票区间分布
    返回: [(区间名, 数量), ...]
    """
    try:
        df = _load_data()
        if novel_type != 'all' and novel_type:
            df = df[df['type'] == novel_type].copy()
        if len(df) == 0:
            return []
        return _compute_month_ticket_range(df)
    except Exception as e:
        print(f"getTypeMonthTicketRange error: {e}")
        return []


def getTypeAuthorDaysRange(novel_type='all'):
    """
    获取指定类型的连更天数区间分布
    返回: [(区间名, 数量), ...]
    """
    try:
        df = _load_data()
        if novel_type != 'all' and novel_type:
            df = df[df['type'] == novel_type].copy()
        if len(df) == 0:
            return []
        return _compute_author_days_range(df)
    except Exception as e:
        print(f"getTypeAuthorDaysRange error: {e}")
        return []


def getTypeScoreDistribution(novel_type='all'):
    """
    获取指定类型的评分分布区间
    返回: [(区间名, 数量), ...]
    """
    try:
        df = _load_data()
        if novel_type != 'all' and novel_type:
            df = df[df['type'] == novel_type].copy()
        if len(df) == 0:
            return []
        return _compute_score_distribution(df)
    except Exception as e:
        print(f"getTypeScoreDistribution error: {e}")
        return []