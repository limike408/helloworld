import pandas as pd
from pyhive import hive


def connect_hive_fixed():
    """修正后的Hive连接函数"""
    try:
        print("尝试连接Hive...")

        # 移除timeout参数
        conn = hive.Connection(
            host='192.168.88.131',
            port=10000,
            username='hadoop',
            auth='NOSASL'  # 也可以尝试去掉这个参数
        )

        # 或者使用更简化的版本
        # conn = hive.Connection('192.168.88.131', port=10000, username='hadoop')

        cursor = conn.cursor()

        # 测试连接
        cursor.execute('SHOW DATABASES')
        databases = cursor.fetchall()

        print(f"✅ Hive连接成功！发现 {len(databases)} 个数据库")
        print("数据库列表:")
        for db in databases:
            print(f"  - {db[0]}")

        return conn

    except Exception as e:
        print(f"❌ Hive连接失败: {type(e).__name__}: {e}")
        return None


# 测试连接
hive_conn = connect_hive_fixed()
