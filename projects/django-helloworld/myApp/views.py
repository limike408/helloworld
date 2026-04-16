from pathlib import Path

from django.shortcuts import render, redirect
from django.urls import reverse
from django.conf import settings
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.views.decorators.cache import cache_control
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.contrib import messages
from myApp.models import *
from utils.getChartData import *
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Count, Q, Case, When
from django.utils import timezone
from datetime import timedelta
from collections import Counter
import re
import json
import math
# Create your views here.
from utils.getPublicData import *
from utils.getPublicData import (
    predictTrendingWords,
    get_word_cloud_by_all_types,
    getWordCloudTrend,
    get_firstpage_type_chart_data,
)
from utils.recommendation import get_recommendations_for_user
from utils.reader_geo_data import get_reader_geo_client_payload

_FIRSTPAGE_NOVEL_KEYS = (
    'type', 'title', 'author', 'allRead', 'allFlower', 'wordNum', 'rate',
    'monthTicket', 'authorDays', 'monthRead', 'monthFlower', 'id', 'detailLink',
    'updateTime', 'startTime',
)

_FIRSTPAGE_NUM_KEYS = (
    'allRead', 'allFlower', 'wordNum', 'rate', 'monthTicket', 'authorDays',
    'monthRead', 'monthFlower',
)

_DEFAULT_AVATAR = '/static/assets/img/default-avatar.png'


def _user_avatar_bundle(user):
    """头像 URL 与是否为用户自定义上传（非默认占位图）"""
    if not user:
        return {'user_avatar': _DEFAULT_AVATAR, 'user_has_custom_avatar': False}
    av = (getattr(user, 'avatar', None) or '').strip() or _DEFAULT_AVATAR
    custom = 'default-avatar' not in av
    return {'user_avatar': av, 'user_has_custom_avatar': custom}


def _avatar_context_for_username(uname):
    if not uname:
        return {'user_avatar': _DEFAULT_AVATAR, 'user_has_custom_avatar': False}
    try:
        return _user_avatar_bundle(User.objects.get(username=uname))
    except User.DoesNotExist:
        return {'user_avatar': _DEFAULT_AVATAR, 'user_has_custom_avatar': False}


def _match_novel_in_csv(novels, novel_id):
    """用 novelId / detailLink 在书库 CSV 中匹配一条作品。"""
    novel_info = None
    snid = str(novel_id)
    for n in novels:
        link = str(n.get('detailLink', ''))
        if (link == snid or link.endswith(snid) or
                (snid.isdigit() and snid in link)):
            novel_info = n
            break
    return novel_info


def _history_list_for_user(user_obj, limit=20):
    """个人中心 / getBrowseHistory 共用；每条含 id、count，并尽量附带 cover/detailLink（供 secondPage 等）。"""
    if not user_obj:
        return []
    novels = getnovelData()
    rows = []
    for h in History.objects.filter(user=user_obj).order_by('-id')[:limit]:
        novel_info = _match_novel_in_csv(novels, h.novelId)
        row = {
            'id': h.novelId,
            'title': novel_info.get('title', '未知小说') if novel_info else '未知小说',
            'author': novel_info.get('author', '未知') if novel_info else '未知',
            'browseTime': '最近',
            'count': getattr(h, 'count', 1) or 1,
        }
        if novel_info:
            row['cover'] = novel_info.get('cover', '') or ''
            row['detailLink'] = novel_info.get('detailLink', '') or ''
            row['type'] = novel_info.get('type', '') or ''
            intro = novel_info.get('简介') or ''
            row['intro'] = intro[:100] if intro else ''
            row['rate'] = novel_info.get('rate', 0)
            row['allRead'] = novel_info.get('allRead', 0)
        else:
            row['cover'] = ''
            row['detailLink'] = str(h.novelId)
            row['type'] = ''
            row['intro'] = ''
            row['rate'] = 0
            row['allRead'] = 0
        rows.append(row)
    return rows


def _collections_list_for_user(user_obj, limit=20):
    """个人中心 / getCollections 共用；封面优先用表中数据，空则回退书库 CSV。"""
    if not user_obj:
        return []
    novels = getnovelData()
    out = []
    for c in Collection.objects.filter(user=user_obj).order_by('-collectTime')[:limit]:
        cover = (c.cover or '').strip()
        title = (c.title or '').strip() or '未知小说'
        author = (c.author or '').strip() or '未知'
        nv = _match_novel_in_csv(novels, c.novelId)
        if nv:
            if not cover:
                cover = (nv.get('cover') or '').strip()
            if title == '未知小说':
                title = (nv.get('title') or title).strip() or '未知小说'
            if author == '未知':
                author = (nv.get('author') or author).strip() or '未知'
        out.append({
            'id': c.novelId,
            'title': title,
            'author': author,
            'cover': cover,
            'collectTime': c.collectTime.strftime('%Y-%m-%d') if c.collectTime else '最近',
        })
    return out


def favicon_view(request):
    """根路径 GET /favicon.ico 时返回 SVG，避免控制台 404。"""
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
        '<rect fill="#2c9ab3" width="32" height="32" rx="6"/>'
        '<path fill="#fff" d="M8 22V10l8-4 8 4v12l-8 4-8-4z"/></svg>'
    )
    return HttpResponse(svg, content_type='image/svg+xml')


def _coerce_firstpage_num(v):
    """CSV 中数字可能为字符串或带千分位，统一为数值供图表聚合。"""
    if v is None:
        return 0
    if isinstance(v, (int, float)):
        if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
            return 0
        return v
    s = str(v).replace(',', '').strip()
    if not s:
        return 0
    try:
        return float(s) if '.' in s else int(s)
    except (ValueError, TypeError):
        return 0


def _json_scalar_for_chart(v):
    if v is None:
        return None
    if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
        return None
    if hasattr(v, 'item'):
        try:
            x = v.item()
            if isinstance(x, float) and (math.isnan(x) or math.isinf(x)):
                return None
            return x
        except Exception:
            return str(v)
    return v


def _slim_novels_for_firstpage(novel_list):
    """firstPage 图表仅需数值与短文本字段，去掉简介/封面等，避免内联脚本过大或含非法字符。"""
    rows = []
    for n in novel_list:
        if not isinstance(n, dict):
            continue
        row = {k: _json_scalar_for_chart(n.get(k)) for k in _FIRSTPAGE_NOVEL_KEYS}
        for k in _FIRSTPAGE_NUM_KEYS:
            row[k] = _coerce_firstpage_num(row.get(k))
        rows.append(row)
    return rows


def _json_for_script(data):
    """ensure_ascii 后适合嵌入 <script>，降低 Unicode 分隔符等导致整段脚本解析失败的风险。"""
    return json.dumps(data, ensure_ascii=True, separators=(',', ':'), default=str)
def index(request):
    uanme=request.session.get('username')
    userInfo=User.objects.get(username=uanme)
    
    # 初始化所有变量
    maxNovel = maxReadNum = maxFlowNum = maxRewardNum = maxAuthor = ""
    xLineData1 = yLineData1 = yLineData2 = []
    FunnelData = []
    PieData = []
    pieXdata = []
    xData1 = yData1 = yData2 = []
    TopRewardList = []
    # 初始化推荐列表
    recommendedNovels = []
    
    try:
        maxNovel, maxReadNum, maxFlowNum, maxRewardNum, maxAuthor = getIndexData()
        xLineData1, yLineData1, yLineData2 = getIndexLineChart()
        FunnelData = getIndexFuneChart()
        PieData, pieXdata = getIndexPieChart()
        xData1, yData1, yData2 = getBarLineData()
        TopRewardList = getTopReward()[:5]
        
        # 打印到控制台
        print("maxNovel:", maxNovel)
        print("maxReadNum:", maxReadNum)
        print("maxFlowNum:", maxFlowNum)
        print("maxRewardNum:", maxRewardNum)
        # 获取推荐算法结果
        try:
            recommendedNovels = get_recommendations_for_user(uanme, top_n=5)
            print(f"推荐小说数量: {len(recommendedNovels)}")
        except Exception as e:
            print(f"推荐算法失败: {e}")
            recommendedNovels = []
        
    except Exception as e:
        print("数据加载异常:", e)
        import traceback
        traceback.print_exc()
    
    # 渲染模板
    return render(request, 'index.html', {
        'userInfo': userInfo,
        'maxNovel': maxNovel,
        'maxReadNum': maxReadNum,
        'maxFlowNum': maxFlowNum,
        'maxRewardNum': maxRewardNum,
        'maxAuthor': maxAuthor,
        'xLineData1': xLineData1,
        'yLineData1': yLineData1,
        'yLineData2': yLineData2,
        "PieData": PieData,
        "FunnelData": FunnelData,
        'xData1': xData1,
        'yData1': yData1,
        'yData2': yData2,
        "pieXdata": pieXdata,
        "TopRewardList": TopRewardList,
        "recommendedNovels": recommendedNovels
    })


def selfInfo(request):
    uanme = request.session.get('username')
    userInfo = User.objects.get(username=uanme)
    if request.method=="POST":
        # 处理头像上传
        if 'avatar' in request.FILES:
            avatar_file = request.FILES['avatar']
            # 保存文件到 static/assets/img/avatars/
            import os
            from django.conf import settings
            avatar_dir = os.path.join(settings.BASE_DIR, 'static', 'assets', 'img', 'avatars')
            os.makedirs(avatar_dir, exist_ok=True)
            # 生成唯一文件名
            import uuid
            ext = os.path.splitext(avatar_file.name)[1]
            filename = f"{uuid.uuid4().hex}{ext}"
            filepath = os.path.join(avatar_dir, filename)
            with open(filepath, 'wb+') as f:
                for chunk in avatar_file.chunks():
                    f.write(chunk)
            # 更新用户头像路径
            userInfo.avatar = f'/static/assets/img/avatars/{filename}'
            userInfo.save()
            messages.success(request,'头像更换成功')
            return HttpResponseRedirect('/myApp/selfInfo/')
        # 处理密码修改
        print(request.POST)
        res=changePwd(userInfo,request.POST)
        if res!=None:
            messages.error(request,res)
            return HttpResponseRedirect('/myApp/selfInfo/')
        userInfo=User.objects.get(username=uanme)
        messages.success(request,'密码修改成功')
    return render(request, 'selfInfo.html', {
    'userInfo': userInfo,
    })

def tableData(request):
    uanme = request.session.get('username')
    userInfo = User.objects.get(username=uanme)
    novelDataList=list(getnovelData())
    paginator = Paginator(novelDataList, 10)  # 每页显示10条数据
    page = request.GET.get('page')  # 获取当前页码
    try:
        articles_page = paginator.page(page)  # 获取当前页的数据
    except PageNotAnInteger:
        articles_page = paginator.page(1)  # 如果页码不是整数，则显示第一页
    except EmptyPage:
        articles_page = paginator.page(paginator.num_pages)  # 如果页码超出范围，则显示最后一页
    return render(request, 'tableData.html', {
            'userInfo': userInfo,
            'articles_page': articles_page
        })

def collectData(request):
    uanme = request.session.get('username')
    if not uanme:
        return render(request, 'collectData.html', {'collectList': [], 'books_json': '[]'})
    try:
        userInfo = User.objects.get(username=uanme)
    except:
        return render(request, 'collectData.html', {'collectList': [], 'books_json': '[]'})

    raw = getUserHistory(userInfo)
    collectList = []
    for book in raw:
        collectList.append({
            'title':        book.get('title', ''),
            'author':       book.get('author', ''),
            'authorImg':    book.get('authorImg', ''),
            'type':         book.get('type', ''),
            'rate':         book.get('rate', 0),
            'allRead':      book.get('allRead', 0),       # 保留原始字段名供模板使用
            'allFlower':    book.get('allFlower', 0),     # 保留原始字段名供模板使用
            'readCount':    book.get('allRead', 0),       # 新字段名供JS使用
            'monthRead':    book.get('monthRead', 0),
            'collectCount': book.get('allFlower', 0),     # 新字段名供JS使用
            'intro':        (book.get('简介') or '')[:500],
            'cover':        book.get('cover', ''),
            'wordNum':      book.get('wordNum', 0),
            'updateTime':   book.get('updateTime', ''),
            'detailLink':   book.get('detailLink', ''),
        })
    books_json = json.dumps(collectList, ensure_ascii=False)
    ctx = {
        'userInfo': userInfo,
        'collectList': collectList,
        'books_json': books_json,
    }
    ctx.update(_user_avatar_bundle(userInfo))
    return render(request, 'collectData.html', ctx)


def book3d(request):
    """3D翻书页面 - 展示用户收藏的小说"""
    uanme = request.session.get('username')
    if not uanme:
        return render(request, '3dbook.html', {'books_json': '[]', 'username': ''})
    try:
        userInfo = User.objects.get(username=uanme)
    except:
        return render(request, '3dbook.html', {'books_json': '[]', 'username': ''})

    raw = getUserHistory(userInfo)
    books = []
    for book in raw:
        books.append({
            'title':        book.get('title', ''),
            'author':       book.get('author', ''),
            'type':         book.get('type', ''),
            'rate':         book.get('rate', 0),
            'allRead':      book.get('allRead', 0),
            'allFlower':    book.get('allFlower', 0),
            'monthRead':    book.get('monthRead', 0),
            'intro':        (book.get('简介') or '')[:500],
            'cover':        book.get('cover', ''),
            'wordNum':      book.get('wordNum', 0),
            'updateTime':   book.get('updateTime', ''),
        })
    books_json = json.dumps(books, ensure_ascii=False)
    return render(request, '3dbook.html', {
        'userInfo': userInfo,
        'username': uanme,
        'books_json': books_json,
    })


def addHistory(request, novelId):
    """记录浏览历史（History 表）。AJAX 请求返回 JSON，否则重定向。"""
    is_ajax = request.META.get('HTTP_X_REQUESTED_WITH', '') == 'XMLHttpRequest'
    uname = request.session.get('username')
    if not uname:
        if is_ajax:
            return JsonResponse({'code': 401, 'msg': '请先登录'})
        return redirect('login')
    try:
        userInfo = User.objects.get(username=uname)
    except User.DoesNotExist:
        if is_ajax:
            return JsonResponse({'code': 404, 'msg': '用户不存在'})
        return redirect('login')

    try:
        existing = History.objects.filter(user=userInfo, novelId=novelId).first()
        if existing:
            existing.count += 1
            existing.save()
        else:
            History.objects.create(user=userInfo, novelId=novelId, count=1)
        print(f"浏览记录: 用户 {uname}, novelId={novelId}")
    except Exception as e:
        print(f"addHistory 失败: {e}")
        if is_ajax:
            return JsonResponse({'code': 500, 'msg': str(e)})
        return HttpResponseRedirect('/myApp/collectData/')

    if is_ajax:
        return JsonResponse({'code': 200, 'msg': 'ok'})
    return HttpResponseRedirect('/myApp/collectData/')


