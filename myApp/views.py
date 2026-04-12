from django.shortcuts import render,redirect
from django.http import HttpResponseRedirect
from django.contrib import messages
from myApp.models import *
from utils.getChartData import *
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
import json
# Create your views here.
from utils.getPublicData import *
from utils.getPublicData import predictTrendingWords, getWordCloudData, getWordCloudTrend
from utils.recommendation import get_recommendations_for_user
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
    return render(request, 'collectData.html', {
        'userInfo': userInfo,
        'collectList': collectList,
        'books_json': books_json,
    })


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
    uanme = request.session.get('username')
    userInfo = User.objects.get(username=uanme)
    
    # 保存收藏到数据库
    try:
        # 检查是否已存在收藏记录
        existing = History.objects.filter(user=userInfo, novelId=novelId).first()
        if existing:
            existing.count += 1
            existing.save()
        else:
            History.objects.create(user=userInfo, novelId=novelId, count=1)
        print(f"收藏成功: 用户 {uanme}, 小说ID {novelId}")
    except Exception as e:
        print(f"收藏失败: {e}")
    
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
    df['word_bin'] = pd.cut(df['wordNum'], bins=bins, labels=labels)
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
    return redirect('login')
    return render(request, 'lead.html', {})

def welcome(request):
    """欢迎页面 - 登录后的炫酷介绍页"""
    uname = request.session.get('username')
    if not uname:
        return redirect('login')
    
    # 获取统计数据
    try:
        articles = list(getAllArticles())
        total_novels = len(articles)
        total_authors = len(set(a.author for a in articles))
        total_reads = sum(a.allRead for a in articles if a.allRead)
        total_flowers = sum(a.allFlower for a in articles if a.allFlower)
    except:
        total_novels = total_authors = total_reads = total_flowers = 0
    
    return render(request, 'welcome.html', {
        'total_novels': total_novels,
        'total_authors': total_authors,
        'total_reads': total_reads,
        'total_flowers': total_flowers,
    })

def lead(request):
    """导航中心页面 - 转盤式导航"""
    uname = request.session.get('username')
    if not uname:
        return redirect('login')

    return render(request, 'lead.html', {})

def firstPage(request):
    """图表展示首页 - 第一板块"""
    uname = request.session.get('username')
    if not uname:
        return redirect('login')
    try:
        novelDataList = getnovelData()
        novels_json = json.dumps(novelDataList, ensure_ascii=False, default=str)
    except Exception as e:
        print("firstPage 数据加载异常:", e)
        novelDataList = []
        novels_json = '[]'

    # 词云数据（按类型筛选）
    try:
        selected_type = request.GET.get('type', 'all')
        word_cloud_data = getWordCloudData(novel_type=selected_type, top_n=120)
        word_cloud_json = json.dumps(word_cloud_data, ensure_ascii=False)
    except Exception as e:
        print("词云数据加载异常:", e)
        word_cloud_data = []
        word_cloud_json = '[]'

    # 趋势预测数据
    try:
        trend_data = getWordCloudTrend(top_n=60)
        trend_json = json.dumps(trend_data, ensure_ascii=False)
    except Exception as e:
        print("趋势预测数据加载异常:", e)
        trend_data = []
        trend_json = '[]'

    # 所有类型列表（用于下拉筛选）
    try:
        novel_types = list(set([n.get('type', '') for n in novelDataList if n.get('type')]))
    except:
        novel_types = []

    # 分类专用数据（用于分类筛选后替换图表）
    # 优化：只预加载 'all' 和前5个类型的数据，其他类型在需要时动态计算
    from utils.getPublicData import getTypeMonthTicketDist, getTypeAuthorDaysDist, getTypeMonthTicketRange, getTypeAuthorDaysRange
    type_chart_data = {}
    all_types_for_chart = ['all'] + novel_types[:5]  # 只预加载前5个类型
    for t in all_types_for_chart:
        type_chart_data[t] = {
            'readDist':        getTypeReadingDistribution(t),
            'wordDist':        getTypeWordCountDistribution(t),
            'scoreDist':       getTypeScoreDistribution(t),
            'topAuthors':      getTypeTopAuthors(t, metric='allRead', top_n=5),
            'topNovels':       getTypeTopNovels(t, metric='allRead', top_n=5),
            'monthTicketTop':  getTypeMonthTicketDist(t, top_n=10),
            'authorDaysTop':   getTypeAuthorDaysDist(t, top_n=10),
            'monthTicketRange': getTypeMonthTicketRange(t),
            'authorDaysRange':  getTypeAuthorDaysRange(t),
        }
    type_chart_json = json.dumps(type_chart_data, ensure_ascii=False, default=str)

    return render(request, 'firstPage.html', {
        'novels_json': novels_json,
        'word_cloud_json': word_cloud_json,
        'trend_json': trend_json,
        'novel_types': novel_types,
        'type_chart_json': type_chart_json,
    })
    return render(request, 'lead.html', {})


