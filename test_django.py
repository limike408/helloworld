#!/usr/bin/env python
"""测试 Django 项目基本功能"""

import os
import sys

# 添加项目根目录到 Python 路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

# 设置 Django 环境变量
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

# 导入 Django 并初始化
try:
    import django
    django.setup()
    print("✅ Django 初始化成功")
except Exception as e:
    print(f"❌ Django 初始化失败: {e}")
    sys.exit(1)

# 测试数据库连接
try:
    from django.db import connection
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        result = cursor.fetchone()
        print("✅ 数据库连接成功")
except Exception as e:
    print(f"❌ 数据库连接失败: {e}")

# 测试模型导入
try:
    from myApp.models import User
    print("✅ 模型导入成功")
except Exception as e:
    print(f"❌ 模型导入失败: {e}")

# 测试 URL 配置
try:
    from django.urls import reverse
    # 测试首页 URL
    try:
        url = reverse('welcome')
        print(f"✅ URL 配置成功: {url}")
    except Exception as e:
        print(f"❌ URL 配置失败: {e}")
except Exception as e:
    print(f"❌ URL 导入失败: {e}")

print("\n📋 测试完成")
