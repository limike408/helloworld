import numpy as np
from sklearn.metrics.pairwise import *
import os
from utils.queryhive import *
from utils.query import *
def getUser_ratings():

    """
    获取用户评分数据的函数
    该函数从数据库中查询用户信息和历史记录，构建用户对小说的评分字典
    返回一个嵌套字典，外层键是用户名，内层键是小说ID，值为历史阅读次数（作为评分）

    Returns:
        dict: 用户评分字典，格式为 {userName: {novelId: rating}}
    """
    user_ratings={}  # 初始化用户评分字典
    # 从数据库查询所有用户信息
    userList= list(querys("select * from user",[],"select"))
    # 从数据库查询所有历史记录
    historyList=list(querys("select * from history",[],"select"))
    # 遍历每个用户
    for user in userList:
        userId=user[0]  # 获取用户ID
        userName=user[1]  # 获取用户名
        # 遍历历史记录
        for history in historyList:
            novelId=history[1]  # 获取小说ID
            try:

                # 查询特定用户对特定小说的历史记录是否存在
                existHistory=querys("select id from history where userId=%s and user_id=%s",[novelId,userId],"select")[0][0]
                # 从Hive表中查询小说ID（确保小说存在）
                novelIdZ=queryhives("select id from noveldata where id=%s",[novelId],"select")[0][0]
                # 获取历史阅读次数（作为评分）
                historyCount=history[3]
                # 如果用户不在评分字典中，则添加用户和对应的评分
                if user_ratings.get(userName,-1)==-1:
                    user_ratings[userName]={novelIdZ:historyCount}
                else:
                    # 如果用户已存在，则添加或更新小说评分
                    user_ratings[userName][novelIdZ]=historyCount
            except:
                # 如果查询过程中出现异常，跳过当前记录
                continue
    return user_ratings  # 返回构建好的用户评分字典

def user_col_filter(user_name,user_ratings,top_n=3):
    #获取用户数据
    target_user_ratings=user_ratings[user_name]
    #相似度得分
    user_similarity_scores={}
    #目标用户转为numpy
    target_user_ratings_list=np.array([
    ratings for _,ratings in target_user_ratings.items()
        ])
    #计算相似度得分
    for user,ratings in user_ratings.items():
        if user==user_name:
            continue
            #其他用户
        user_ratings_list=np.array([ratings.get(item,0) for item in target_user_ratings])
        similarity_score=cosine_similarity([user_ratings_list,target_user_ratings_list])[0][0]
        user_similarity_scores[user]=similarity_score


    sorted_similarity_user=sorted(user_similarity_scores.items(),key=lambda x:x[1],reverse=True)
    recommend_items=set()

    for similarity_user,_ in sorted_similarity_user[:top_n]:
        recommend_items.update(user_ratings[similarity_user].keys())
    #过滤

    recommend_items=[item for item in recommend_items if item not in target_user_ratings]
    print(recommend_items)
    return


if __name__=="__main__":
    user_ratings=getUser_ratings()
    print(user_ratings)


