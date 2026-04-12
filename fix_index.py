# -*- coding: utf-8 -*-
import os

with open(r'E:\DjangoProjects\helloworld\helloworld\myApp\views.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Step 1: Add import
old1 = 'from utils.getPublicData import *\n\ndef index(request):'
new1 = 'from utils.getPublicData import *\nfrom utils.recommendation import get_recommendations_for_user\n\ndef index(request):'
if old1 in content:
    content = content.replace(old1, new1)
    print('Step 1: Add import - OK')
else:
    print('Step 1: Not found')

# Step 2: Add recommendedNovels variable
old2 = '''    TopRewardList = []
    
    try:'''
new2 = '''    TopRewardList = []
    # 初始化推荐列表
    recommendedNovels = []
    
    try:'''
if old2 in content:
    content = content.replace(old2, new2)
    print('Step 2: Add variable - OK')
else:
    print('Step 2: Not found')

# Step 3: Add recommendation logic
old3 = '''        print("maxAuthor:", maxAuthor)
    except Exception as e:
        print("数据加载异常:", e)'''
new3 = '''        # 获取推荐算法结果
        try:
            recommendedNovels = get_recommendations_for_user(uanme, top_n=5)
            print(f"推荐小说数量: {len(recommendedNovels)}")
        except Exception as e:
            print(f"推荐算法失败: {e}")
            recommendedNovels = []
        
    except Exception as e:
        print("数据加载异常:", e)'''
if old3 in content:
    content = content.replace(old3, new3)
    print('Step 3: Add logic - OK')
else:
    print('Step 3: Not found')

# Step 4: Add to render context
old4 = '''        "pieXdata": pieXdata,
        "TopRewardList": TopRewardList
    })'''
new4 = '''        "pieXdata": pieXdata,
        "TopRewardList": TopRewardList,
        "recommendedNovels": recommendedNovels
    })'''
if old4 in content:
    content = content.replace(old4, new4)
    print('Step 4: Add to context - OK')
else:
    print('Step 4: Not found')

with open(r'E:\DjangoProjects\helloworld\helloworld\myApp\views.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('\nAll changes applied!')