def delHistory(request, novelId):
    """删除单条浏览历史（AJAX返回JSON，传统请求重定向）"""
    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})

    is_ajax = request.META.get('HTTP_X_REQUESTED_WITH', '') == 'XMLHttpRequest'

    try:
        user = User.objects.get(username=uname)
        deleted, _ = History.objects.filter(user=user, novelId=novelId).delete()
        if deleted:
            if is_ajax or request.method == 'POST':
                return JsonResponse({'code': 200, 'msg': '已删除'})
            return HttpResponseRedirect('/myApp/collectData/')
        else:
            return JsonResponse({'code': 404, 'msg': '记录不存在'})
    except Exception as e:
        print(f"删除历史失败: {e}")
        if is_ajax or request.method == 'POST':
            return JsonResponse({'code': 500, 'msg': str(e)})
        return HttpResponseRedirect('/myApp/collectData/')


def typeChart(request):
    uanme = request.session.get('username')
    userInfo = User.objects.get(username=uanme)
    xLine1, yLine1, yLine2, xBar1, yBar1, pieData1 = getTypeChartData()

    return render(request, 'typeChart.html', {
        'userInfo': userInfo,
        'xLine1': xLine1,
        'yLine1': yLine1,
        'yLine2': yLine2,
        'xBar1': xBar1,
        'yBar1': yBar1,
        'pieData1': pieData1,
    })

def InfoChart(request):
    uanme = request.session.get('username')
    userInfo = User.objects.get(username=uanme)
    novelDataList = getnovelData()
    # 从字典中提取 type 字段
    typeList = list(set([x['type'] for x in novelDataList]))
    defaultType=request.GET.get("typeName") or typeList[0]
    print(defaultType)
    xData1,yData1,xData2, yData2=getNovelInfo(defaultType)
    return render(request, 'InfoChart.html', {
        'userInfo': userInfo,
        "typeList": typeList,
        "defaultType": defaultType,
        'xData1': xData1,
        'yData1': yData1,
        'xData2': xData2,
        'yData2': yData2,
    })

def wordCloud(request):
    uanme = request.session.get('username')
    userInfo = User.objects.get(username=uanme)
    wordCloudData = getNovelTitleWordCloud(top_n=150)
    trendData = predictTrendingWords(top_n=30)
    return render(request, 'wordCloud.html', {
        'userInfo': userInfo,
        'wordCloudData': wordCloudData,
        'trendData': trendData,
    })

def bubbleChart(request):
    uanme = request.session.get('username')
    userInfo = User.objects.get(username=uanme)
    bubbleData = getNovelTitleWordCloud(top_n=150)
    trendData = predictTrendingWords(top_n=30)
    return render(request, 'bubbleChart.html', {
        'userInfo': userInfo,
        'bubbleData': bubbleData,
        'trendData': trendData,
    })

def visualization(request):
    import pandas as pd, os, json

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    csv_path = os.path.join(base_dir, 'novelData.csv')
    df = pd.read_csv(csv_path, encoding='utf-8')

    # 总览
    total_novels = int(len(df))
    total_types = int(df['type'].nunique())
    total_reads = int(df['allRead'].sum())
    total_words = int(df['wordNum'].sum())

    # 类型分布
    type_counts = df['type'].value_counts()
    type_pie = [{'name': str(n), 'value': int(c)} for n, c in type_counts.items()]

    # 类型平均阅读量
    type_avg = df.groupby('type')['allRead'].mean().reset_index().sort_values('allRead', ascending=False)
    type_bar = {
        'categories': [str(n) for n in type_avg['type']],
        'reads': [round(float(r)/1e6, 2) for r in type_avg['allRead']],
        'favorites': [round(float(f)/1e6, 2) for f in df.groupby('type')['allFlower'].mean().reindex(type_avg['type'])]
    }

    # 阅读量TOP10
    top_reads = df.nlargest(10, 'allRead')[['title', 'allRead', 'allFlower', 'type']]
    top_reads_list = [{'title': str(r['title']), 'reads': int(r['allRead']), 'favs': int(r['allFlower']), 'type': str(r['type'])} for _, r in top_reads.iterrows()]

    # 打赏作者TOP10
    top_reward = df.nlargest(10, 'reward')[['title', 'author', 'reward', 'type']]
    top_reward_list = [{'title': str(r['title']), 'author': str(r['author']), 'reward': float(r['reward']), 'type': str(r['type'])} for _, r in top_reward.iterrows()]

    # 作者活跃度（作品数 vs 总字数）
    author_stats = df.groupby('author').agg({'authorWork': 'first', 'authorWords': 'first', 'reward': 'sum'}).reset_index()
    author_stats = author_stats.nlargest(10, 'reward')
    author_scatter = [{'author': str(a['author']), 'works': int(a['authorWork']), 'words': int(a['authorWords'])/1e6, 'reward': float(a['reward'])} for _, a in author_stats.iterrows()]

    # 月度阅读趋势（按 updateTime 聚合）
    df_ts = df.copy()
    df_ts['month'] = pd.to_datetime(df_ts['updateTime'], errors='coerce').dt.to_period('M').astype(str)
    monthly = df_ts.groupby('month').agg({'monthRead': 'sum', 'monthFlower': 'sum'}).reset_index()
    monthly = monthly.sort_values('month')
    trend_line = {
        'months': [str(m) for m in monthly['month']],
        'reads': [round(float(r)/1e6, 2) for r in monthly['monthRead']],
        'favs': [round(float(f)/1e6, 2) for f in monthly['monthFlower']]
    }

    # 打赏月趋势
    monthly_reward = df_ts.groupby('month')['reward'].sum().reset_index().sort_values('month')
    trend_line['rewardMonths'] = [str(m) for m in monthly_reward['month']]
    trend_line['rewards'] = [round(float(r)/1e6, 2) for r in monthly_reward['reward']]

    # 字数区间分布
    bins = [0, 500000, 1000000, 2000000, 5000000, 10000000, 99999999]
    labels = ['50万以下', '50-100万', '100-200万', '200-500万', '500-1000万', '1000万以上']
    df['word_bin'] = pd.cut(df['wordNum'], bins=bins, labels=labels, include_lowest=True)
    word_dist = df['word_bin'].value_counts().reindex(labels)
    word_dist_list = [{'range': l, 'count': int(c)} for l, c in word_dist.items()]

    # 打赏TOP10月度趋势（取TOP3打赏小说，按月跟踪）
    top3_titles = df.nlargest(3, 'reward')['title'].tolist()
    monthly_top3 = df[df['title'].isin(top3_titles)].copy()
    monthly_top3['month'] = pd.to_datetime(monthly_top3['updateTime'], errors='coerce').dt.to_period('M').astype(str)
    reward_trend = {}
    for t in top3_titles:
        sub = monthly_top3[monthly_top3['title'] == t].sort_values('month')
        reward_trend[str(t)[:8]+'...'] = [float(r) for r in sub['reward']]

    # 作者关系图数据（各类型小说作者关系，节点大小根据作者所有作品总阅读数）
    # 计算每个作者的总阅读量、作品数、主要类型
    author_stats = df.groupby('author').agg({
        'allRead': 'sum',           # 总阅读量
        'title': 'count',           # 作品数
        'type': lambda x: x.mode().iloc[0] if not x.mode().empty else '',  # 主要类型
        'allFlower': 'sum',         # 总鲜花数
        'reward': 'sum'             # 总打赏
    }).reset_index()
    
    # 按总阅读量排序，取前30位作者（避免节点过多）
    author_stats = author_stats.nlargest(30, 'allRead')
    
    # 构建节点数据
    author_nodes = []
    type_nodes = []
    type_list = author_stats['type'].unique().tolist()
    
    # 类型节点（固定节点，作为中心）
    for i, type_name in enumerate(type_list):
        type_nodes.append({
            'name': str(type_name),
            'category': i,
            'symbolSize': 40,
            'itemStyle': {'color': f'hsl({i * 360 / len(type_list)}, 70%, 60%)'}
        })
    
    # 作者节点
    for _, row in author_stats.iterrows():
        author_name = str(row['author'])
        total_read = int(row['allRead'])
        work_count = int(row['title'])
        main_type = str(row['type'])
        total_flower = int(row['allFlower'])
        total_reward = float(row['reward'])
        
        # 节点大小基于总阅读量的对数（避免差异过大）
        symbol_size = 10 + (total_read ** 0.3) / 5
        
        # 找到类型的索引
        type_index = type_list.index(main_type) if main_type in type_list else 0
        
        author_nodes.append({
            'name': author_name,
            'value': total_read,
            'symbolSize': symbol_size,
            'category': type_index,
            'itemStyle': {'color': f'hsl({type_index * 360 / len(type_list)}, 70%, 50%)'},
            'tooltip': {
                'formatter': '作者：' + author_name + '\\n总阅读量：' + format(total_read, ',') + '\\n作品数：' + str(work_count) + '\\n主要类型：' + main_type + '\\n总鲜花：' + format(total_flower, ',') + '\\n总打赏：' + format(total_reward, ',.2f')
            }
        })
    
    # 构建边数据（作者连接到其所属类型）
    edges = []
    for _, row in author_stats.iterrows():
        author_name = str(row['author'])
        main_type = str(row['type'])
        if main_type in type_list:
            edges.append({
                'source': author_name,
                'target': main_type,
                'value': '属于'
            })
    
    # 构建类别数据（用于图例）
    categories = [{'name': str(type_name)} for type_name in type_list]
    
    # 作者关系图数据
    author_graph = {
        'nodes': type_nodes + author_nodes,  # 类型节点 + 作者节点
        'edges': edges,
        'categories': categories
    }
    
    # 转换为JSON字符串供前端使用
    author_graph_json = json.dumps(author_graph, ensure_ascii=False)

    return render(request, 'visualization.html', {
        'total_novels': total_novels,
        'total_types': total_types,
        'total_reads': total_reads,
        'total_words': total_words,
        'type_pie_json': json.dumps(type_pie, ensure_ascii=False),
        'type_bar': type_bar,
        'top_reads': top_reads_list,
        'top_reward': top_reward_list,
        'author_scatter': author_scatter,
        'trend_line': trend_line,
        'word_dist': word_dist_list,
        'reward_trend': reward_trend,
        'author_graph': author_graph,  # 新增作者关系图数据
        'author_graph_json': author_graph_json  # JSON字符串版本
    })

def radar(request):
    import pandas as pd
    import os
    import json as _json
    
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    csv_path = os.path.join(base_dir, 'novelData.csv')
    df = pd.read_csv(csv_path, encoding='utf-8')
    
    # 获取所有类型
    types = df['type'].unique().tolist()
    
    # 获取该类型阅读量前10的小说
    selected_type = request.GET.get('type', types[0] if types else '')
    if selected_type not in types:
        selected_type = types[0] if types else ''
    
    # 筛选该类型数据
    type_df = df[df['type'] == selected_type].copy()
    top10 = type_df.nlargest(10, 'allRead')
    
    # 计算该类型平均值
    avg_allRead = float(type_df['allRead'].mean()) if len(type_df) > 0 else 1
    avg_allFlower = float(type_df['allFlower'].mean()) if len(type_df) > 0 else 1
    avg_rate = float(type_df['rate'].mean()) if len(type_df) > 0 else 1
    avg_wordNum = float(type_df['wordNum'].mean()) if len(type_df) > 0 else 1
    avg_reward = float(type_df['reward'].mean()) if len(type_df) > 0 else 1
    
    # 避免除以0
    if avg_allRead == 0: avg_allRead = 1
    if avg_allFlower == 0: avg_allFlower = 1
    if avg_rate == 0: avg_rate = 1
    if avg_wordNum == 0: avg_wordNum = 1
    if avg_reward == 0: avg_reward = 1
    
    # 获取可选小说列表（TOP10）
    novels = []
    for _, row in top10.iterrows():
        novels.append({
            'title': str(row['title']),
            'allRead': int(row['allRead']) if pd.notna(row['allRead']) else 0,
            'allFlower': int(row['allFlower']) if pd.notna(row['allFlower']) else 0,
            'rate': float(row['rate']) if pd.notna(row['rate']) else 0,
            'wordNum': int(row['wordNum']) if pd.notna(row['wordNum']) else 0,
            'reward': float(row['reward']) if pd.notna(row['reward']) else 0
        })
    
    # 默认选中第一本小说
    selected_novel = request.GET.get('novel', novels[0]['title'] if novels else '')
    
    # 获取选中小说的原始数据
    novel_raw = None
    for n in novels:
        if n['title'] == selected_novel:
            novel_raw = n
            break
    
    # 归一化数据（以平均值为基准，转换为相对比例）
    def normalize(val, avg):
        return min(100, max(0, val / avg * 50))
    
    if novel_raw is not None:
        novel_values = [
            normalize(novel_raw['allRead'], avg_allRead),
            normalize(novel_raw['allFlower'], avg_allFlower),
            normalize(novel_raw['rate'] * 20, avg_rate * 20),  # 评分放大以便比较
            normalize(novel_raw['wordNum'], avg_wordNum),
            normalize(novel_raw['reward'], avg_reward) if avg_reward > 0 else 50
        ]
    else:
        novel_values = [50, 50, 50, 50, 50]
    
    # 平均值数据（统一为50，作为参考基准）
    avg_values = [50, 50, 50, 50, 50]
    
    # ===== 阅读量最低小说劣势分析 =====
    # 获取该类型阅读量最低的3本小说
    bottom_novels = type_df.nsmallest(3, 'allRead')
    bottom_novel_list = []
    for _, row in bottom_novels.iterrows():
        bottom_novel_list.append({
            'title': str(row['title']),
            'allRead': int(row['allRead']) if pd.notna(row['allRead']) else 0,
            'allFlower': int(row['allFlower']) if pd.notna(row['allFlower']) else 0,
            'rate': float(row['rate']) if pd.notna(row['rate']) else 0,
            'wordNum': int(row['wordNum']) if pd.notna(row['wordNum']) else 0,
            'reward': float(row['reward']) if pd.notna(row['reward']) else 0
        })
    
    # 默认选中阅读量最低的小说
    selected_bottom_novel = request.GET.get('bottom_novel', bottom_novel_list[0]['title'] if bottom_novel_list else '')
    
    # 获取选中最低小说的原始数据
    bottom_raw = None
    for n in bottom_novel_list:
        if n['title'] == selected_bottom_novel:
            bottom_raw = n
            break
    
    # 最低小说归一化数据
    if bottom_raw is not None:
        bottom_values = [
            normalize(bottom_raw['allRead'], avg_allRead),
            normalize(bottom_raw['allFlower'], avg_allFlower),
            normalize(bottom_raw['rate'] * 20, avg_rate * 20),
            normalize(bottom_raw['wordNum'], avg_wordNum),
            normalize(bottom_raw['reward'], avg_reward) if avg_reward > 0 else 50
        ]
    else:
        bottom_values = [50, 50, 50, 50, 50]
    
    return render(request, 'radar.html', {
        'types': types,
        'selected_type': selected_type,
        'novels': novels,
        'selected_novel': selected_novel,
        'novel_values': novel_values,
        'avg_values': avg_values,
        'novel_values_json': _json.dumps(novel_values),
        'avg_values_json': _json.dumps(avg_values),
        'novel_raw': novel_raw,
        # 阅读量最低小说劣势分析数据
        'bottom_novel_list': bottom_novel_list,
        'selected_bottom_novel': selected_bottom_novel,
        'bottom_raw': bottom_raw,
        'bottom_values': bottom_values,
        'bottom_values_json': _json.dumps(bottom_values),
        'bottom_novel_list_json': _json.dumps([{
            'title': n['title'],
            'allRead': n['allRead'],
            'allFlower': n['allFlower'],
            'rate': n['rate'],
            'wordNum': n['wordNum'],
            'reward': n['reward']
        } for n in bottom_novel_list]),
    })

