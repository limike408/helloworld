# -*- coding: utf-8 -*-
import os
import pandas as pd
import traceback
from myApp.models import *
from utils.getPublicData import *
# 缓存数据
_novelData = None

def _load_data():
    """加载 CSV 数据"""
    global _novelData
    if _novelData is None:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        csv_path = os.path.join(base_dir, 'novelData.csv')
        _novelData = pd.read_csv(csv_path, encoding='utf-8')
    return _novelData

def getIndexData():
    try:
        df = _load_data()
        # 获取阅读量Top10
        top_read = df.nlargest(10, 'allRead')
        maxNovel = str(top_read.iloc[0]['title']) if len(top_read) > 0 else ""
        
        # 最大阅读量、鲜花数、赞赏
        maxReadNum = int(df['allRead'].max()) if len(df) > 0 else 0
        maxFlowNum = int(df['allFlower'].max()) if 'allFlower' in df.columns and len(df) > 0 else 0
        maxRewardNum = int(df['reward'].max()) if 'reward' in df.columns and len(df) > 0 else 0
        
        # 赞赏最多的作者
        top_reward = df.nlargest(10, 'reward')
        maxAuthor = str(top_reward.iloc[0]['author']) if len(top_reward) > 0 else ""
        
        return maxNovel, maxReadNum, maxFlowNum, maxRewardNum, maxAuthor
    except Exception as e:
        print(f"getIndexData 错误: {e}")
        traceback.print_exc()
        return "", 0, 0, 0, ""

def getIndexLineChart():
    try:
        df = _load_data()
        top_reward = df.nlargest(10, 'reward')
        
        xLineData1 = [str(x) for x in top_reward['author'].tolist()]
        yLineData1 = [float(x)/10000 for x in top_reward['reward'].tolist()]
        yLineData2 = [int(x)/10000 for x in top_reward['authorWords'].tolist()] if 'authorWords' in df.columns else []
        
        return xLineData1, yLineData1, yLineData2
    except Exception as e:
        print(f"getIndexLineChart 错误: {e}")
        traceback.print_exc()
        return [], [], []

def getIndexFuneChart():
    try:
        df = _load_data()
        top_mticket = df.nlargest(10, 'monthTicket')
        FunnelData = []
        for _, row in top_mticket.iterrows():
            FunnelData.append({
                "name": str(row['title']),
                "value": int(row['monthTicket']),
                "reaVal": int(row['monthTicket'])
            })
        return FunnelData[:5]
    except Exception as e:
        print(f"getIndexFuneChart 错误: {e}")
        traceback.print_exc()
        return []

def getIndexPieChart():
    try:
        df = _load_data()
        if 'type' in df.columns and 'allRead' in df.columns:
            type_avg = df.groupby('type')['allRead'].mean().reset_index()
            type_avg = type_avg.sort_values('allRead', ascending=False)
            PieData = []
            pieXdata = []
            for _, row in type_avg.iterrows():
                PieData.append({
                    "name": str(row['type']),
                    "value": round(float(row['allRead']), 1)
                })
                pieXdata.append(str(row['type']))
            return PieData, pieXdata
        return [], []
    except Exception as e:
        print(f"getIndexPieChart 错误: {e}")
        traceback.print_exc()
        return [], []

def getBarLineData():
    try:
        df = _load_data()
        top_read = df.nlargest(10, 'allRead')
        
        xData1 = [str(x) for x in top_read['title'].tolist()]
        yData1 = [int(x) for x in top_read['allRead'].tolist()]
        yData2_raw = [int(x) for x in top_read['allFlower'].tolist()] if 'allFlower' in df.columns else []
        
        yData2 = []
        for i in range(len(yData1)):
            if yData1[i] > 0:
                pct = round((yData2_raw[i] / yData1[i]) * 100, 1)
            else:
                pct = 0
            yData2.append(pct)
        
        return xData1, yData1, yData2
    except Exception as e:
        print(f"getBarLineData 错误: {e}")
        traceback.print_exc()
        return [], [], []

def getTopReward():
    """总赞赏Top10 - 返回作者列表数据"""
    try:
        df = _load_data()
        # 获取赞赏最多的作者，包含更多信息
        result = df.nlargest(10, 'reward')[['authorImg', 'author', 'authorWork', 'authorWords', 'authorDays', 'reward']]
        return result.values.tolist()
    except Exception as e:
        print(f"getTopReward 错误: {e}")
        traceback.print_exc()
        return []