def secondPage(request):
    """检索专用页 - 第二板块"""
    uname = request.session.get('username')
    if not uname:
        return redirect('login')
    try:
        novelDataList = getnovelData()
        novels_json = json.dumps(novelDataList, ensure_ascii=False, default=str)
    except Exception as e:
        print("secondPage 数据加载异常:", e)
        novelDataList = []
        novels_json = '[]'
    
    # 获取用户收藏数据
    collect_json = '[]'
    try:
        userInfo = User.objects.get(username=uname)
        raw = getUserHistory(userInfo)
        collectList = []
        for book in raw:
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
        collect_json = json.dumps(collectList, ensure_ascii=False)
    except Exception as e:
        print("获取收藏数据异常:", e)
    
    return render(request, 'secondPage.html', {
        'novels_json': novels_json,
        'collect_json': collect_json,
        'username': uname,
    })

def thirdPage(request):
    """网文燃纪·大神星图三级视界"""
    uname = request.session.get('username')
    if not uname:
        return redirect('login')
    return render(request, 'thirdPage.html', {
        'username': uname,
    })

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
            'register_time': user.createTime.strftime('%Y-%m-%d') if user.createTime else '2024-01-01'
        }
    except:
        user_data = {'username': uname, 'email': '', 'nickname': uname, 'register_time': '2024-01-01'}
    
    # 获取浏览记录（使用 History 模型）
    try:
        user_obj = User.objects.get(username=uname)
        history_records = History.objects.filter(user=user_obj).order_by('-id')[:20]
        history = []
        from utils.getPublicData import getnovelData
        novels = getnovelData()

        for h in history_records:
            # 尝试多种匹配策略
            novel_info = None
            nid = h.novelId
            for n in novels:
                link = str(n.get('detailLink', ''))
                if (link == nid or
                    link.endswith('/' + nid) or
                    (nid.isdigit() and link.endswith('/' + nid))):
                    novel_info = n
                    break

            history.append({
                'id': h.novelId,
                'title': novel_info.get('title', '未知小说') if novel_info else '未知小说',
                'author': novel_info.get('author', '未知') if novel_info else '未知',
                'browseTime': '最近'
            })
    except Exception as e:
        print(f"获取浏览记录失败: {e}")
        history = []
    
    # 收藏记录
    try:
        from myApp.models import Collection
        collection_records = Collection.objects.filter(user=user_obj).order_by('-collectTime')[:20]
        collections = []
        for c in collection_records:
            collections.append({
                'id': c.novelId,
                'title': c.title or '未知小说',
                'author': c.author or '未知',
                'cover': c.cover or '',
                'collectTime': c.collectTime.strftime('%Y-%m-%d') if c.collectTime else '最近'
            })
    except Exception as e:
        print(f"获取收藏记录失败: {e}")
        collections = []
    
    return render(request, 'fourthPage.html', {
        'username': uname,
        'user_data_json': json.dumps(user_data, ensure_ascii=False),
        'collections_json': json.dumps(collections, ensure_ascii=False),
        'browse_history_json': json.dumps(history, ensure_ascii=False),
    })