def logOut(request):
    request.session.clear()
    return redirect('leavePage')


@cache_control(public=True, max_age=120)
def leavePage(request):
    """墨海·灵境 — 退出后结束页（全屏动态背景）；短缓存减轻重复打开/后退时的网络往返。"""
    return render(request, 'leavePage.html')

def welcome(request):
    """欢迎页面 - 炫酷入口页（无需登录）"""
    return render(request, 'welcome.html', {})


def platformIntro(request):
    return render(request, 'welcome_simple_page.html', {
        'title': '首页介绍',
        'subtitle': '平台总览',
        'description': '本平台围绕小说数据分析与阅读体验打造，提供可视化洞察、检索浏览、网文发展叙事与灵感工坊四大模块，帮助用户从海量内容中快速发现高价值作品。',
        'highlights': [
            '一站式覆盖：分析、检索、叙事、个性化',
            '数据驱动：多图表联动展示小说生态',
            '交互友好：从欢迎页可快速进入核心功能'
        ]
    })


def libraryIntro(request):
    return render(request, 'welcome_simple_page.html', {
        'title': '书库导览',
        'subtitle': '检索与发现',
        'description': '书库模块支持按标题、作者、类型快速筛选，结合详情预览与收藏操作，帮助你在海量作品中高效定位目标小说。',
        'highlights': [
            '关键词检索与条件筛选',
            '支持作品详情与收藏联动',
            '适合快速找书与对比阅读'
        ]
    })


def analysisIntro(request):
    return render(request, 'welcome_simple_page.html', {
        'title': '智析说明',
        'subtitle': '数据可视化洞察',
        'description': '智析模块汇聚多维图表，从阅读量、鲜花、评分、类型结构等指标出发，帮助你快速观察趋势、识别热门题材和潜力作品。',
        'highlights': [
            '多维图表联动分析',
            '支持类型和区间对比',
            '辅助阅读决策与内容研究'
        ]
    })


def aboutIntro(request):
    return render(request, 'welcome_simple_page.html', {
        'title': '关于平台',
        'subtitle': '项目定位',
        'description': '平台基于飞卢小说数据构建，目标是把复杂阅读数据转换为可感知、可交互、可探索的视觉体验，连接阅读兴趣与数据价值。',
        'highlights': [
            '面向读者与创作者双场景',
            '强调视觉体验与交互效率',
            '持续扩展个性化能力'
        ]
    })


def featureDataAnalysis(request):
    return render(request, 'welcome_simple_page.html', {
        'title': '数据分析速览',
        'subtitle': 'Feature 01',
        'description': '通过核心指标与趋势图，快速掌握小说市场的热度分布与演化方向。',
        'highlights': ['热门类型识别', '阅读趋势跟踪', '关键指标对比']
    })


def featureReadingGene(request):
    return render(request, 'welcome_simple_page.html', {
        'title': '阅读基因存储',
        'subtitle': 'Feature 02',
        'description': '沉淀用户偏好与浏览轨迹，形成个性化阅读画像，为推荐和发现提供依据。',
        'highlights': ['偏好标签沉淀', '历史行为留存', '个性化推荐基础']
    })


def featureBook3D(request):
    return render(request, 'welcome_simple_page.html', {
        'title': '3D小说简览',
        'subtitle': 'Feature 03',
        'description': '以立体交互方式浏览书籍信息，让内容展示更具沉浸感和记忆点。',
        'highlights': ['立体封面展示', '沉浸式浏览体验', '提高内容探索趣味']
    })


def featureHistory(request):
    return render(request, 'welcome_simple_page.html', {
        'title': '网文史记',
        'subtitle': 'Feature 04',
        'description': '通过时间线与人物视角回顾网文发展，帮助理解作品背后的时代脉络。',
        'highlights': ['时代节点梳理', '代表作者展示', '平台演进脉络']
    })

# 不使用 never_cache（no-store）：会禁用浏览器往返缓存，导致「返回首页」等后退/前进变慢。
# private + must-revalidate：不写入共享代理缓存，仍允许 bfcache 与正常重验证。
@cache_control(private=True, max_age=0, must_revalidate=True)
def lead(request):
    """导航中心页面 - 转盤式导航"""
    uname = request.session.get('username')
    if not uname:
        return redirect('login')

    from django.conf import settings as dj_settings

    ctx = {
        'username': uname,
        'lead_use_video_wallpaper': getattr(dj_settings, 'LEAD_USE_VIDEO_WALLPAPER', False),
    }
    ctx.update(_avatar_context_for_username(uname))
    return render(request, 'lead.html', ctx)

def _build_first_page_context(uname, fp_mode):
    """量衡万象(structure) / 语澜星潮(semantic) 共用数据；按模式省略不必要的大块 JSON。"""
    if fp_mode not in ('structure', 'semantic'):
        fp_mode = 'structure'

    novelDataList = []
    try:
        novelDataList = getnovelData()
        novels_slim = _slim_novels_for_firstpage(novelDataList)
        novels_json = _json_for_script(novels_slim)
    except Exception as e:
        print("firstPage 数据加载异常:", e)
        novels_json = '[]'

    if fp_mode == 'semantic':
        try:
            word_cloud_by_type = get_word_cloud_by_all_types(top_n=400)
            word_cloud_json = _json_for_script(word_cloud_by_type)
        except Exception as e:
            print("词云数据加载异常:", e)
            word_cloud_json = _json_for_script({'all': []})
        try:
            trend_data = getWordCloudTrend(top_n=120)
            trend_json = _json_for_script(trend_data)
        except Exception as e:
            print("趋势预测数据加载异常:", e)
            trend_json = '[]'
    else:
        word_cloud_json = _json_for_script({'all': []})
        trend_json = '[]'

    try:
        novel_types = list(set([n.get('type', '') for n in novelDataList if n.get('type')]))
    except Exception:
        novel_types = []
    novel_types_json = _json_for_script(novel_types)

    if fp_mode == 'structure':
        try:
            type_chart_data = get_firstpage_type_chart_data()
            type_chart_json = _json_for_script(type_chart_data)
        except Exception as e:
            print("firstPage 分类图表数据加载异常:", e)
            type_chart_json = '{}'
    else:
        type_chart_json = '{}'

    comment_page_key = (
        'firstPage_semantic' if fp_mode == 'semantic' else 'firstPage_structure'
    )

    return {
        'novels_json': novels_json,
        'word_cloud_json': word_cloud_json,
        'trend_json': trend_json,
        'novel_types': novel_types,
        'novel_types_json': novel_types_json,
        'type_chart_json': type_chart_json,
        'username': uname,
        'fp_mode': fp_mode,
        'comment_page_key': comment_page_key,
    }


def first_page_structure(request):
    """量衡万象：结构 KPI、畅销榜、类型分布等（独立 URL，不与语澜星潮页内切换）。"""
    uname = request.session.get('username')
    if not uname:
        return redirect('login')
    ctx = _build_first_page_context(uname, 'structure')
    ctx.update(_avatar_context_for_username(uname))
    return render(request, 'firstPage.html', ctx)


def first_page_semantic(request):
    """语澜星潮：趋势、作家/小说榜、词云（独立 URL）。"""
    uname = request.session.get('username')
    if not uname:
        return redirect('login')
    ctx = _build_first_page_context(uname, 'semantic')
    ctx.update(_avatar_context_for_username(uname))
    return render(request, 'firstPage.html', ctx)


def reader_geo_page(request):
    """读者地域分布 3D 地图（独立页，七人普人口地域参考数据）。"""
    uname = request.session.get('username')
    if not uname:
        return redirect('login')
    ctx = {
        'reader_geo_json': json.dumps(get_reader_geo_client_payload(), ensure_ascii=False),
        'username': uname,
    }
    ctx.update(_avatar_context_for_username(uname))
    return render(request, 'reader_geo.html', ctx)


def first_page_legacy_redirect(request):
    """兼容旧链接 firstPage/?tab=structure|semantic，重定向到新路径。"""
    uname = request.session.get('username')
    if not uname:
        return redirect('login')
    if request.GET.get('tab') == 'semantic':
        return redirect('first_page_semantic')
    return redirect('first_page_structure')


def secondPage(request):
    """检索专用页 - 第二板块"""
    uname = request.session.get('username')
    if not uname:
        return redirect('login')
    try:
        novelDataList = getnovelData()
        novels_json = json.dumps(
            novelDataList,
            ensure_ascii=False,
            default=str,
            separators=(',', ':'),
        )
    except Exception as e:
        print("secondPage 数据加载异常:", e)
        novelDataList = []
        novels_json = '[]'
    
    # 我的书架：来自 Collection 表，并与 CSV 对齐展示字段
    collect_json = '[]'
    try:
        userInfo = User.objects.get(username=uname)
        coll_qs = Collection.objects.filter(user=userInfo).order_by('-collectTime')
        novels = getnovelData()
        collectList = []
        for c in coll_qs:
            book = None
            cid = str(c.novelId or '')
            for n in novels:
                link = str(n.get('detailLink', ''))
                if link == cid or (cid.isdigit() and cid in link) or link.endswith(cid):
                    book = n
                    break
            if book:
                collectList.append({
                    'title': book.get('title', ''),
                    'author': book.get('author', ''),
                    'type': book.get('type', ''),
                    'rate': book.get('rate', 0),
                    'allRead': book.get('allRead', 0),
                    'allFlower': book.get('allFlower', 0),
                    'intro': (book.get('简介') or '')[:200],
                    'cover': book.get('cover', ''),
                    'wordNum': book.get('wordNum', 0),
                    'detailLink': book.get('detailLink', ''),
                })
            else:
                collectList.append({
                    'title': c.title or '未知小说',
                    'author': c.author or '',
                    'type': '',
                    'rate': 0,
                    'allRead': 0,
                    'allFlower': 0,
                    'intro': '',
                    'cover': c.cover or '',
                    'wordNum': 0,
                    'detailLink': cid,
                })
        collect_json = json.dumps(collectList, ensure_ascii=False)
    except Exception as e:
        print("获取书架数据异常:", e)
    
    ctx = {
        'novels_json': novels_json,
        'collect_json': collect_json,
        'username': uname,
    }
    ctx.update(_avatar_context_for_username(uname))
    return render(request, 'secondPage.html', ctx)


# 经典片段页：策展级名句（可与后续 CSV / 数据库对接）
_CLASSIC_WEB_NOVEL_EXCERPTS = [
    {
        'work': '斗破苍穹',
        'author': '天蚕土豆',
        'tag': '玄幻',
        'excerpt': '三十年河东，三十年河西，莫欺少年穷！',
    },
    {
        'work': '全职高手',
        'author': '蝴蝶蓝',
        'tag': '游戏竞技',
        'excerpt': '荣耀，从来都不是一个人的游戏。',
    },
    {
        'work': '悟空传',
        'author': '今何在',
        'tag': '奇幻',
        'excerpt': '我要这天，再遮不住我眼；要这地，再埋不了我心；要这众生，都明白我意；要那诸佛，都烟消云散。',
    },
    {
        'work': '诛仙',
        'author': '萧鼎',
        'tag': '仙侠',
        'excerpt': '天地不仁，以万物为刍狗。',
    },
    {
        'work': '诡秘之主',
        'author': '爱潜水的乌贼',
        'tag': '西幻',
        'excerpt': '总有些事情，高于其他。',
    },
    {
        'work': '雪中悍刀行',
        'author': '烽火戏诸侯',
        'tag': '武侠玄幻',
        'excerpt': '天不生我李淳罡，剑道万古如长夜。',
    },
    {
        'work': '盗墓笔记',
        'author': '南派三叔',
        'tag': '冒险',
        'excerpt': '比鬼神更可怕的，是人心。',
    },
    {
        'work': '龙族',
        'author': '江南',
        'tag': '幻想',
        'excerpt': '每个人心里都有一个死小孩。',
    },
]


def _classic_excerpts_json_path():
    return Path(settings.BASE_DIR) / 'data' / 'classic_excerpts.json'


_CLASSIC_EXCERPT_MAX_LEN = 8000


def _collect_excerpt_rows_from_post(request):
    """从表单多行 name=work/author/tag/excerpt 解析条目；跳过全空行。"""
    works = request.POST.getlist('work')
    authors = request.POST.getlist('author')
    tags = request.POST.getlist('tag')
    excerpts = request.POST.getlist('excerpt')
    n = max(len(works), len(authors), len(tags), len(excerpts))
    out = []
    for i in range(n):
        w = (works[i] if i < len(works) else '').strip()
        a = (authors[i] if i < len(authors) else '').strip()
        t = (tags[i] if i < len(tags) else '').strip()
        e = (excerpts[i] if i < len(excerpts) else '').strip()
        if not w and not a and not t and not e:
            continue
        if not w or not e:
            raise ValueError('每条须填写「作品名」与「片段正文」；不需要的行请留空或点「移除本行」。')
        if len(e) > _CLASSIC_EXCERPT_MAX_LEN:
            raise ValueError('单条片段正文过长（上限 %d 字）。' % _CLASSIC_EXCERPT_MAX_LEN)
        out.append({'work': w, 'author': a, 'tag': t, 'excerpt': e})
    return out


def load_classic_excerpts_list():
    """优先读取用户保存的 JSON，否则用内置默认列表。"""
    p = _classic_excerpts_json_path()
    if p.exists():
        try:
            with open(p, encoding='utf-8') as f:
                data = json.load(f)
            if isinstance(data, list) and len(data) > 0:
                return data
        except Exception as e:
            print('加载经典片段 JSON 失败:', e)
    return list(_CLASSIC_WEB_NOVEL_EXCERPTS)


def classic_excerpts(request):
    """网络小说经典片段赏鉴（独立页，由灵境书库顶栏进入）。"""
    uname = request.session.get('username')
    if not uname:
        return redirect('login')
    ctx = {
        'username': uname,
        'excerpts': load_classic_excerpts_list(),
        'has_custom_excerpts': _classic_excerpts_json_path().exists(),
    }
    ctx.update(_avatar_context_for_username(uname))
    return render(request, 'classic_excerpts.html', ctx)


