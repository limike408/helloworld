# -*- coding: utf-8 -*-
"""
小说推荐算法模块
使用 scikit-learn 的余弦相似度进行协同过滤推荐
"""
import os
import sys

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from myApp.models import User, History
from utils.getPublicData import getnovelData


def get_user_ratings():
    """
    获取用户对小说的评分（基于收藏/点击次数）
    返回: {username: {novel_id: rating}}
    """
    try:
        # 从 MySQL 获取用户列表和收藏历史
        user_ratings = {}
        
        # 获取所有用户
        users = User.objects.all()
        # 获取所有收藏历史
        histories = History.objects.all()
        
        # 构建用户-小说评分字典
        for user in users:
            user_name = user.username
            user_id = user.id
            
            # 获取该用户的所有收藏
            user_histories = histories.filter(user_id=user_id)
            
            ratings = {}
            for history in user_histories:
                novel_id = history.novelId
                count = history.count  # 点击/收藏次数作为评分
                ratings[novel_id] = count
            
            if ratings:
                user_ratings[user_name] = ratings
        
        return user_ratings
    except Exception as e:
        print(f"获取用户评分失败: {e}")
        return {}


def user_col_filter(user_name, user_ratings, top_n=3):
    """
    基于用户的协同过滤推荐
    
    参数:
        user_name: 目标用户名
        user_ratings: 用户评分字典
        top_n: 推荐的相似用户数量
    
    返回:
        推荐的小说ID列表
    """
    try:
        if user_name not in user_ratings:
            print(f"用户 {user_name} 不在评分数据中")
            return []
        
        # 获取目标用户的评分
        target_user_ratings = user_ratings[user_name]
        
        if not target_user_ratings:
            print(f"用户 {user_name} 没有评分数据")
            return []
        
        # 获取所有小说ID（从CSV）
        novels = getnovelData()
        all_novel_ids = []
        for novel in novels:
            # 从 detailLink 提取 ID
            detail_link = novel.get('detailLink', '')
            if detail_link:
                parts = detail_link.split('/')
                if parts:
                    novel_id = parts[-1].replace('.html', '')
                    all_novel_ids.append(novel_id)
        
        # 构建用户-物品评分矩阵
        user_names = list(user_ratings.keys())
        
        # 创建评分矩阵
        rating_matrix = np.zeros((len(user_names), len(all_novel_ids)))
        
        for i, user in enumerate(user_names):
            for j, novel_id in enumerate(all_novel_ids):
                if novel_id in user_ratings[user]:
                    rating_matrix[i, j] = user_ratings[user][novel_id]
        
        # 计算用户相似度
        if user_name not in user_names:
            return []
        
        user_idx = user_names.index(user_name)
        target_user_vector = rating_matrix[user_idx].reshape(1, -1)
        
        # 计算与所有用户的相似度
        similarities = cosine_similarity(target_user_vector, rating_matrix)[0]
        
        # 排除自己，找到最相似的用户
        similarity_scores = []
        for i, sim in enumerate(similarities):
            if i != user_idx:
                similarity_scores.append((user_names[i], sim))
        
        # 按相似度排序
        similarity_scores.sort(key=lambda x: x[1], reverse=True)
        
        # 获取推荐的小说
        recommended_items = set()
        for similar_user, score in similarity_scores[:top_n]:
            recommended_items.update(user_ratings[similar_user].keys())
        
        # 过滤掉目标用户已评分的小说
        final_recommendations = [
            item for item in recommended_items 
            if item not in target_user_ratings
        ]
        
        print(f"为用户 {user_name} 推荐了 {len(final_recommendations)} 本小说")
        return final_recommendations
        
    except Exception as e:
        print(f"协同过滤推荐失败: {e}")
        import traceback
        traceback.print_exc()
        return []


def get_recommendations_for_user(user_name, top_n=3):
    """
    获取用户推荐的小说详情
    
    返回: 推荐的小说列表（包含详细信息）
    """
    try:
        user_ratings = get_user_ratings()
        recommended_ids = user_col_filter(user_name, user_ratings, top_n)
        
        if not recommended_ids:
            return []
        
        # 获取小说详情
        novels = getnovelData()
        recommended_novels = []
        
        for novel in novels:
            detail_link = novel.get('detailLink', '')
            if detail_link:
                parts = detail_link.split('/')
                if parts:
                    novel_id = parts[-1].replace('.html', '')
                    if novel_id in recommended_ids:
                        recommended_novels.append(novel)
        
        return recommended_novels
        
    except Exception as e:
        print(f"获取推荐详情失败: {e}")
        return []


if __name__ == "__main__":
    # 测试
    print("获取用户评分...")
    user_ratings = get_user_ratings()
    print(f"共有 {len(user_ratings)} 个用户有评分数据")
    
    if user_ratings:
        # 测试第一个用户的推荐
        test_user = list(user_ratings.keys())[0]
        print(f"\n测试用户: {test_user}")
        recommendations = user_col_filter(test_user, user_ratings, top_n=3)
        print(f"推荐结果: {recommendations}")