# ==================== 个人中心 API 接口 ====================

def updateProfile(request):
    """更新用户个人资料"""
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
            # 匹配策略：完整URL | URL末尾 | 纯数字ID
            if (link == novel_id or
                link.endswith('/' + novel_id) or
                link.endswith(novel_id) and '/' not in novel_id):
                novel_info = n
                break

        title = novel_info.get('title', '未知小说') if novel_info else '未知小说'
        author = novel_info.get('author', '') if novel_info else ''
        cover = novel_info.get('cover', '') if novel_info else ''

        # 去重：如果已收藏则直接返回成功
        from myApp.models import Collection
        obj, created = Collection.objects.get_or_create(
            user=user,
            novelId=novel_id,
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
            }
        except UserProfile.DoesNotExist:
            user_profile = {
                'gender': '保密', 'age': '18-25',
                'personality': [], 'hobby': '',
                'favoriteTypes': [], 'writing': '', 'authors': []
            }

        # 2. 浏览历史（从 History 表）
        from utils.getPublicData import getnovelData
        novels = getnovelData()

        history_records = History.objects.filter(user=user).order_by('-id')[:20]
        user_history = []
        for h in history_records:
            nid = h.novelId
            novel_info = None
            for n in novels:
                link = str(n.get('detailLink', ''))
                if link == nid or link.endswith('/' + nid):
                    novel_info = n
                    break
            user_history.append({
                'title': novel_info.get('title', '未知小说') if novel_info else '未知小说',
                'type': novel_info.get('type', '') if novel_info else '',
            })

        # 3. 收藏记录（从 Collection 表）
        collection_records = Collection.objects.filter(user=user).order_by('-collectTime')[:20]
        user_collect = []
        for c in collection_records:
            nid = c.novelId
            novel_info = None
            for n in novels:
                link = str(n.get('detailLink', ''))
                if link == nid or link.endswith('/' + nid):
                    novel_info = n
                    break
            user_collect.append({
                'title': novel_info.get('title', c.title) if novel_info else c.title or '未知小说',
                'type': novel_info.get('type', '') if novel_info else '',
                'author': novel_info.get('author', c.author) if novel_info else c.author or '',
            })

        # 4. 真实小说数据库（从 CSV 取 30 条用于前端展示）
        # 只取有真实标题的数据，避免乱码
        real_novels = []
        for n in novels:
            title = str(n.get('title', ''))
            # 过滤掉乱码标题（标题中含 ? 或非中文乱码字符过多）
            if title and len(title) > 3 and not title.startswith('?'):
                real_novels.append({
                    'title': title,
                    'type': str(n.get('type', '')),
                    'allRead': int(n.get('allRead', 0)),
                    'rate': float(n.get('rate', 0)),
                    'tags': str(n.get('简介') or '')[:30].split('，')[:3] if n.get('简介') else []
                })
            if len(real_novels) >= 30:
                break

        return render(request, 'fifthPage.html', {
            'username': uname,
            'user_profile_json': json.dumps(user_profile, ensure_ascii=False),
            'user_history_json': json.dumps(user_history, ensure_ascii=False),
            'user_collect_json': json.dumps(user_collect, ensure_ascii=False),
            'real_novels_json': json.dumps(real_novels, ensure_ascii=False),
        })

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
from django.http import JsonResponse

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
    """获取用户浏览历史（从History表中获取，按count和时间排序）"""
    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})
    
    try:
        userInfo = User.objects.get(username=uname)
        histories = History.objects.filter(user=userInfo).order_by('-id')[:20]
        
        # 从CSV中获取小说详情
        novelData = getnovelData()
        data = []
        for h in histories:
            # 查找对应的小说信息
            novel = None
            for n in novelData:
                if n.get('detailLink') == h.novelId or str(n.get('detailLink', '')).endswith(h.novelId):
                    novel = n
                    break
            
            if novel:
                data.append({
                    'title': novel.get('title', ''),
                    'author': novel.get('author', ''),
                    'type': novel.get('type', ''),
                    'cover': novel.get('cover', ''),
                    'rate': novel.get('rate', 0),
                    'allRead': novel.get('allRead', 0),
                    'detailLink': novel.get('detailLink', ''),
                    'count': h.count,
                    'intro': (novel.get('简介') or '')[:100]
                })
        
        return JsonResponse({'code': 200, 'data': data})
    except Exception as e:
        return JsonResponse({'code': 500, 'msg': str(e)})