@require_POST
def classic_excerpts_add(request):
    """表单填写作品名、作者、类型、片段，追加到列表并写入 data/classic_excerpts.json。"""
    uname = request.session.get('username')
    if not uname:
        return redirect('login')
    try:
        new_items = _collect_excerpt_rows_from_post(request)
        if not new_items:
            messages.error(request, '请至少填写一条：作品名与片段正文为必填。')
            return redirect('classic_excerpts')
        data = load_classic_excerpts_list()
        data.extend(new_items)
        out_path = _classic_excerpts_json_path()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with open(out_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        messages.success(
            request,
            '已添加 %d 条片段；下方列表已更新。' % len(new_items),
        )
    except ValueError as e:
        messages.error(request, str(e))
    return redirect('classic_excerpts')


def thirdPage(request):
    """网文史记已合并至 secondPage（?tab=timeline），保留路由以兼容旧链接与评论 page 标识。"""
    uname = request.session.get('username')
    if not uname:
        return redirect('login')
    return HttpResponseRedirect(reverse('secondPage') + '?tab=timeline')

@cache_control(private=True, max_age=0, must_revalidate=True)
def fourthPage(request):
    """个人中心·用户主页"""
    uname = request.session.get('username')
    if not uname:
        return redirect('login')
    
    import json
    
    # 获取用户信息
    try:
        user = User.objects.get(username=uname)
        user_data = {
            'username': user.username,
            'email': getattr(user, 'email', ''),
            'nickname': getattr(user, 'nickname', uname),
            'register_time': user.createTime.strftime('%Y-%m-%d') if user.createTime else '2024-01-01',
            'avatar': user.avatar or _DEFAULT_AVATAR,
        }
    except Exception:
        user_data = {'username': uname, 'email': '', 'nickname': uname, 'register_time': '2024-01-01', 'avatar': _DEFAULT_AVATAR}

    user_obj = None
    try:
        user_obj = User.objects.get(username=uname)
    except User.DoesNotExist:
        pass

    try:
        history = _history_list_for_user(user_obj) if user_obj else []
    except Exception as e:
        print(f"获取浏览记录失败: {e}")
        history = []

    try:
        collections = _collections_list_for_user(user_obj) if user_obj else []
    except Exception as e:
        print(f"获取收藏记录失败: {e}")
        collections = []
    
    ctx = {
        'username': uname,
        'nickname': user_data.get('nickname', uname),
        'email': user_data.get('email', ''),
        'register_time': user_data.get('register_time', '2024-01-01'),
        'user_data_json': json.dumps(user_data, ensure_ascii=False),
        'collections_json': json.dumps(collections, ensure_ascii=False),
        'browse_history_json': json.dumps(history, ensure_ascii=False),
    }
    ctx.update(_avatar_context_for_username(uname))
    return render(request, 'fourthPage.html', ctx)


# ==================== 个人中心 API 接口 ====================

@csrf_exempt
def updateProfile(request):
    """更新用户个人资料（JSON POST；csrf_exempt 与前端 fetch 一致）"""
    if request.method != 'POST':
        return JsonResponse({'code': 405, 'msg': '仅支持 POST 请求'})

    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})

    try:
        import json as json_module
        body = json_module.loads(request.body)
        nickname = body.get('nickname', '').strip()
        email = body.get('email', '').strip()

        user = User.objects.get(username=uname)
        user.nickname = nickname
        user.email = email
        user.save()
        return JsonResponse({'code': 200, 'msg': '保存成功'})
    except User.DoesNotExist:
        return JsonResponse({'code': 404, 'msg': '用户不存在'})
    except Exception as e:
        return JsonResponse({'code': 500, 'msg': f'保存失败: {str(e)}'})


@csrf_exempt
def submitUserFeedback(request):
    """个人中心「您的反馈」问卷提交（JSON）。csrf_exempt：前端 fetch JSON 与 CSRF 兼容；仍要求登录 session。"""
    if request.method != 'POST':
        return JsonResponse({'code': 405, 'msg': '仅支持 POST 请求'})
    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})
    try:
        payload = json.loads(request.body)
        if not isinstance(payload, dict):
            return JsonResponse({'code': 400, 'msg': '无效的请求体'})
        user = User.objects.get(username=uname)
        UserFeedbackSurvey.objects.create(user=user, answers=payload)
        return JsonResponse({'code': 200, 'msg': '感谢您的参与！'})
    except User.DoesNotExist:
        return JsonResponse({'code': 404, 'msg': '用户不存在'})
    except json.JSONDecodeError:
        return JsonResponse({'code': 400, 'msg': '无效的 JSON'})
    except Exception as e:
        return JsonResponse({'code': 500, 'msg': str(e)})


def uploadAvatar(request):
    """上传用户头像（multipart/form-data，字段名 avatar）"""
    if request.method != 'POST':
        return JsonResponse({'code': 405, 'msg': '仅支持 POST 请求'})
    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})
    if 'avatar' not in request.FILES:
        return JsonResponse({'code': 400, 'msg': '请选择图片文件'})
    import os
    from django.conf import settings
    import uuid

    f = request.FILES['avatar']
    if f.size > 2 * 1024 * 1024:
        return JsonResponse({'code': 400, 'msg': '图片大小不能超过 2MB'})
    ext = os.path.splitext(f.name)[1].lower()
    allowed = {'.jpg', '.jpeg', '.png', '.gif', '.webp'}
    if ext not in allowed:
        return JsonResponse({'code': 400, 'msg': '仅支持 jpg、png、gif、webp 格式'})

    try:
        user = User.objects.get(username=uname)
    except User.DoesNotExist:
        return JsonResponse({'code': 404, 'msg': '用户不存在'})

    old_url = (user.avatar or '').strip()

    avatar_dir = os.path.join(settings.BASE_DIR, 'static', 'assets', 'img', 'avatars')
    os.makedirs(avatar_dir, exist_ok=True)
    filename = f"{uuid.uuid4().hex}{ext}"
    filepath = os.path.join(avatar_dir, filename)
    with open(filepath, 'wb+') as out:
        for chunk in f.chunks():
            out.write(chunk)

    new_url = f'/static/assets/img/avatars/{filename}'
    user.avatar = new_url
    user.save()

    if old_url and '/static/assets/img/avatars/' in old_url:
        try:
            old_name = os.path.basename(old_url)
            if old_name and '..' not in old_name:
                old_path = os.path.join(avatar_dir, old_name)
                if os.path.isfile(old_path) and old_path != filepath:
                    os.remove(old_path)
        except OSError:
            pass

    bundle = _user_avatar_bundle(user)
    return JsonResponse({
        'code': 200,
        'msg': '头像已更新',
        'avatar': bundle['user_avatar'],
        'user_has_custom_avatar': bundle['user_has_custom_avatar'],
    })


def changePassword(request):
    """修改密码"""
    if request.method != 'POST':
        return JsonResponse({'code': 405, 'msg': '仅支持 POST 请求'})

    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})

    try:
        import json as json_module
        body = json_module.loads(request.body)
        current_pwd = body.get('currentPassword', '')
        new_pwd = body.get('newPassword', '')

        if not current_pwd or not new_pwd:
            return JsonResponse({'code': 400, 'msg': '密码不能为空'})

        if len(new_pwd) < 6:
            return JsonResponse({'code': 400, 'msg': '新密码长度至少6位'})

        user = User.objects.get(username=uname)
        if user.password != current_pwd:
            return JsonResponse({'code': 400, 'msg': '当前密码错误'})

        user.password = new_pwd
        user.save()
        return JsonResponse({'code': 200, 'msg': '密码修改成功'})
    except User.DoesNotExist:
        return JsonResponse({'code': 404, 'msg': '用户不存在'})
    except Exception as e:
        return JsonResponse({'code': 500, 'msg': f'修改失败: {str(e)}'})


def addCollection(request):
    """添加收藏"""
    if request.method != 'POST':
        return JsonResponse({'code': 405, 'msg': '仅支持 POST 请求'})

    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})

    try:
        import json as json_module
        body = json_module.loads(request.body)
        novel_id = body.get('novelId', '')

        if not novel_id:
            return JsonResponse({'code': 400, 'msg': '小说ID不能为空'})

        user = User.objects.get(username=uname)

        # 查询小说详情 - 支持完整URL和纯ID两种形式
        from utils.getPublicData import getnovelData
        novels = getnovelData()
        novel_info = None
        for n in novels:
            link = str(n.get('detailLink', ''))
            nid = str(novel_id)
            if (link == nid or link.endswith(nid) or
                    (nid.isdigit() and nid in link)):
                novel_info = n
                break

        title = novel_info.get('title', '未知小说') if novel_info else '未知小说'
        author = novel_info.get('author', '') if novel_info else ''
        cover = novel_info.get('cover', '') if novel_info else ''
        store_novel_id = str(novel_info.get('detailLink', novel_id)) if novel_info else str(novel_id)

        # 去重：如果已收藏则直接返回成功
        from myApp.models import Collection
        obj, created = Collection.objects.get_or_create(
            user=user,
            novelId=store_novel_id,
            defaults={'title': title, 'author': author, 'cover': cover}
        )
        if not created:
            return JsonResponse({'code': 200, 'msg': '已收藏'})

        return JsonResponse({'code': 200, 'msg': '收藏成功'})
    except User.DoesNotExist:
        return JsonResponse({'code': 404, 'msg': '用户不存在'})
    except Exception as e:
        return JsonResponse({'code': 500, 'msg': f'收藏失败: {str(e)}'})


def delCollection(request, novelId):
    """取消收藏"""
    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})

    try:
        user = User.objects.get(username=uname)
        from myApp.models import Collection
        deleted, _ = Collection.objects.filter(user=user, novelId=novelId).delete()
        if deleted:
            return JsonResponse({'code': 200, 'msg': '已取消收藏'})
        else:
            return JsonResponse({'code': 404, 'msg': '收藏记录不存在'})
    except Exception as e:
        return JsonResponse({'code': 500, 'msg': f'取消失败: {str(e)}'})


def clearCollections(request):
    """清空所有收藏"""
    if request.method != 'POST':
        return JsonResponse({'code': 405, 'msg': '仅支持 POST 请求'})

    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})

    try:
        user = User.objects.get(username=uname)
        from myApp.models import Collection
        Collection.objects.filter(user=user).delete()
        return JsonResponse({'code': 200, 'msg': '已清空'})
    except Exception as e:
        return JsonResponse({'code': 500, 'msg': f'清空失败: {str(e)}'})


def clearHistory(request):
    """清空浏览历史"""
    if request.method != 'POST':
        return JsonResponse({'code': 405, 'msg': '仅支持 POST 请求'})

    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})

    try:
        user = User.objects.get(username=uname)
        History.objects.filter(user=user).delete()
        return JsonResponse({'code': 200, 'msg': '已清空'})
    except Exception as e:
        return JsonResponse({'code': 500, 'msg': f'清空失败: {str(e)}'})


# ==================== 灵感工坊（第五页） ====================

def fifthPage(request):
    """灵枢·灵感工坊 - 第五页"""
    uname = request.session.get('username')
    if not uname:
        return redirect('login')

    try:
        user = User.objects.get(username=uname)

        # 1. 用户档案
        try:
            profile = UserProfile.objects.get(user=user)
            user_profile = {
                'gender': profile.gender,
                'age': profile.age,
                'personality': profile.get_personality_list(),
                'hobby': profile.hobby,
                'favoriteTypes': profile.get_favorite_types_list(),
                'writing': profile.writing,
                'authors': profile.get_authors_list(),
                'readingAge': profile.reading_age or '',
                'careerField': profile.career_field or '',
                'weeklyReadHours': profile.weekly_read_hours or '',
                'readingPlatforms': profile.get_reading_platforms_list(),
            }
        except UserProfile.DoesNotExist:
            user_profile = {
                'gender': '保密', 'age': '18-25',
                'personality': [], 'hobby': '',
                'favoriteTypes': [], 'writing': '', 'authors': [],
                'readingAge': '', 'careerField': '', 'weeklyReadHours': '',
                'readingPlatforms': [],
            }

        # 2. 浏览历史（从 History 表）
        from utils.getPublicData import getnovelData
        novels = getnovelData()

        history_records = History.objects.filter(user=user).order_by('-id')[:20]
        user_history = []
        for h in history_records:
            novel_info = _match_novel_in_csv(novels, h.novelId)
            user_history.append({
                'title': novel_info.get('title', '未知小说') if novel_info else '未知小说',
                'type': novel_info.get('type', '') if novel_info else '',
            })

        # 3. 收藏记录（从 Collection 表）
        collection_records = Collection.objects.filter(user=user).order_by('-collectTime')[:20]
        user_collect = []
        for c in collection_records:
            novel_info = _match_novel_in_csv(novels, c.novelId)
            user_collect.append({
                'title': novel_info.get('title', c.title) if novel_info else c.title or '未知小说',
                'type': novel_info.get('type', '') if novel_info else '',
                'author': novel_info.get('author', c.author) if novel_info else c.author or '',
            })

        # 4. 真实小说数据库（全量书库字段供生成器 + 柱状图按分类/热度筛选；勿只取 CSV 前 N 条，否则前几行多为同一类型，筛选会回退成全站 TOP5、图表看似不变）
        real_novels = []
        for n in novels:
            title = str(n.get('title', ''))
            if title and len(title) > 3 and not title.startswith('?'):
                raw_intro = str(n.get('简介') or '').strip()
                intro_snippet = raw_intro[:220] if raw_intro else ''
                tag_src = raw_intro[:120] if raw_intro else title
                tag_parts = [t.strip() for t in tag_src.replace('。', '，').split('，') if t.strip()]
                tags = tag_parts[:4] if tag_parts else [str(n.get('type', '')) or '网文']
                real_novels.append({
                    'title': title,
                    'author': str(n.get('author', '') or '佚名'),
                    'type': str(n.get('type', '') or '').strip(),
                    'allRead': int(n.get('allRead', 0) or 0),
                    'rate': float(n.get('rate', 0) or 0),
                    'wordNum': int(n.get('wordNum', 0) or 0),
                    'monthTicket': int(n.get('monthTicket', 0) or 0),
                    'allFlower': int(n.get('allFlower', 0) or 0),
                    'tags': tags,
                    'intro_snippet': intro_snippet,
                })

        ctx = {
            'username': uname,
            'user_profile_json': json.dumps(user_profile, ensure_ascii=False),
            'user_history_json': json.dumps(user_history, ensure_ascii=False),
            'user_collect_json': json.dumps(user_collect, ensure_ascii=False),
            'real_novels_json': json.dumps(real_novels, ensure_ascii=False),
        }
        ctx.update(_user_avatar_bundle(user))
        return render(request, 'fifthPage.html', ctx)

    except Exception as e:
        print(f"fifthPage 错误: {e}")
        import traceback; traceback.print_exc()
        return redirect('login')


def saveUserProfile(request):
    """保存用户灵感档案"""
    if request.method != 'POST':
        return JsonResponse({'code': 405, 'msg': '仅支持 POST 请求'})

    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})

    try:
        import json as json_module
        body = json_module.loads(request.body)
        user = User.objects.get(username=uname)

        profile, _ = UserProfile.objects.get_or_create(user=user)
        profile.gender = body.get('gender', '保密')
        profile.age = body.get('age', '18-25')
        profile.personality = ','.join(body.get('personality', []))
        profile.hobby = body.get('hobby', '')
        profile.favorite_types = ','.join(body.get('favoriteTypes', []))
        profile.writing = body.get('writing', '')
        profile.authors = ','.join(body.get('authors', []))
        profile.reading_age = (body.get('readingAge') or '')[:40]
        profile.career_field = (body.get('careerField') or '')[:120]
        profile.weekly_read_hours = (body.get('weeklyReadHours') or '')[:60]
        profile.reading_platforms = ','.join(body.get('readingPlatforms') or [])
        profile.save()

        return JsonResponse({'code': 200, 'msg': '档案保存成功'})
    except Exception as e:
        return JsonResponse({'code': 500, 'msg': f'保存失败: {str(e)}'})