def changePwd(userInfo,passwordInfo):
    oldPwd=passwordInfo["oldPwd"]
    newPwd = passwordInfo["newPwd"]
    ckdPwd = passwordInfo["ckdPwd"]
    user=User.objects.get(username=userInfo.username)
    if oldPwd!=user.password:return "原密码错误"
    if newPwd!=ckdPwd:return "请再次确认您的密码"
    user.password=newPwd
    user.save()

def addHistoryData(userInfo,novelId):
    hisData=History.objects.filter(user=userInfo,novelId=novelId)
    if len(hisData):
        hisData[0].count+=1
        hisData[0].save()
    else:
        History.objects.create(user=userInfo,novelId=novelId)


def getUserHistory(userInfo):
    """获取用户收藏的小说数据"""
    try:
        # 获取用户的收藏记录
        dataList = History.objects.filter(user=userInfo).order_by("-count")

        if not dataList.exists():
            print("DEBUG: 没有收藏记录")
            return []

        novelIdList = [i.novelId for i in dataList]
        print(f"DEBUG: 用户 {userInfo.username} 的 History novelIds = {novelIdList}")

        # 从CSV中获取对应的小说数据
        from utils.getPublicData import getnovelData
        all_novels = getnovelData()
        print(f"DEBUG: CSV 中共 {len(all_novels)} 本小说")

        result = []
        matched_ids = []
        for novel in all_novels:
            detail_link = novel.get('detailLink', '')
            for novel_id in novelIdList:
                if str(novel_id) in str(detail_link):
                    result.append(novel)
                    matched_ids.append(novel_id)
                    print(f"DEBUG: 匹配成功 novelId={novel_id} -> {novel.get('title','')}")
                    break

        unmatched = set(novelIdList) - set(matched_ids)
        if unmatched:
            print(f"DEBUG: {len(unmatched)} 本小说未匹配到 CSV（可能未爬取或已下架）: {unmatched}")

        return result
    except Exception as e:
        print(f"getUserHistory error: {e}")
        import traceback
        traceback.print_exc()
        return []

def getTypeChartData():
    try:
        novelTypeMRFList = getnovelTypeMRF()
        novelMaxShareList = getnovelMaxshare()
        novelTypeList = getnovelType()
        
        # 折线图 - 各类型最大阅读和鲜花 (type, title, author, allRead, allFlower)
        xLine1 = [str(x[0]) for x in novelTypeMRFList]  # 类型
        yLine1 = [float(x[3]) for x in novelTypeMRFList]  # 最大阅读量
        yLine2 = [float(x[4]) for x in novelTypeMRFList]  # 鲜花数
        
        # 柱状图 - 各类型最大分享 (type, title, author, shareNum)
        xBar1 = [str(x[0]) + ":" + str(x[1]) for x in novelMaxShareList]
        yBar1 = [float(x[3]) for x in novelMaxShareList]
        
        # 饼图 - 各类型小说数量 (type, count)
        pieData1 = [{"name": str(i[0]), "value": int(i[1])} for i in novelTypeList]
        
        print("折线图:", xLine1[:2], yLine1[:2])
        print("柱状图:", xBar1[:2], yBar1[:2])
        print("饼图:", pieData1[:2])
        
        return xLine1, yLine1, yLine2, xBar1, yBar1, pieData1
    except Exception as e:
        print(f"getTypeChartData error: {e}")
        import traceback
        traceback.print_exc()
        return [], [], [], [], [], []


def getNovelInfo(defaultType):
    """获取指定类型的小说阅读区间和字数区间数据"""
    try:
        from utils.getPublicData import getnovelReadRangeByType, getnovelWordNumRangeByType
        
        novelReadRangeList = getnovelReadRangeByType(defaultType)
        novelWordNumRangeList = getnovelWordNumRangeByType(defaultType)
        
        xData1 = []
        yData1 = []
        xData2 = []
        yData2 = []
        
        # 阅读区间分布
        for i in novelReadRangeList:
            xData1.append(str(i[0]))  # 区间名称
            yData1.append(int(i[1]))  # 数量
        
        # 字数区间分布
        for i in novelWordNumRangeList:
            xData2.append(str(i[0]))  # 区间名称
            yData2.append(int(i[1]))  # 数量
        
        print(f"类型 {defaultType} - 阅读区间: {xData1}, {yData1}")
        print(f"类型 {defaultType} - 字数区间: {xData2}, {yData2}")
        
        return xData1, yData1, xData2, yData2
    except Exception as e:
        print(f"getNovelInfo error: {e}")
        import traceback
        traceback.print_exc()
        return [], [], [], []