# ==================== 作者详情页 ====================
def authorDetail(request):
    """作者详情页"""
    uname = request.session.get('username')
    author_name = request.GET.get('author', '')
    novelsData = getnovelData()
    novels_json = json.dumps(novelsData, ensure_ascii=False)
    
    # 获取作者头像（从该作者的第一本书中获取）
    author_img = ''
    if author_name:
        for novel in novelsData:
            if novel.get('author') == author_name:
                author_img = novel.get('authorImg', '')
                break
    
    return render(request, 'authorDetail.html', {
        'username': uname,
        'novels_json': novels_json,
        'author_img': author_img
    })

# ==================== AI 智能助手 ====================
def getUserDataForAI(request):
    """获取用户数据用于AI分析"""
    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '未登录'})
    
    try:
        user = User.objects.get(username=uname)
        
        # 获取浏览历史
        from utils.getPublicData import getnovelData
        all_novels = {str(n['id']): n for n in getnovelData()}
        
        history_records = History.objects.filter(user=user).order_by('-id')[:50]
        history = []
        for h in history_records:
            novel = all_novels.get(str(h.novelId), {})
            if novel:
                history.append({
                    'id': h.novelId,
                    'title': novel.get('title', '未知'),
                    'type': novel.get('type', '未知'),
                    'author': novel.get('author', '未知'),
                    'allRead': novel.get('allRead', 0)
                })
        
        # 收藏记录（扩展 History 模型支持收藏标记）
        collections = history[:10]  # 暂时使用最近的浏览记录作为收藏
        
        return JsonResponse({'code': 200, 'collections': collections, 'history': history})
    except Exception as e:
        return JsonResponse({'code': 500, 'msg': str(e)})