def login(request):
    if request.method == 'GET':
        return render(request, 'login.html', {})
    else:
        loginName = request.POST.get('loginName')
        loginPwd = request.POST.get('loginPwd')
        print(loginName, loginPwd)
        try:
            User.objects.get(username=loginName, password=loginPwd)
            request.session['username'] = loginName
            return HttpResponseRedirect('/myApp/lead/')
        except:
            messages.error(request, '请输入正确的用户名与密码')
            return HttpResponseRedirect('/myApp/login/')

def register(request):
    if request.method == 'GET':
        return render(request, 'register.html', {})
    else:
        uanme = request.POST.get('username')
        pwd = request.POST.get('password')
        ckPwd = request.POST.get('ckPassword')
        print(uanme, pwd, ckPwd)
        try:
            User.objects.get(username=uanme)
            message = '用户名已注册'
            messages.error(request, message)
            return HttpResponseRedirect('/myApp/register/')
        except:
            if not uanme or not pwd or not ckPwd:
                message = "输入信息不为空，请重新输入"
                messages.error(request, message)
                return HttpResponseRedirect('/myApp/register/')
            elif pwd != ckPwd:
                message = "确认密码失败，请重新输入"
                messages.error(request, message)
                return HttpResponseRedirect('/myApp/register/')
            else:
                User.objects.create(username=uanme, password=pwd)
                messages.success(request, '恭喜！注册成功')
                return HttpResponseRedirect('/myApp/login/')


def book(request):
    return render(request, 'book.html', {})

def hotChart(request):
    return render(request, 'hotChart.html', {})

# ==================== 评论系统 ====================
from .models import Comment
import json

def getComments(request):
    """获取指定页面的评论列表"""
    page = request.GET.get('page', '')
    comments = Comment.objects.filter(page=page).order_by('-createTime')[:50]
    data = []
    for c in comments:
        data.append({
            'id': c.id,
            'username': c.user.username,
            'avatar': c.user.avatar,
            'content': c.content,
            'time': c.createTime.strftime('%Y-%m-%d %H:%M')
        })
    return JsonResponse({'code': 200, 'data': data})

def addComment(request):
    """添加评论"""
    if request.method == 'POST':
        uname = request.session.get('username')
        if not uname:
            return JsonResponse({'code': 401, 'msg': '请先登录'})
        
        page = request.POST.get('page', '')
        content = request.POST.get('content', '').strip()
        
        if not content:
            return JsonResponse({'code': 400, 'msg': '评论内容不能为空'})
        
        try:
            userInfo = User.objects.get(username=uname)
            Comment.objects.create(user=userInfo, page=page, content=content)
            return JsonResponse({'code': 200, 'msg': '评论成功'})
        except Exception as e:
            return JsonResponse({'code': 500, 'msg': str(e)})
    
    return JsonResponse({'code': 405, 'msg': '请求方法错误'})

def getBrowseHistory(request):
    """获取用户浏览历史（与 fourthPage 列表结构一致，含 novelId 字段 id）"""
    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})

    try:
        userInfo = User.objects.get(username=uname)
        data = _history_list_for_user(userInfo)
        return JsonResponse({'code': 200, 'data': data})
    except Exception as e:
        return JsonResponse({'code': 500, 'msg': str(e)})


def getCollections(request):
    """获取用户收藏列表（与 fourthPage 结构一致）"""
    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})

    try:
        userInfo = User.objects.get(username=uname)
        data = _collections_list_for_user(userInfo)
        return JsonResponse({'code': 200, 'data': data})
    except Exception as e:
        return JsonResponse({'code': 500, 'msg': str(e)})

# ==================== 作者详情页 ====================

def _safe_float(v, default=0.0):
    try:
        if v is None or v == '':
            return default
        return float(str(v).replace(',', '').strip())
    except (TypeError, ValueError):
        return default


def _fmt_cn_metric(n):
    """阅读量/字数等中文量级"""
    try:
        n = float(n)
    except (TypeError, ValueError):
        return '0'
    if n >= 1e8:
        return f'{n / 1e8:.2f}亿'
    if n >= 1e4:
        return f'{n / 1e4:.1f}万'
    return str(int(n)) if n == int(n) else f'{n:.1f}'


def _trim_intro(s, max_len=160):
    if not s:
        return ''
    s = str(s).replace('\r', '').replace('\n', ' ').strip()
    if len(s) > max_len:
        return s[: max_len - 1] + '…'
    return s


def build_author_bio_summary(author_name, books):
    """
    根据书库中该作者全部作品的名称、简介、类型与各数值字段，拼成一段可读「作者简介」。
    books: 已与 author 匹配的 dict 列表（getnovelData 子集）。
    """
    if not author_name or not books:
        return ''

    from collections import Counter

    n_works = len(books)
    type_cnt = Counter((str(b.get('type') or '其他').strip() or '其他') for b in books)
    top_types = [t for t, _ in type_cnt.most_common(6)]

    total_read = sum(_safe_float(b.get('allRead')) for b in books)
    total_flower = sum(_safe_float(b.get('allFlower')) for b in books)
    total_words = sum(_safe_float(b.get('wordNum')) for b in books)
    rates = [_safe_float(b.get('rate')) for b in books if _safe_float(b.get('rate')) > 0]
    avg_rate = sum(rates) / len(rates) if rates else 0.0

    total_reward = sum(_safe_float(b.get('reward')) for b in books)
    total_month_ticket = sum(_safe_float(b.get('monthTicket')) for b in books)

    by_read = sorted(books, key=lambda b: _safe_float(b.get('allRead')), reverse=True)
    top_titles = []
    seen = set()
    for b in by_read:
        t = (b.get('title') or '').strip()
        if t and t not in seen:
            seen.add(t)
            top_titles.append(t[:48])
        if len(top_titles) >= 5:
            break

    # 从阅读量靠前的作品中摘取简介片段（去重、去空）
    intro_bits = []
    seen_intro = set()
    try:
        from utils.getPublicData import _strip_feilu_disclaimer as _strip_intro_noise
    except ImportError:
        _strip_intro_noise = lambda t: t

    for b in by_read[:8]:
        raw = b.get('简介') or b.get('intro') or ''
        raw = _strip_intro_noise(str(raw)) if raw else ''
        piece = _trim_intro(raw, 140)
        if len(piece) < 12:
            continue
        key = piece[:40]
        if key in seen_intro:
            continue
        seen_intro.add(key)
        intro_bits.append(piece)
        if len(intro_bits) >= 3:
            break

    author_works_decl = max((_safe_float(b.get('authorWork')) for b in books), default=0)
    author_words_decl = max((_safe_float(b.get('authorWords')) for b in books), default=0)
    author_days_decl = max((_safe_float(b.get('authorDays')) for b in books), default=0)

    lines = []
    head = f'「{author_name}」在本站数据中收录作品 {n_works} 部。'
    if top_types:
        head += '题材涵盖「' + '」「'.join(top_types[:4]) + '」等。'
    lines.append(head)

    stat_parts = [
        f'全部作品累计阅读量约 {_fmt_cn_metric(total_read)}',
        f'总字数约 {_fmt_cn_metric(total_words)} 字',
        f'鲜花合计约 {_fmt_cn_metric(total_flower)}',
    ]
    if avg_rate > 0:
        stat_parts.append(f'平均评分约 {avg_rate:.1f} 分')
    lines.append('；'.join(stat_parts) + '。')

    if total_month_ticket > 0 or total_reward > 0:
        extra = []
        if total_month_ticket > 0:
            extra.append(f'月票累计约 {_fmt_cn_metric(total_month_ticket)}')
        if total_reward > 0:
            extra.append(f'打赏累计约 {_fmt_cn_metric(total_reward)}')
        lines.append('平台互动数据：' + '，'.join(extra) + '。')

    if top_titles:
        show = '》《'.join(top_titles[:4])
        lines.append(f'热门/高阅读作品包括《{show}》等。')

    if intro_bits:
        lines.append('从多部作品简介综合可见：' + intro_bits[0])
        if len(intro_bits) > 1:
            lines.append(intro_bits[1])

    meta_line = []
    if author_days_decl > 0:
        meta_line.append(f'数据源中可见连更天数约 {int(author_days_decl)} 天')
    if author_words_decl > 0:
        meta_line.append(f'作者维度字数约 {_fmt_cn_metric(author_words_decl)} 字')
    if author_works_decl > 0:
        meta_line.append(f'作者维度记录作品数约 {int(author_works_decl)} 部')
    if meta_line:
        lines.append('（' + '；'.join(meta_line) + '。）')

    return '\n'.join(lines)


def authorDetail(request):
    """作者详情页"""
    uname = request.session.get('username')
    author_name = request.GET.get('author', '')
    novelsData = getnovelData()
    novels_json = json.dumps(novelsData, ensure_ascii=False)

    author_img = ''
    author_books = []
    if author_name:
        for novel in novelsData:
            if novel.get('author') == author_name:
                if not author_img:
                    author_img = novel.get('authorImg', '')
                author_books.append(novel)

    author_bio = build_author_bio_summary(author_name, author_books)

    ctx = {
        'username': uname,
        'novels_json': novels_json,
        'author_img': author_img,
        'author_bio': author_bio,
    }
    if uname:
        ctx.update(_avatar_context_for_username(uname))
    return render(request, 'authorDetail.html', ctx)

# ==================== AI 智能助手 ====================

def _novel_match_for_ai(novel_id, novels):
    hid = str(novel_id or '')
    for n in novels:
        link = str(n.get('detailLink', ''))
        if link == hid or link.endswith(hid) or (hid.isdigit() and hid in link):
            return n
    return None


def _global_stats_for_ai(novels):
    from collections import Counter
    total = len(novels)
    tc = Counter(str(n.get('type') or '未知') for n in novels)
    top_types = tc.most_common(20)

    def read_val(n):
        try:
            return float(n.get('allRead') or 0)
        except (TypeError, ValueError):
            return 0.0

    top_read = sorted(novels, key=read_val, reverse=True)[:12]
    top_brief = []
    for n in top_read:
        top_brief.append({
            'title': str(n.get('title', ''))[:100],
            'author': str(n.get('author', ''))[:50],
            'type': str(n.get('type', ''))[:40],
            'allRead': int(read_val(n)),
        })
    return {
        'total_novels': total,
        'type_distribution': [{'type': t, 'count': c} for t, c in top_types],
        'top_by_read': top_brief,
    }


def build_ai_user_context(user):
    """书架(Collection) + 浏览(History) + 灵感档案 + 全库统计（供 AI 路由使用）"""
    from utils.getPublicData import getnovelData
    novels = getnovelData()
    gstats = _global_stats_for_ai(novels)

    collections = []
    for c in Collection.objects.filter(user=user).order_by('-collectTime')[:40]:
        n = _novel_match_for_ai(c.novelId, novels)
        collections.append({
            'title': (n.get('title') if n else None) or c.title or '未知',
            'type': (n.get('type') if n else '') or '',
            'author': (n.get('author') if n else None) or c.author or '',
            'allRead': n.get('allRead', 0) if n else 0,
            'source': 'collection',
        })

    history = []
    for h in History.objects.filter(user=user).order_by('-id')[:60]:
        n = _novel_match_for_ai(h.novelId, novels)
        history.append({
            'title': (n.get('title') if n else None) or '记录',
            'type': (n.get('type') if n else '') or '未知',
            'author': (n.get('author') if n else '') or '',
            'allRead': n.get('allRead', 0) if n else 0,
            'count': h.count,
            'source': 'history',
        })

    profile = {}
    try:
        up = UserProfile.objects.get(user=user)
        profile = {
            'gender': up.gender,
            'age': up.age,
            'favorite_types': up.get_favorite_types_list(),
            'personality': up.get_personality_list(),
            'hobby': up.hobby or '',
            'authors': up.get_authors_list(),
            'writing': (up.writing or '')[:400],
            'reading_age': up.reading_age or '',
            'career_field': up.career_field or '',
            'weekly_read_hours': up.weekly_read_hours or '',
            'reading_platforms': up.get_reading_platforms_list(),
        }
    except UserProfile.DoesNotExist:
        pass

    return {
        'collections': collections,
        'history': history,
        'profile': profile,
        'global_stats': gstats,
        'avatar': user.avatar or _DEFAULT_AVATAR,
        'user_has_custom_avatar': 'default-avatar' not in (user.avatar or ''),
    }


def getUserDataForAI(request):
    """前端展示书架/浏览计数；对话时服务端会再次 build_ai_user_context 保证一致。"""
    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '未登录'})
    try:
        user = User.objects.get(username=uname)
        ctx = build_ai_user_context(user)
        from utils.llm_client import get_llm_public_meta

        payload = {
            'code': 200,
            'collections': ctx['collections'],
            'history': ctx['history'],
            'profile': ctx['profile'],
            'global_stats': ctx['global_stats'],
            'avatar': ctx.get('avatar') or (user.avatar or _DEFAULT_AVATAR),
            'user_has_custom_avatar': ctx.get('user_has_custom_avatar', False),
        }
        payload.update(get_llm_public_meta())
        return JsonResponse(payload)
    except Exception as e:
        return JsonResponse({'code': 500, 'msg': str(e)})


def aiLlmValidate(request):
    """校验用户填写的大模型 API Key + 厂商 + 模型；成功后在 session 写入指纹供 aiChat 使用。"""
    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})
    if request.method != 'POST':
        return JsonResponse({'code': 405, 'msg': '方法不允许'})
    try:
        data = json.loads(request.body)
    except Exception:
        return JsonResponse({'code': 400, 'msg': '无效请求'})
    from utils.llm_client import (
        explain_user_llm_parse_failure,
        parse_user_llm_from_request,
        user_llm_fingerprint_from_request,
        validate_user_llm_connection,
    )

    user_llm = parse_user_llm_from_request(data)
    if not user_llm:
        return JsonResponse({'code': 400, 'msg': explain_user_llm_parse_failure(data)})
    ok, err = validate_user_llm_connection(
        user_llm['api_key'],
        user_llm['base'],
        user_llm['model'],
        timeout=min(25, user_llm['timeout']),
    )
    if not ok:
        return JsonResponse({'code': 400, 'msg': err or '校验失败'})
    fp = user_llm_fingerprint_from_request(data)
    if fp:
        request.session['user_llm_valid_fp'] = fp
        request.session.modified = True
    return JsonResponse({'code': 200, 'msg': 'ok'})


