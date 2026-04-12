import pymysql
from pyhive import hive
import pandas as pd
import os
from datetime import datetime
from hdfs import InsecureClient


def sync_mysql_to_hive():
    """同步MySQL数据到Hive"""

    print("1. 从MySQL读取数据...")
    try:
        # 连接MySQL
        mysql_conn = pymysql.connect(
            host='localhost',
            user='root',
            password='Root@123',
            database='novelData',
            charset='utf8mb4'
        )

        # 读取数据
        df = pd.read_sql("SELECT * FROM noveldata", mysql_conn)
        print(f"读取到 {len(df)} 条数据")

        # 保存为CSV
        csv_file = 'noveldata_temp.csv'
        df.to_csv(csv_file, index=False, encoding='utf-8')
        print(f"保存到: {csv_file}")

        mysql_conn.close()

    except Exception as e:
        print(f"MySQL错误: {e}")
        return

    print("\n2. 上传到HDFS...")
    try:
        # 使用Python HDFS客户端
        hdfs_client = InsecureClient('http://192.168.88.131:9870', user='hadoop')

        # 上传文件
        hdfs_path = '/user/hadoop/noveldata_temp.csv'
        hdfs_client.upload(hdfs_path, csv_file, overwrite=True)
        print(f"上传成功: {hdfs_path}")

    except Exception as e:
        print(f"HDFS上传失败: {e}")
        print("尝试直接使用Hive加载本地文件...")
        # 如果HDFS上传失败，尝试直接使用本地文件
        hdfs_path = f'file://{os.path.abspath(csv_file)}'

    print("\n3. 加载到Hive...")
    try:
        # 连接Hive
        hive_conn = hive.Connection(
            host='192.168.88.131',
            port=10000,
            username='hadoop',
            auth='NOSASL'
        )
        hive_cursor = hive_conn.cursor()

        # 使用noveldata数据库
        hive_cursor.execute("USE noveldata")

        # 清空表
        #hive_cursor.execute("TRUNCATE TABLE noveldata")
        #print("已清空Hive表")

        # 加载数据
        load_sql = f"""
        LOAD DATA INPATH '{hdfs_path}' 
        OVERWRITE INTO TABLE noveldata
        """
        hive_cursor.execute(load_sql)
        print("数据加载成功")

        # 验证
        hive_cursor.execute("SELECT COUNT(*) FROM noveldata")
        count = hive_cursor.fetchone()[0]
        print(f"Hive表数据量: {count}")

        hive_cursor.close()
        hive_conn.close()

    except Exception as e:
        print(f"Hive错误: {e}")

    # 清理
    if os.path.exists(csv_file):
        os.remove(csv_file)
        print(f"清理临时文件: {csv_file}")

    print("\n✅ 同步完成！")


# 运行
sync_mysql_to_hive()
