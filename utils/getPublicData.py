# -*- coding: utf-8 -*-
import os
import pandas as pd
import traceback
import jieba
# 缓存数据
_novelData = None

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
    return _novelData

def getnovelData():
    """获取小说数据 - 返回字典列表供 Django 模板使用"""
    try:
        df = _load_data()
        # 转换为字典列表，每行一个字典，并添加 id 字段
        data_list = []
        for idx, row in df.iterrows():
            d = row.to_dict()
            # 用 _internal_id 作为 id
            d['id'] = d.get('_internal_id', idx + 1)
            data_list.append(d)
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
        df['read_range'] = pd.cut(df['allRead'], bins=bins, labels=labels)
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
        df['word_range'] = pd.cut(df['wordNum'], bins=bins, labels=labels)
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
        df['read_range'] = pd.cut(df['allRead'], bins=bins, labels=labels)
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

        # 分词统计
        word_count = {}
        for title in titles:
            if not isinstance(title, str):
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
        df['word_range'] = pd.cut(df['wordNum'], bins=bins, labels=labels)
        result = df.groupby('word_range', observed=False).size().reset_index(name='count')
        return result.values.tolist()
    except Exception as e:
        print(f"getnovelWordNumRangeByType error: {e}")
        return []


# ============================================================
#  词云专用数据接口（支持按类型筛选 + 趋势预测）
# ============================================================

def _get_stop_words():
    """通用停用词表"""
    return set([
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


def _tokenize_titles(titles, min_len=2):
    """对标题列表进行分词统计"""
    stop = _get_stop_words()
    wc = {}
    for title in titles:
        if not isinstance(title, str):
            continue
        words = jieba.lcut(title)
        for w in words:
            w = w.strip()
            if w in stop or len(w) < min_len:
                continue
            wc[w] = wc.get(w, 0) + 1
    return wc


def getWordCloudData(novel_type='all', top_n=120):
    """
    获取词云数据，支持按小说类型筛选。
    返回格式：
    [
        {
            'word': '重生',
            'count': 892,          # 出现次数
            'novelCount': 45,     # 涉及小说数
            'dominantType': '玄幻', # 主导类型
        },
        ...
    ]
    """
    try:
        df = _load_data()

        # 按类型筛选
        if novel_type != 'all' and novel_type:
            df = df[df['type'] == novel_type]

        titles = df['title'].dropna().tolist()
        wc = _tokenize_titles(titles)

        # 计算每个词涉及的 novelCount
        # 遍历每本书，标记书中含该词
        word_novels = {}  # word -> set of titles
        for title in titles:
            if not isinstance(title, str):
                continue
            words = jieba.lcut(title)
            seen = set()
            for w in words:
                w = w.strip()
                if w not in wc:
                    continue
                if w not in seen:
                    if w not in word_novels:
                        word_novels[w] = set()
                    word_novels[w].add(title)
                    seen.add(w)

        # 找出每个词的主导类型
        word_types = {}
        for title, row in df[df['title'].isin(titles)].set_index('title').iterrows():
            if not isinstance(title, str):
                continue
            words = jieba.lcut(title)
            for w in words:
                w = w.strip()
                if w not in wc:
                    continue
                if w not in word_types:
                    word_types[w] = {}
                t = str(row.get('type', '未知'))
                word_types[w][t] = word_types[w].get(t, 0) + 1

        dominant = {}
        for w, type_counts in word_types.items():
            dominant[w] = max(type_counts, key=type_counts.get)

        # 排序
        sorted_words = sorted(wc.items(), key=lambda x: x[1], reverse=True)[:top_n]

        result = []
        for w, count in sorted_words:
            result.append({
                'word': w,
                'count': count,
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
    try:
        from datetime import datetime, timedelta

        df = _load_data()

        # 全部词云数据作为基准
        all_wc = _tokenize_titles(df['title'].dropna().tolist())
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

                recent_wc = _tokenize_titles(recent_df['title'].dropna().tolist())
                early_wc = _tokenize_titles(early_df['title'].dropna().tolist())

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
        return result[:top_n]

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
        for w in top_words:
            count = all_wc.get(w, 0)
            # 找含该词的所有小说
            mask = df['title'].fillna('').str.contains(w)
            subset = df[mask]
            if len(subset) == 0:
                continue
            # 平均阅读量作为热度代理
            avg_read = subset['allRead'].mean() if 'allRead' in df.columns else 0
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

        bins = [0, 10000, 100000, 500000, 1000000, 5000000, float('inf')]
        labels = ['1万以下', '1-10万', '10-50万', '50-100万', '100-500万', '500万以上']
        df['range'] = pd.cut(df['allRead'], bins=bins, labels=labels)
        result = df.groupby('range', observed=False).size().reset_index(name='count')
        return [(str(row['range']), int(row['count'])) for _, row in result.iterrows()]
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

        bins = [0, 100000, 300000, 500000, 1000000, 2000000, float('inf')]
        labels = ['10万以下', '10-30万', '30-50万', '50-100万', '100-200万', '200万以上']
        df['range'] = pd.cut(df['wordNum'], bins=bins, labels=labels)
        result = df.groupby('range', observed=False).size().reset_index(name='count')
        return [(str(row['range']), int(row['count'])) for _, row in result.iterrows()]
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

        author_map = {}
        for _, row in df.iterrows():
            a = str(row.get('author', '未知作者'))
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

        # 按标题去重（保留月票数最高的版本）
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

        # 按标题去重（保留连更天数最长的版本）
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

        bins = [0, 100, 500, 1000, 5000, 10000, 50000, float('inf')]
        labels = ['100以下', '100-500', '500-1千', '1千-5千', '5千-1万', '1万-5万', '5万以上']
        df['range'] = pd.cut(df['monthTicket'], bins=bins, labels=labels)
        result = df.groupby('range', observed=False).size().reset_index(name='count')
        return [(str(row['range']), int(row['count'])) for _, row in result.iterrows()]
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

        bins = [0, 100, 365, 730, 1000, 1500, 2000, float('inf')]
        labels = ['100天以下', '100-365天', '1-2年', '2-3年', '3-4年', '4-5年', '5年以上']
        df['range'] = pd.cut(df['authorDays'], bins=bins, labels=labels)
        result = df.groupby('range', observed=False).size().reset_index(name='count')
        return [(str(row['range']), int(row['count'])) for _, row in result.iterrows()]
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

        bins = [0, 7, 7.5, 8, 8.5, 9, 10.1]
        labels = ['7分以下', '7-7.5分', '7.5-8分', '8-8.5分', '8.5-9分', '9分以上']
        df['range'] = pd.cut(df['rate'], bins=bins, labels=labels)
        result = df.groupby('range', observed=False).size().reset_index(name='count')
        return [(str(row['range']), int(row['count'])) for _, row in result.iterrows()]
    except Exception as e:
        print(f"getTypeScoreDistribution error: {e}")
        return []