def aiChat(request):
    """基于服务端用户上下文 + 全库数据的规则型「顾问」回复；可选接入 OpenAI 兼容大模型（环境变量 AI_LLM_*）。"""
    import random
    import re

    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})

    try:
        data = json.loads(request.body)
        message = (data.get('message') or '').strip()
        page_ctx = (data.get('pageContext') or data.get('page_hint') or '').strip()
        auto_web_search = bool(data.get('autoWebSearch'))
        # 前端「大模型 API / 站内规则」；未传时默认 True 以兼容旧客户端
        use_llm_api = bool(data.get('useLlmApi', True))
        requested_llm_model = (data.get('llmModel') or '').strip()
        if not message:
            return JsonResponse({'code': 400, 'msg': '请输入内容'})

        user = User.objects.get(username=uname)
        ctx = build_ai_user_context(user)
        collections = ctx['collections']
        history = ctx['history']
        profile = ctx['profile']
        gstats = ctx['global_stats']

        def fmt_read(v):
            try:
                x = float(v or 0)
                return f"{x / 10000:.1f}万" if x >= 10000 else str(int(x))
            except (TypeError, ValueError):
                return '0'

        def ai_plain(t):
            """AI 回复面向纯文本展示，去掉 Markdown 加粗标记"""
            return (t or '').replace('**', '')

        def _with_ai_sources(t):
            """每条成功回复末尾统一标注：站内规则、联网搜索；若启用大模型则一并说明。"""
            body = ai_plain(t or '')
            foot = (
                '\n\n---\n'
                '📎 数据来源：\n'
                '• 站内规则：本站书库统计、书架/浏览记录、灵感档案及平台功能说明等；\n'
                '• 联网搜索：公开网页摘要（在开启「自动联网」或使用「联网搜/搜:/联网查」等时纳入）；\n'
                '• 大模型（若已启用）：在站内与联网信息基础上进行语言组织与补充。'
            )
            return body + foot

        def jr_ok(text, thinking=None):
            """统一成功响应，可选附带思考步骤（供前端折叠展示）。"""
            payload = {'code': 200, 'response': _with_ai_sources(text)}
            if thinking:
                payload['thinking'] = thinking
            return JsonResponse(payload)

        TRACE_RULE = [
            '已读取用户书架、浏览与灵感档案',
            '已按站内规则匹配问题类型',
            '已生成结构化回复',
        ]

        from utils.llm_client import (
            build_llm_fallback_system_prompt,
            build_llm_system_prompt,
            get_llm_settings,
            openai_compatible_chat,
            parse_user_llm_from_request,
            resolve_llm_model_for_request,
            user_llm_fingerprint_from_request,
        )

        llm_cfg = get_llm_settings()
        user_llm = parse_user_llm_from_request(data)

        # —— 联网检索（公开网页摘要，需明确「联网搜 / 搜:」等意图）——
        from utils.web_search import extract_search_query, is_web_search_intent, search_web

        if is_web_search_intent(message) or auto_web_search:
            q = extract_search_query(message)
            if len(q) < 2:
                return jr_ok(
                    '请说明要检索的关键词。例如：「联网搜 诡秘之主」「搜: 2025 网文趋势」「联网查 起点中文网」',
                    ['已识别联网检索意图', '关键词过短，请补充具体检索词'],
                )
            hits = search_web(q, max_results=5)
            if not hits:
                return jr_ok(
                    f'未检索到「{q}」的可用公开结果。可尝试：缩短关键词（如「网文趋势」）、换说法，或稍后再试；'
                    f'若部署环境无外网或搜索引擎被拦截，也会无法拉取资料。',
                    ['已识别联网检索意图', f'检索关键词：「{q}」', '未检索到可用公开网页摘要'],
                )
            lines = []
            for i, h in enumerate(hits, 1):
                title = (h.get('title') or '(无标题)').strip()
                body = (h.get('body') or '').strip()
                href = (h.get('href') or '').strip()
                if body:
                    lines.append(f'{i}. {title}\n   {body}\n   🔗 {href}')
                else:
                    lines.append(f'{i}. {title}\n   🔗 {href}')
            response = (
                f'🌐 联网检索「{q}」（摘要来自公开网页，仅供参考，请自行甄别）\n\n'
                + '\n\n'.join(lines)
            )
            return jr_ok(
                response,
                ['已识别联网检索意图', f'检索关键词：「{q}」', '已拉取并整理公开网页摘要'],
            )

        # —— 使用用户自带密钥前须已通过「验证 API」且配置未改 ——
        if use_llm_api and user_llm:
            _fp = user_llm_fingerprint_from_request(data)
            if _fp and request.session.get('user_llm_valid_fp') != _fp:
                return JsonResponse({
                    'code': 403,
                    'msg': '请先点击「验证 API」按钮，确认密钥与模型可用后再发送',
                })

        # —— 大模型（靠前）：无服务端或 primary 模式时，用户自带 Key 优先于服务端 ——
        _early_slot = use_llm_api and ((not llm_cfg) or (llm_cfg.get('mode') == 'primary'))
        if _early_slot:
            sys_prompt = build_llm_system_prompt(uname, page_ctx, ctx)
            _llm_trace_base = [
                '已加载用户上下文（书架/浏览/灵感档案）',
                f'页面：{page_ctx or "（未标注）"}',
                '已构建系统提示词（含书库统计）',
            ]
            if user_llm:
                llm_text, _e = openai_compatible_chat(
                    user_llm['api_key'],
                    user_llm['base'],
                    user_llm['model'],
                    [
                        {'role': 'system', 'content': sys_prompt},
                        {'role': 'user', 'content': message},
                    ],
                    timeout=user_llm['timeout'],
                    max_tokens=768,
                    temperature=0.48,
                )
                if llm_text:
                    return jr_ok(
                        llm_text,
                        _llm_trace_base + [f'调用大模型（用户密钥）：{user_llm["model"]}', '大模型已返回正文'],
                    )
            if llm_cfg and llm_cfg['mode'] == 'primary':
                eff_model = resolve_llm_model_for_request(requested_llm_model)
                llm_text, _e = openai_compatible_chat(
                    llm_cfg['api_key'],
                    llm_cfg['base'],
                    eff_model,
                    [
                        {'role': 'system', 'content': sys_prompt},
                        {'role': 'user', 'content': message},
                    ],
                    timeout=llm_cfg['timeout'],
                    max_tokens=768,
                    temperature=0.48,
                )
                if llm_text:
                    return jr_ok(
                        llm_text,
                        _llm_trace_base + [f'调用服务端大模型：{eff_model}', '大模型已返回正文'],
                    )
            # 失败则继续走下方规则，保证可用性

        # —— 推荐 / 书荒（优先于「功能/导航」，避免「推荐功能」误判） ——
        if any(kw in message for kw in ('推荐', '书荒', '粮草', '找书', '好看', '类似')):
            from utils.getPublicData import getnovelData
            all_novels = getnovelData()
            types_pool = []
            for c in collections[:12]:
                if c.get('type'):
                    types_pool.append(c['type'])
            for h in history[:15]:
                if h.get('type') and h['type'] != '未知':
                    types_pool.append(h['type'])
            if profile.get('favorite_types'):
                types_pool.extend(profile['favorite_types'])

            favorite_type = '玄幻'
            if types_pool:
                from collections import Counter
                favorite_type = Counter(types_pool).most_common(1)[0][0]

            type_novels = [n for n in all_novels if favorite_type in str(n.get('type', ''))][:8]
            if not type_novels:
                type_novels = all_novels[:8]

            novel_list = '\n'.join([
                f"  • **{n.get('title', '未知')}** — {n.get('author', '')}（阅读 {fmt_read(n.get('allRead'))}）"
                for n in type_novels[:6]
            ])
            basis = '你的书架/浏览/档案' if types_pool else '全站热门'
            response = f"""🎯 **推荐（参考类型：{favorite_type}，依据：{basis}）**

{novel_list}

在 **灵境书库** 可筛选同类型；**个人中心** 可查看收藏与历史。"""
            return jr_ok(response, TRACE_RULE)

        # —— 平台导航 / 板块说明 ——
        nav_kw = ('导航', '板块', '跳转', '去哪', '有哪些页', '什么功能', '怎么用', '平台', '网址', '路由')
        if any(kw in message for kw in nav_kw) or 'lead' in message.lower():
            response = """📌 **小说智析 · 功能地图**

• **导航中心** `/myApp/lead/` — 转盘进入各板块  
• **量衡万象** `/myApp/firstPage/structure/` — KPI、畅销/类型/气泡/分类结构图（独立页面）  
• **语澜星潮** `/myApp/firstPage/semantic/` — 词云、阅读趋势、作家/小说榜（独立页面）  
• **灵境书库 · 网文史记** `/myApp/secondPage/` — 3D 检索、书架、浏览记录；页内切换「网文史记」为大神星图与叙事视界（`/myApp/thirdPage/` 自动跳转同页 `?tab=timeline`）  
• **个人中心** `/myApp/fourthPage/` — 资料、收藏、历史  
• **灵感工坊** `/myApp/fifthPage/` — 问卷档案与灵感生成  

登录后从导航中心进入最顺。"""
            if page_ctx:
                response += f"\n\n你当前页面：**{page_ctx}**。"
            return jr_ok(response, TRACE_RULE)

        # —— 全库 / 类型规模 ——
        if any(kw in message for kw in ('书库', '多少本', '共多少', '几条数据')) or (
                '类型' in message and any(kw in message for kw in ('多少', '分布', '统计', '概览', '本'))):
            lines = gstats['type_distribution'][:10]
            txt = '\n'.join([f"  • {x['type']}：**{x['count']}** 本" for x in lines])
            topn = gstats['top_by_read'][:5]
            hot = '\n'.join([f"  • 《{x['title'][:40]}》— {fmt_read(x['allRead'])} 阅读 · {x['type']}" for x in topn])
            response = f"""📚 **书库概览**

- 书目条数约：**{gstats['total_novels']}**（以 CSV 为准）

**类型规模（节选）**
{txt}

**阅读量居前参考**
{hot}
"""
            return jr_ok(response, TRACE_RULE)

        # —— 阅读偏好 + 灵感档案 ——
        pref_kw = ('阅读偏好', '看什么类型', '题材', '档案', '灵感', '问卷', '个性化')
        if any(kw in message for kw in pref_kw):
            lines = []
            if profile.get('favorite_types'):
                lines.append(f"- 档案中喜欢的类型：{', '.join(profile['favorite_types'][:8])}")
            if profile.get('personality'):
                lines.append(f"- 性格标签：{', '.join(profile['personality'][:6])}")
            if profile.get('authors'):
                lines.append(f"- 关注的作者：{', '.join(profile['authors'][:6])}")
            if profile.get('reading_age'):
                lines.append(f"- 阅龄：{profile['reading_age']}")
            if profile.get('career_field'):
                lines.append(f"- 职业领域：{profile['career_field']}")
            if profile.get('weekly_read_hours'):
                lines.append(f"- 周均阅读时长：{profile['weekly_read_hours']}")
            if profile.get('reading_platforms'):
                lines.append(f"- 常用平台：{', '.join(profile['reading_platforms'][:10])}")
            if history:
                from collections import Counter
                tc = Counter((h.get('type') or '未知') for h in history[:25])
                top_t = tc.most_common(3)
                lines.append(f"- 近期浏览偏好的类型：{', '.join([f'{t[0]}({t[1]}次)' for t in top_t])}")
            if collections:
                lines.append(f"- 书架中已有 **{len(collections)}** 本收藏（可作口味参考）")

            if lines:
                response = '📊 **偏好与档案摘要**\n\n' + '\n'.join(lines)
                response += '\n\n💡 可到「灵感工坊」完善档案，或在「灵境书库」多翻书，我会结合记录给更准的推荐。'
            else:
                response = '暂时缺少浏览与档案数据。建议在 **灵境书库** 打开几本书（会记入浏览历史），或在 **灵感工坊** 填写问卷。'
            return jr_ok(response, TRACE_RULE)

        # —— 流行 / 趋势 ——
        if any(kw in message for kw in ('流行', '热门', '趋势', '最火', '排行榜')):
            top_types = gstats['type_distribution'][:8]
            trend_list = '\n'.join([f"  {i+1}. **{t['type']}**（{t['count']} 本）" for i, t in enumerate(top_types)])
            response = f"""📈 **类型热度（按库内数量）**

{trend_list}

另可在 **数据洞察** 看阅读量、词云与分类专项图。"""
            return jr_ok(response, TRACE_RULE)

        # —— 帮助 ——
        if any(kw in message for kw in ('帮助', '能做什么', '你会什么')):
            response = """🤖 **我可以帮你：**

• 介绍各 **板块导航** 与 URL  
• 说明 **书库规模**、类型分布、热门阅读  
• 结合 **书架 + 浏览 + 灵感档案** 做偏好分析  
• **书荒推荐**、**热门类型**、按关键词 **搜书名/作者**  
• **联网检索**：在助手内勾选「自动联网」可每轮自动拉取公开网页摘要；也可说「联网搜 xxx」「搜: xxx」「联网查 xxx」
• 若部署时配置了 **大模型 API**（DeepSeek / 通义千问等），可在助手内选择「站内规则」或「大模型 API」作为回答来源

直接描述你的问题即可。"""
            return jr_ok(response, TRACE_RULE)

        # —— 标题/作者关键词检索 ——
        keywords = re.findall(r'[\u4e00-\u9fa5]{2,}', message)
        matched_novels = []
        from utils.getPublicData import getnovelData
        all_novels = getnovelData()
        for n in all_novels:
            for kw in keywords:
                if kw in str(n.get('title', '')) or kw in str(n.get('author', '')):
                    matched_novels.append(n)
                    break
            if len(matched_novels) >= 40:
                break

        if matched_novels:
            results = matched_novels[:8]
            novel_list = '\n'.join([
                f"  • **{r.get('title', '未知')}** — {r.get('author', '未知')} · {r.get('type', '')}"
                for r in results
            ])
            response = f"""🔍 **可能相关的书目**

{novel_list}

共命中约 **{len(matched_novels)}** 本（展示前 8 本）。换关键词可继续搜。"""
            return jr_ok(response, TRACE_RULE)

        if use_llm_api and llm_cfg and llm_cfg['mode'] == 'fallback':
            fb_sys = build_llm_fallback_system_prompt(uname, page_ctx, ctx)
            _fb_trace = [
                '未命中快捷规则，进入大模型兜底',
                f'页面：{page_ctx or "（未标注）"}',
                '已构建兜底系统提示词',
            ]
            if user_llm:
                llm_text, _e = openai_compatible_chat(
                    user_llm['api_key'],
                    user_llm['base'],
                    user_llm['model'],
                    [
                        {'role': 'system', 'content': fb_sys},
                        {'role': 'user', 'content': message},
                    ],
                    timeout=user_llm['timeout'],
                    max_tokens=768,
                    temperature=0.48,
                )
                if llm_text:
                    return jr_ok(
                        llm_text,
                        _fb_trace + [f'调用大模型（用户密钥）：{user_llm["model"]}', '大模型已返回正文'],
                    )
            eff_model = resolve_llm_model_for_request(requested_llm_model)
            llm_text, _e = openai_compatible_chat(
                llm_cfg['api_key'],
                llm_cfg['base'],
                eff_model,
                [
                    {'role': 'system', 'content': fb_sys},
                    {'role': 'user', 'content': message},
                ],
                timeout=llm_cfg['timeout'],
                max_tokens=768,
                temperature=0.48,
            )
            if llm_text:
                return jr_ok(
                    llm_text,
                    _fb_trace + [f'调用服务端大模型：{eff_model}', '大模型已返回正文'],
                )

        responses = [
            '我还没完全理解 🤔 可以换种说法，或试试下面的方向：',
            '让我对齐一下你的需求 📝 你可以问我：',
        ]
        response = random.choice(responses) + """

• 平台有哪些页面、怎么跳转？  
• 书库里大概多少书、各类型多少本？  
• 根据我的浏览/书架推荐几本  
• 现在哪类书在库里最多？  
• 直接输入 **书名或作者** 片段搜索  
• **联网搜** 关键词（如：联网搜 诡秘之主）

也可以先打开 **数据洞察 / 灵境书库** 再问我页面里的数据含义。"""
        return jr_ok(response, TRACE_RULE + ['未匹配到特定意图，已返回通用引导'])

    except Exception as e:
        print(f"AI Chat Error: {e}")
        import traceback
        traceback.print_exc()
        return JsonResponse({'code': 500, 'msg': '服务暂不可用'})