def aiChat(request):
    """AI 聊天接口"""
    import random
    import re
    
    uname = request.session.get('username')
    if not uname:
        return JsonResponse({'code': 401, 'msg': '请先登录'})
    
    try:
        data = json.loads(request.body)
        message = data.get('message', '')
        collections = data.get('collections', [])
        history = data.get('history', [])
        
        # 简单的问题分类和回答生成
        message_lower = message.lower()
        
        # 分析用户阅读偏好
        if any(kw in message for kw in ['阅读偏好', '看什么', '类型', '题材', '喜欢']):
            if history:
                type_counts = {}
                for h in history[:20]:
                    t = h.get('type', '未知')
                    type_counts[t] = type_counts.get(t, 0) + 1
                favorite_type = max(type_counts, key=type_counts.get) if type_counts else '玄幻'
                
                response = f"""根据你的浏览记录分析：

📊 **阅读偏好**
- 你最喜欢的类型是：**{favorite_type}**
- 最近浏览了 {len(history[:10])} 本小说

💡 **建议**
- 继续探索 {favorite_type} 类的精品之作
- 也可以尝试同作者的其它作品
- 关注该类型的新书榜单"""

                return JsonResponse({'code': 200, 'response': response})
            else:
                return JsonResponse({'code': 200, 'response': '你还没有浏览记录，无法分析阅读偏好。建议先浏览一些小说，我会记住你的偏好！'})
        
        # 推荐小说
        elif any(kw in message for kw in ['推荐', '找', '好看', '书荒']):
            if collections:
                # 根据收藏推荐类似
                types = [c.get('type') for c in collections[:5] if c.get('type')]
                favorite_type = max(set(types), key=types.count) if types else '玄幻'
            elif history:
                types = [h.get('type') for h in history[:10] if h.get('type')]
                favorite_type = max(set(types), key=types.count) if types else '玄幻'
            else:
                favorite_type = '玄幻'
            
            # 获取该类型的热门小说
            from utils.getPublicData import getnovelData
            all_novels = getnovelData()
            type_novels = [n for n in all_novels if favorite_type in n.get('type', '')][:5]
            
            if type_novels:
                novel_list = '\n'.join([f"  • **{n.get('title', '未知')}** - {n.get('author', '未知')} (阅读:{n.get('allRead', 0)//10000}万)" for n in type_novels[:5]])
                response = f"""🎯 **为你推荐 {favorite_type} 类小说**

{novel_list}

这些是目前平台上最受欢迎的{favorite_type}小说，快去看看吧！"""
            else:
                response = f'抱歉，暂未找到合适的{favorite_type}类小说推荐。'
            
            return JsonResponse({'code': 200, 'response': response})
        
        # 流行趋势
        elif any(kw in message for kw in ['流行', '热门', '趋势', '最火', '排行榜']):
            from utils.getPublicData import getnovelData
            all_novels = getnovelData()
            
            # 统计各类型数量
            type_counts = {}
            for n in all_novels:
                t = n.get('type', '未知')
                type_counts[t] = type_counts.get(t, 0) + 1
            
            top_types = sorted(type_counts.items(), key=lambda x: x[1], reverse=True)[:5]
            trend_list = '\n'.join([f"  {i+1}. **{t[0]}** ({t[1]}本)" for i, t in enumerate(top_types)])
            
            response = f"""📈 **当前网文流行趋势**

{trend_list}

💡 **分析**
- 玄幻类依然是最热门的题材
- 都市、神豪文也非常受欢迎
- 同人综漫在年轻读者中很流行"""

            return JsonResponse({'code': 200, 'response': response})
        
        # 帮助信息
        elif any(kw in message for kw in ['帮助', '能做什么', '功能']):
            response = """🤖 **我可以帮你：**

• 📊 **分析阅读偏好** - 根据你的浏览记录分析你喜欢的类型
• 📖 **推荐小说** - 根据你的口味推荐好看的小说  
• 📈 **流行趋势** - 告诉你现在最火的网文题材是什么
• 🔍 **搜索小说** - 帮你找特定类型或作者的小说
• 💡 **书荒解答** - 书荒时给你推荐粮草

随便问我吧！"""
            return JsonResponse({'code': 200, 'response': response})
        
        # 默认回复
        else:
            # 尝试提取关键词搜索
            from utils.getPublicData import getnovelData
            all_novels = getnovelData()
            
            # 简单关键词匹配
            keywords = re.findall(r'[\u4e00-\u9fa5]+', message)
            matched_novels = []
            for n in all_novels:
                for kw in keywords:
                    if kw in n.get('title', '') or kw in n.get('author', ''):
                        matched_novels.append(n)
                        break
            
            if matched_novels:
                results = matched_novels[:5]
                novel_list = '\n'.join([f"  • **{r.get('title', '未知')}** - {r.get('author', '未知')}" for r in results])
                response = f"""🔍 **搜索结果：**

{novel_list}

共找到 {len(matched_novels)} 本相关小说"""
            else:
                responses = [
                    "我不太明白你的意思 😅 可以试试这样问我：",
                    "让我想想... 可以问我这些问题：",
                    "我需要更具体一点的信息 📝",
                ]
                response = random.choice(responses) + """

💡 **你可以这样问我：**
• "根据我的收藏，推荐几本类似的小说"
• "我最近在看什么类型的小说？"
• "现在最流行的网文题材是什么？"
• "帮我找一本好看的玄幻小说"
• "我现在书荒了，有什么推荐吗？"

或者直接告诉我你想看什么类型的小说！"""
            
            return JsonResponse({'code': 200, 'response': response})
    
    except Exception as e:
        print(f"AI Chat Error: {e}")
        return JsonResponse({'code': 500, 'msg': '服务暂不可用'})