# ==================== 交流社区 ====================

def community_page(request):
    """交流社区页面（需登录）"""
    uname = request.session.get('username')
    if not uname:
        return redirect('login')
    try:
        u = User.objects.get(username=uname)
    except User.DoesNotExist:
        return redirect('login')
    ctx = {
        'username': uname,
        'user_id': u.id,
        'fourth_page_url': reverse('fourthPage'),
        'analytics_url': reverse('community_analytics'),
    }
    ctx.update(_avatar_context_for_username(uname))
    return render(request, 'community.html', ctx)


def _validate_community_image_urls(raw):
    """仅允许本站上传目录下的图片 URL，最多 9 张"""
    if not isinstance(raw, list):
        return []
    prefix = '/static/assets/img/community/'
    out = []
    for u in raw[:9]:
        if not isinstance(u, str):
            continue
        u = u.strip()
        if '..' in u or '\x00' in u:
            continue
        if u.startswith(prefix) and len(u) < 500:
            out.append(u)
    return out


def community_analytics_page(request):
    """交流数据分析仪表盘（需登录）"""
    uname = request.session.get('username')
    if not uname:
        return redirect('login')
    ctx = {'username': uname, 'stats': _compute_community_analytics()}
    ctx.update(_avatar_context_for_username(uname))
    return render(request, 'community_analytics.html', ctx)


@csrf_exempt
def community_api_analytics(request):
    """GET 交流统计数据 JSON（供看板刷新）"""
    if request.method != 'GET':
        return JsonResponse({'code': 405, 'msg': '方法不允许'})
    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})
    return JsonResponse({'code': 200, 'data': _compute_community_analytics()})


def _compute_community_analytics():
    """汇总帖子/评论/点赞与词频（帖子+评论正文合并）"""
    total_posts = CommunityPost.objects.count()
    total_comments = CommunityComment.objects.count()
    total_post_likes = PostLike.objects.count()
    total_comment_likes = CommentLike.objects.count()
    total_reposts = CommunityPost.objects.exclude(repost_of_id__isnull=True).count()

    u_post = set(CommunityPost.objects.values_list('user_id', flat=True))
    u_cmt = set(CommunityComment.objects.values_list('user_id', flat=True))
    active_users = len(u_post | u_cmt)

    texts = []
    for t in CommunityPost.objects.values_list('content', flat=True):
        if t and str(t).strip():
            texts.append(str(t))
    for t in CommunityComment.objects.values_list('content', flat=True):
        if t and str(t).strip():
            texts.append(str(t))
    blob = '\n'.join(texts)

    top_chars = []
    if blob:
        cjk = [c for c in blob if '\u4e00' <= c <= '\u9fff']
        top_chars = [{'text': k, 'count': v} for k, v in Counter(cjk).most_common(24)]

    top_words = []
    if blob:
        try:
            import jieba

            stop = set(
                '的了和在是有我你他她它会与及或而但啊吧吗呀么呢这那之一个为以于对中可都也到要说就去让从与及与其并及或则若乃'
            )
            words = []
            for w in jieba.cut(blob):
                w = w.strip()
                if len(w) < 2:
                    continue
                if w in stop or re.match(r'^[\s\d\W]+$', w):
                    continue
                words.append(w)
            top_words = [{'text': k, 'count': v} for k, v in Counter(words).most_common(36)]
        except Exception:
            cjk2 = ''.join(c for c in blob if '\u4e00' <= c <= '\u9fff')
            bi = [cjk2[i : i + 2] for i in range(max(0, len(cjk2) - 1))]
            top_words = [{'text': k, 'count': v} for k, v in Counter(bi).most_common(36)]

    top_posters = []
    rows = (
        User.objects.annotate(pc=Count('community_posts'))
        .filter(pc__gt=0)
        .order_by('-pc')[:10]
    )
    for u in rows:
        top_posters.append({'username': u.username, 'post_count': u.pc})

    now = timezone.now()
    daily_posts = []
    for i in range(6, -1, -1):
        day = (now - timedelta(days=i)).date()
        daily_posts.append(
            {
                'date': day.isoformat(),
                'posts': CommunityPost.objects.filter(
                    created_at__date=day
                ).count(),
                'comments': CommunityComment.objects.filter(created_at__date=day).count(),
            }
        )

    return {
        'total_posts': total_posts,
        'total_comments': total_comments,
        'total_post_likes': total_post_likes,
        'total_comment_likes': total_comment_likes,
        'total_reposts': total_reposts,
        'active_users': active_users,
        'top_chars': top_chars,
        'top_words': top_words,
        'top_posters': top_posters,
        'daily': daily_posts,
        'text_units': len(blob),
    }


@csrf_exempt
def upload_community_image(request):
    """交流区配图上传（multipart，字段 image）"""
    if request.method != 'POST':
        return JsonResponse({'code': 405, 'msg': '仅支持 POST'})
    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})
    if 'image' not in request.FILES:
        return JsonResponse({'code': 400, 'msg': '请选择图片'})
    import os
    from django.conf import settings
    import uuid

    f = request.FILES['image']
    if f.size > 5 * 1024 * 1024:
        return JsonResponse({'code': 400, 'msg': '单张图片不超过 5MB'})
    ext = os.path.splitext(f.name)[1].lower()
    allowed = {'.jpg', '.jpeg', '.png', '.gif', '.webp'}
    if ext not in allowed:
        return JsonResponse({'code': 400, 'msg': '仅支持 jpg、png、gif、webp'})

    try:
        User.objects.get(username=uname)
    except User.DoesNotExist:
        return JsonResponse({'code': 404, 'msg': '用户不存在'})

    img_dir = os.path.join(settings.BASE_DIR, 'static', 'assets', 'img', 'community')
    os.makedirs(img_dir, exist_ok=True)
    filename = f"{uuid.uuid4().hex}{ext}"
    filepath = os.path.join(img_dir, filename)
    with open(filepath, 'wb+') as out:
        for chunk in f.chunks():
            out.write(chunk)
    url = f'/static/assets/img/community/{filename}'
    return JsonResponse({'code': 200, 'url': url})


def _community_user_dict(user_obj):
    return {
        'username': user_obj.username,
        'avatar': (getattr(user_obj, 'avatar', None) or '').strip() or _DEFAULT_AVATAR,
    }


def _community_serialize_post(post, current_user=None):
    """单帖序列化（含嵌套转发原帖摘要）"""
    uid = current_user.id if current_user else None
    liked = False
    bookmarked = False
    if uid:
        liked = PostLike.objects.filter(user_id=uid, post_id=post.id).exists()
        bookmarked = PostBookmark.objects.filter(user_id=uid, post_id=post.id).exists()
    like_count = getattr(post, 'like_count', None)
    if like_count is None:
        like_count = post.post_likes.count()
    comment_count = getattr(post, 'comment_count', None)
    if comment_count is None:
        comment_count = post.comments.count()
    repost_count = getattr(post, 'repost_count', None)
    if repost_count is None:
        repost_count = post.reposts.count()
    imgs = getattr(post, 'image_urls', None) or []
    if not isinstance(imgs, list):
        imgs = []
    out = {
        'id': post.id,
        'content': post.content or '',
        'image_urls': imgs,
        'is_featured': bool(getattr(post, 'is_featured', False)),
        'bookmarked': bookmarked,
        'author': _community_user_dict(post.user),
        'created_at': post.created_at.strftime('%Y-%m-%d %H:%M'),
        'like_count': like_count,
        'liked': liked,
        'comment_count': comment_count,
        'repost_count': repost_count,
        'repost_of': None,
    }
    if post.repost_of_id:
        op = post.repost_of
        oimgs = getattr(op, 'image_urls', None) or []
        if not isinstance(oimgs, list):
            oimgs = []
        out['repost_of'] = {
            'id': op.id,
            'content': op.content or '',
            'image_urls': oimgs,
            'author': _community_user_dict(op.user),
            'created_at': op.created_at.strftime('%Y-%m-%d %H:%M'),
        }
    return out


def _community_posts_base_qs():
    return (
        CommunityPost.objects.select_related('user', 'repost_of', 'repost_of__user')
        .annotate(
            like_count=Count('post_likes', distinct=True),
            comment_count=Count('comments', distinct=True),
            repost_count=Count('reposts', distinct=True),
        )
    )


def _community_posts_filtered(scope, current_user, search_q):
    """scope: all|following|subscription|featured|bookmarks|history"""
    q = (search_q or '').strip()
    qs = _community_posts_base_qs()
    if q:
        qs = qs.filter(Q(content__icontains=q) | Q(user__username__icontains=q))

    if scope in ('following', 'subscription'):
        if not current_user:
            return qs.none()
        fids = list(
            UserFollow.objects.filter(follower=current_user).values_list('following_id', flat=True)
        )
        if not fids:
            return qs.none()
        return qs.filter(user_id__in=fids).order_by('-created_at')

    if scope == 'featured':
        feat = qs.filter(is_featured=True)
        if feat.exists():
            return feat.order_by('-created_at')
        return qs.order_by('-like_count', '-created_at')

    if scope == 'bookmarks':
        if not current_user:
            return qs.none()
        return qs.filter(bookmarks__user=current_user).distinct().order_by('-created_at')

    if scope == 'history':
        if not current_user:
            return qs.none()
        pids = list(
            CommunityPostView.objects.filter(user=current_user)
            .order_by('-last_viewed')
            .values_list('post_id', flat=True)[:500]
        )
        if not pids:
            return qs.none()
        order_case = Case(*[When(pk=pk, then=pos) for pos, pk in enumerate(pids)])
        return qs.filter(pk__in=pids).order_by(order_case)

    return qs.order_by('-created_at')


@csrf_exempt
def community_api_posts(request):
    """GET 帖子列表（分页） scope=all|following|subscription|featured|bookmarks|history  q=关键词"""
    uname = request.session.get('username')
    current_user = None
    if uname:
        try:
            current_user = User.objects.get(username=uname)
        except User.DoesNotExist:
            pass
    try:
        page = max(1, int(request.GET.get('page', 1)))
        page_size = min(30, max(5, int(request.GET.get('page_size', 12))))
    except (TypeError, ValueError):
        page, page_size = 1, 12

    scope = (request.GET.get('scope') or 'all').strip()
    if scope not in ('all', 'following', 'subscription', 'featured', 'bookmarks', 'history'):
        scope = 'all'
    search_q = request.GET.get('q', '')

    qs = _community_posts_filtered(scope, current_user, search_q)
    paginator = Paginator(qs, page_size)
    try:
        pg = paginator.page(page)
    except (EmptyPage, PageNotAnInteger):
        pg = paginator.page(1)

    data = [_community_serialize_post(p, current_user) for p in pg.object_list]
    return JsonResponse({
        'code': 200,
        'data': data,
        'page': pg.number,
        'total_pages': paginator.num_pages,
        'total': paginator.count,
        'scope': scope,
    })


@csrf_exempt
def community_api_post_create(request):
    """POST 发帖"""
    if request.method != 'POST':
        return JsonResponse({'code': 405, 'msg': '方法不允许'})
    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})
    try:
        body = json.loads(request.body.decode('utf-8') or '{}')
    except json.JSONDecodeError:
        body = {}
    content = (body.get('content') or request.POST.get('content') or '').strip()
    image_urls = _validate_community_image_urls(body.get('images') or body.get('image_urls') or [])
    if not content and not image_urls:
        return JsonResponse({'code': 400, 'msg': '请输入文字/表情或添加图片'})
    if len(content) > 8000:
        return JsonResponse({'code': 400, 'msg': '内容过长'})
    try:
        user_obj = User.objects.get(username=uname)
    except User.DoesNotExist:
        return JsonResponse({'code': 401, 'msg': '用户无效'})
    post = CommunityPost.objects.create(user=user_obj, content=content, image_urls=image_urls)
    return JsonResponse({'code': 200, 'msg': 'ok', 'post': _community_serialize_post(post, user_obj)})


@csrf_exempt
def community_api_repost(request):
    """POST 转发：可选附言 + 引用原帖"""
    if request.method != 'POST':
        return JsonResponse({'code': 405, 'msg': '方法不允许'})
    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})
    try:
        body = json.loads(request.body.decode('utf-8') or '{}')
    except json.JSONDecodeError:
        body = {}
    oid = body.get('original_id') or request.POST.get('original_id')
    try:
        oid = int(oid)
    except (TypeError, ValueError):
        return JsonResponse({'code': 400, 'msg': '无效的原帖'})
    quote = (body.get('quote') or request.POST.get('quote') or '').strip()
    if len(quote) > 8000:
        return JsonResponse({'code': 400, 'msg': '附言过长'})
    try:
        user_obj = User.objects.get(username=uname)
        original = CommunityPost.objects.get(pk=oid)
    except User.DoesNotExist:
        return JsonResponse({'code': 401, 'msg': '用户无效'})
    except CommunityPost.DoesNotExist:
        return JsonResponse({'code': 404, 'msg': '原帖不存在'})
    post = CommunityPost.objects.create(
        user=user_obj, content=quote, repost_of=original
    )
    return JsonResponse({'code': 200, 'msg': 'ok', 'post': _community_serialize_post(post, user_obj)})


@csrf_exempt
def community_api_comments(request):
    """GET 某帖全部评论（扁平，含 parent_id 供前端叠楼）"""
    if request.method != 'GET':
        return JsonResponse({'code': 405, 'msg': '方法不允许'})
    uname = request.session.get('username')
    current_user = None
    if uname:
        try:
            current_user = User.objects.get(username=uname)
        except User.DoesNotExist:
            pass
    pid = request.GET.get('post_id')
    try:
        pid = int(pid)
    except (TypeError, ValueError):
        return JsonResponse({'code': 400, 'msg': '缺少 post_id'})
    if not CommunityPost.objects.filter(pk=pid).exists():
        return JsonResponse({'code': 404, 'msg': '帖子不存在'})

    rows = list(
        CommunityComment.objects.filter(post_id=pid)
        .select_related('user')
        .annotate(like_count=Count('comment_likes', distinct=True))
        .order_by('created_at')
    )
    liked_ids = set()
    if current_user and rows:
        liked_ids = set(
            CommentLike.objects.filter(
                user=current_user, comment_id__in=[c.id for c in rows]
            ).values_list('comment_id', flat=True)
        )

    def one(c):
        return {
            'id': c.id,
            'post_id': c.post_id,
            'parent_id': c.parent_id,
            'content': c.content,
            'author': _community_user_dict(c.user),
            'created_at': c.created_at.strftime('%Y-%m-%d %H:%M'),
            'like_count': getattr(c, 'like_count', c.comment_likes.count()),
            'liked': c.id in liked_ids,
        }

    return JsonResponse({'code': 200, 'data': [one(c) for c in rows]})


@csrf_exempt
def community_api_comment_create(request):
    """POST 评论 / 回复（叠楼）"""
    if request.method != 'POST':
        return JsonResponse({'code': 405, 'msg': '方法不允许'})
    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})
    try:
        body = json.loads(request.body.decode('utf-8') or '{}')
    except json.JSONDecodeError:
        body = {}
    try:
        post_id = int(body.get('post_id') or request.POST.get('post_id'))
    except (TypeError, ValueError):
        return JsonResponse({'code': 400, 'msg': '缺少 post_id'})
    content = (body.get('content') or request.POST.get('content') or '').strip()
    if not content:
        return JsonResponse({'code': 400, 'msg': '内容不能为空'})
    if len(content) > 4000:
        return JsonResponse({'code': 400, 'msg': '内容过长'})
    parent_id = body.get('parent_id') or request.POST.get('parent_id')
    if parent_id in (None, ''):
        parent_id = None
    else:
        try:
            parent_id = int(parent_id)
        except (TypeError, ValueError):
            return JsonResponse({'code': 400, 'msg': '无效的 parent_id'})
    try:
        user_obj = User.objects.get(username=uname)
        post = CommunityPost.objects.get(pk=post_id)
    except User.DoesNotExist:
        return JsonResponse({'code': 401, 'msg': '用户无效'})
    except CommunityPost.DoesNotExist:
        return JsonResponse({'code': 404, 'msg': '帖子不存在'})
    parent = None
    if parent_id is not None:
        try:
            parent = CommunityComment.objects.get(pk=parent_id, post_id=post_id)
        except CommunityComment.DoesNotExist:
            return JsonResponse({'code': 400, 'msg': '回复对象不存在'})
    c = CommunityComment.objects.create(
        post=post, user=user_obj, parent=parent, content=content
    )
    c = CommunityComment.objects.filter(pk=c.pk).annotate(
        like_count=Count('comment_likes', distinct=True)
    ).select_related('user').first()
    return JsonResponse({
        'code': 200,
        'comment': {
            'id': c.id,
            'post_id': c.post_id,
            'parent_id': c.parent_id,
            'content': c.content,
            'author': _community_user_dict(c.user),
            'created_at': c.created_at.strftime('%Y-%m-%d %H:%M'),
            'like_count': c.like_count,
            'liked': False,
        },
    })


@csrf_exempt
def community_api_post_like(request):
    if request.method != 'POST':
        return JsonResponse({'code': 405, 'msg': '方法不允许'})
    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})
    try:
        body = json.loads(request.body.decode('utf-8') or '{}')
    except json.JSONDecodeError:
        body = {}
    try:
        post_id = int(body.get('post_id') or request.POST.get('post_id'))
    except (TypeError, ValueError):
        return JsonResponse({'code': 400, 'msg': '缺少 post_id'})
    try:
        user_obj = User.objects.get(username=uname)
        post = CommunityPost.objects.get(pk=post_id)
    except User.DoesNotExist:
        return JsonResponse({'code': 401, 'msg': '用户无效'})
    except CommunityPost.DoesNotExist:
        return JsonResponse({'code': 404, 'msg': '帖子不存在'})
    pl, created = PostLike.objects.get_or_create(user=user_obj, post=post)
    if not created:
        pl.delete()
        liked = False
    else:
        liked = True
    cnt = post.post_likes.count()
    return JsonResponse({'code': 200, 'liked': liked, 'like_count': cnt})


@csrf_exempt
def community_api_comment_like(request):
    if request.method != 'POST':
        return JsonResponse({'code': 405, 'msg': '方法不允许'})
    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})
    try:
        body = json.loads(request.body.decode('utf-8') or '{}')
    except json.JSONDecodeError:
        body = {}
    try:
        comment_id = int(body.get('comment_id') or request.POST.get('comment_id'))
    except (TypeError, ValueError):
        return JsonResponse({'code': 400, 'msg': '缺少 comment_id'})
    try:
        user_obj = User.objects.get(username=uname)
        cobj = CommunityComment.objects.get(pk=comment_id)
    except User.DoesNotExist:
        return JsonResponse({'code': 401, 'msg': '用户无效'})
    except CommunityComment.DoesNotExist:
        return JsonResponse({'code': 404, 'msg': '评论不存在'})
    cl, created = CommentLike.objects.get_or_create(user=user_obj, comment=cobj)
    if not created:
        cl.delete()
        liked = False
    else:
        liked = True
    cnt = cobj.comment_likes.count()
    return JsonResponse({'code': 200, 'liked': liked, 'like_count': cnt})


@csrf_exempt
def community_api_bookmark(request):
    """POST 收藏/取消收藏帖子 {post_id, action: save|unsave}"""
    if request.method != 'POST':
        return JsonResponse({'code': 405, 'msg': '方法不允许'})
    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})
    try:
        body = json.loads(request.body.decode('utf-8') or '{}')
    except json.JSONDecodeError:
        body = {}
    try:
        post_id = int(body.get('post_id') or request.POST.get('post_id'))
    except (TypeError, ValueError):
        return JsonResponse({'code': 400, 'msg': '缺少 post_id'})
    action = (body.get('action') or request.POST.get('action') or 'save').strip()
    try:
        user_obj = User.objects.get(username=uname)
        post = CommunityPost.objects.get(pk=post_id)
    except User.DoesNotExist:
        return JsonResponse({'code': 401, 'msg': '用户无效'})
    except CommunityPost.DoesNotExist:
        return JsonResponse({'code': 404, 'msg': '帖子不存在'})
    if action == 'unsave':
        PostBookmark.objects.filter(user=user_obj, post=post).delete()
        return JsonResponse({'code': 200, 'bookmarked': False})
    PostBookmark.objects.get_or_create(user=user_obj, post=post)
    return JsonResponse({'code': 200, 'bookmarked': True})


@csrf_exempt
def community_api_record_view(request):
    """POST 记录浏览帖子 {post_id}"""
    if request.method != 'POST':
        return JsonResponse({'code': 405, 'msg': '方法不允许'})
    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})
    try:
        body = json.loads(request.body.decode('utf-8') or '{}')
    except json.JSONDecodeError:
        body = {}
    try:
        post_id = int(body.get('post_id') or request.POST.get('post_id'))
    except (TypeError, ValueError):
        return JsonResponse({'code': 400, 'msg': '缺少 post_id'})
    try:
        user_obj = User.objects.get(username=uname)
        post = CommunityPost.objects.get(pk=post_id)
    except User.DoesNotExist:
        return JsonResponse({'code': 401, 'msg': '用户无效'})
    except CommunityPost.DoesNotExist:
        return JsonResponse({'code': 404, 'msg': '帖子不存在'})
    CommunityPostView.objects.update_or_create(user=user_obj, post=post, defaults={})
    return JsonResponse({'code': 200, 'msg': 'ok'})


@csrf_exempt
def community_api_follow(request):
    """POST 关注/取消 {user_id, action: follow|unfollow}"""
    if request.method != 'POST':
        return JsonResponse({'code': 405, 'msg': '方法不允许'})
    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})
    try:
        body = json.loads(request.body.decode('utf-8') or '{}')
    except json.JSONDecodeError:
        body = {}
    try:
        target_id = int(body.get('user_id') or request.POST.get('user_id'))
    except (TypeError, ValueError):
        return JsonResponse({'code': 400, 'msg': '缺少 user_id'})
    action = (body.get('action') or request.POST.get('action') or 'follow').strip()
    try:
        me = User.objects.get(username=uname)
        target = User.objects.get(pk=target_id)
    except User.DoesNotExist:
        return JsonResponse({'code': 404, 'msg': '用户不存在'})
    if me.id == target.id:
        return JsonResponse({'code': 400, 'msg': '不能关注自己'})
    if action == 'unfollow':
        UserFollow.objects.filter(follower=me, following=target).delete()
        return JsonResponse({'code': 200, 'following': False})
    UserFollow.objects.get_or_create(follower=me, following=target)
    return JsonResponse({'code': 200, 'following': True})


@csrf_exempt
def community_api_follow_list(request):
    """GET 我关注的用户"""
    if request.method != 'GET':
        return JsonResponse({'code': 405, 'msg': '方法不允许'})
    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})
    try:
        me = User.objects.get(username=uname)
    except User.DoesNotExist:
        return JsonResponse({'code': 401, 'msg': '用户无效'})
    rows = []
    for f in UserFollow.objects.filter(follower=me).select_related('following'):
        u = f.following
        rows.append({
            'id': u.id,
            'username': u.username,
            'avatar': _community_user_dict(u)['avatar'],
            'followed_at': f.created_at.strftime('%Y-%m-%d %H:%M'),
        })
    return JsonResponse({'code': 200, 'data': rows})


@csrf_exempt
def community_api_follow_status(request):
    """GET 是否已关注 ?user_id="""
    if request.method != 'GET':
        return JsonResponse({'code': 405, 'msg': '方法不允许'})
    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})
    try:
        tid = int(request.GET.get('user_id', ''))
    except (TypeError, ValueError):
        return JsonResponse({'code': 400, 'msg': '缺少 user_id'})
    try:
        me = User.objects.get(username=uname)
    except User.DoesNotExist:
        return JsonResponse({'code': 401, 'msg': '用户无效'})
    if me.id == tid:
        return JsonResponse({'code': 200, 'following': False, 'self': True})
    ok = UserFollow.objects.filter(follower_id=me.id, following_id=tid).exists()
    return JsonResponse({'code': 200, 'following': ok, 'self': False})


@csrf_exempt
def community_api_users_search(request):
    """GET 搜索用户 ?q= 排除自己"""
    if request.method != 'GET':
        return JsonResponse({'code': 405, 'msg': '方法不允许'})
    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})
    try:
        me = User.objects.get(username=uname)
    except User.DoesNotExist:
        return JsonResponse({'code': 401, 'msg': '用户无效'})
    q = (request.GET.get('q') or '').strip()
    qs = User.objects.exclude(pk=me.id).order_by('id')[:30]
    if q:
        qs = User.objects.filter(username__icontains=q).exclude(pk=me.id).order_by('username')[:30]
    data = []
    for u in qs:
        data.append({
            'id': u.id,
            'username': u.username,
            'avatar': _community_user_dict(u)['avatar'],
            'following': UserFollow.objects.filter(follower=me, following=u).exists(),
        })
    return JsonResponse({'code': 200, 'data': data})


@csrf_exempt
def community_api_leaderboard(request):
    """GET 排行榜：发帖榜、获赞榜"""
    if request.method != 'GET':
        return JsonResponse({'code': 405, 'msg': '方法不允许'})
    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})

    top_authors = []
    for u in (
        User.objects.annotate(pc=Count('community_posts'))
        .filter(pc__gt=0)
        .order_by('-pc')[:15]
    ):
        top_authors.append({'username': u.username, 'avatar': _community_user_dict(u)['avatar'], 'post_count': u.pc})

    like_rows = (
        CommunityPost.objects.select_related('user')
        .annotate(lc=Count('post_likes', distinct=True))
        .filter(lc__gt=0)
        .order_by('-lc')[:15]
    )
    top_liked_posts = []
    for p in like_rows:
        top_liked_posts.append({
            'id': p.id,
            'post_like_count': p.lc,
            'content_preview': (p.content or '')[:80],
            'author': _community_user_dict(p.user),
        })

    return JsonResponse({'code': 200, 'data': {'top_authors': top_authors, 'top_liked_posts': top_liked_posts}})


@csrf_exempt
def community_api_messages_inbox(request):
    """GET 私信会话列表（最近联系人）"""
    if request.method != 'GET':
        return JsonResponse({'code': 405, 'msg': '方法不允许'})
    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})
    try:
        me = User.objects.get(username=uname)
    except User.DoesNotExist:
        return JsonResponse({'code': 401, 'msg': '用户无效'})

    seen = set()
    rows = []
    for m in (
        PrivateMessage.objects.filter(Q(sender=me) | Q(receiver=me))
        .select_related('sender', 'receiver')
        .order_by('-created_at')[:200]
    ):
        other = m.receiver if m.sender_id == me.id else m.sender
        if other.id in seen:
            continue
        seen.add(other.id)
        unread = PrivateMessage.objects.filter(
            sender=other, receiver=me, read_at__isnull=True
        ).count()
        rows.append({
            'user_id': other.id,
            'username': other.username,
            'avatar': _community_user_dict(other)['avatar'],
            'last_message': (m.content or '')[:120],
            'last_time': m.created_at.strftime('%Y-%m-%d %H:%M'),
            'unread': unread,
        })
        if len(rows) >= 40:
            break
    return JsonResponse({'code': 200, 'data': rows})


@csrf_exempt
def community_api_messages_thread(request):
    """GET 与某用户的私信记录 ?user_id="""
    if request.method != 'GET':
        return JsonResponse({'code': 405, 'msg': '方法不允许'})
    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})
    try:
        tid = int(request.GET.get('user_id', ''))
    except (TypeError, ValueError):
        return JsonResponse({'code': 400, 'msg': '缺少 user_id'})
    try:
        me = User.objects.get(username=uname)
        other = User.objects.get(pk=tid)
    except User.DoesNotExist:
        return JsonResponse({'code': 404, 'msg': '用户不存在'})

    PrivateMessage.objects.filter(sender=other, receiver=me, read_at__isnull=True).update(
        read_at=timezone.now()
    )
    msgs = (
        PrivateMessage.objects.filter(Q(sender=me, receiver=other) | Q(sender=other, receiver=me))
        .select_related('sender', 'receiver')
        .order_by('created_at')[:200]
    )
    data = []
    for m in msgs:
        data.append({
            'id': m.id,
            'sender_id': m.sender_id,
            'content': m.content,
            'created_at': m.created_at.strftime('%Y-%m-%d %H:%M'),
            'mine': m.sender_id == me.id,
        })
    return JsonResponse({'code': 200, 'data': data, 'peer': _community_user_dict(other)})


@csrf_exempt
def community_api_messages_send(request):
    """POST 发送私信 {user_id, content}"""
    if request.method != 'POST':
        return JsonResponse({'code': 405, 'msg': '方法不允许'})
    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})
    try:
        body = json.loads(request.body.decode('utf-8') or '{}')
    except json.JSONDecodeError:
        body = {}
    try:
        tid = int(body.get('user_id') or request.POST.get('user_id'))
    except (TypeError, ValueError):
        return JsonResponse({'code': 400, 'msg': '缺少 user_id'})
    content = (body.get('content') or request.POST.get('content') or '').strip()
    if not content:
        return JsonResponse({'code': 400, 'msg': '内容不能为空'})
    if len(content) > 4000:
        return JsonResponse({'code': 400, 'msg': '内容过长'})
    try:
        me = User.objects.get(username=uname)
        other = User.objects.get(pk=tid)
    except User.DoesNotExist:
        return JsonResponse({'code': 404, 'msg': '用户不存在'})
    if me.id == other.id:
        return JsonResponse({'code': 400, 'msg': '不能给自己发私信'})
    pm = PrivateMessage.objects.create(sender=me, receiver=other, content=content)
    return JsonResponse({
        'code': 200,
        'message': {
            'id': pm.id,
            'sender_id': me.id,
            'content': pm.content,
            'created_at': pm.created_at.strftime('%Y-%m-%d %H:%M'),
            'mine': True,
        },
    })
