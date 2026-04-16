#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import traceback
from pyspark.sql import SparkSession
from pyspark.sql.window import Window
import pyspark.sql.functions as F

# 设置环境变量（根据需要调整路径）
os.environ['JAVA_HOME'] = '/usr/lib/jvm/java-1.8.0-openjdk-1.8.0.412.b08-1.el7_9.x86_64'
os.environ['PYSPARK_PYTHON'] = sys.executable


def getnovelData(spark):
    """从CSV文件读取原始数据"""
    novelData = spark.read \
        .option("header", "true") \
        .option("inferSchema", "true") \
        .option("encoding", "utf-8") \
        .csv("novelData.csv")
    return novelData


# 需求1: 总阅读量Top10
def getTopRead(spark, novelData):
    TopRead = novelData.select("title", "author", "allRead", "type") \
        .orderBy(F.desc("allRead")) \
        .limit(10)
    return TopRead


# 需求2: 总赞赏Top10
def getTopReward(spark, novelData):
    TopReward = novelData.select("title", "author", "reward", "type") \
        .orderBy(F.desc("reward")) \
        .limit(10)
    return TopReward


# 需求3: 各类型平均阅读量
def gettypeAvgRead(spark, novelData):
    typeAvgRead = novelData.groupBy("type") \
        .agg(F.avg("allRead").alias("avg_read")) \
        .orderBy(F.desc("avg_read"))
    return typeAvgRead


# 需求4: 最高月票Top10
def getTopMTicket(spark, novelData):
    TopMTicket = novelData.select("title", "author", "monthTicket", "type") \
        .orderBy(F.desc("monthTicket")) \
        .limit(10)
    return TopMTicket


# 需求5: 各类型最大阅读和鲜花
def getnovelTypeMRF(spark, novelData):
    # 检查列是否存在
    if "allFlower" not in novelData.columns:
        print("警告: 数据集中不存在 'allFlower' 列，无法完成需求5。")
        return spark.createDataFrame([], ["type", "title", "author", "allRead", "allFlower"])
    # 先按类型分组，找到最大阅读量
    max_read = novelData.groupBy("type") \
        .agg(F.max("allRead").alias("max_read"))

    # 找到对应的鲜花数
    novelTypeMRF = novelData.alias("n1") \
        .join(max_read.alias("n2"),
              (F.col("n1.type") == F.col("n2.type")) &
              (F.col("n1.allRead") == F.col("n2.max_read"))) \
        .select("n1.type", "n1.title", "n1.author", "n1.allRead", "n1.allFlower") \
        .orderBy(F.desc("n1.allRead"))
    return novelTypeMRF


# 需求6: 各类型最大分享
def getnovelMaxshareNum(spark, novelData):
    if "shareNum" not in novelData.columns:
        print("警告: 数据集中不存在 'shareNum' 列，无法完成需求6。")
        return spark.createDataFrame([], ["type", "title", "author", "shareNum"])
    # 先按类型分组，找到最大分享数
    max_shareNum = novelData.groupBy("type") \
        .agg(F.max("shareNum").alias("max_shareNum"))

    # 找到对应的记录
    novelMaxshareNum = novelData.alias("n1") \
        .join(max_shareNum.alias("n2"),
              (F.col("n1.type") == F.col("n2.type")) &
              (F.col("n1.shareNum") == F.col("n2.max_shareNum"))) \
        .select("n1.type", "n1.title", "n1.author", "n1.shareNum") \
        .orderBy(F.desc("n1.shareNum"))
    return novelMaxshareNum


# 需求7: 各类型小说数量
def getnoveltype(spark, novelData):
    noveltype = novelData.groupBy("type") \
        .agg(F.count("*").alias("count")) \
        .orderBy(F.desc("count"))
    return noveltype


# 需求8: 阅读量分布
def getnovelReadRange(spark, novelData):
    novelReadRange = novelData.select(
        F.when(F.col("allRead") < 10000, "0-1万")
        .when((F.col("allRead") >= 10000) & (F.col("allRead") < 100000), "1-10万")
        .when((F.col("allRead") >= 100000) & (F.col("allRead") < 1000000), "10-100万")
        .when((F.col("allRead") >= 1000000) & (F.col("allRead") < 10000000), "100-1000万")
        .otherwise("1000万以上").alias("read_range")
    ).groupBy("read_range") \
        .agg(F.count("*").alias("count")) \
        .orderBy("read_range")
    return novelReadRange


# 需求9: 字数分布
def getnovelWordNumRange(spark, novelData):
    novelWordNumRange = novelData.select(
        F.when(F.col("wordNum") < 100000, "0-10万")
        .when((F.col("wordNum") >= 100000) & (F.col("wordNum") < 500000), "10-50万")
        .when((F.col("wordNum") >= 500000) & (F.col("wordNum") < 1000000), "50-100万")
        .when((F.col("wordNum") >= 1000000) & (F.col("wordNum") < 2000000), "100-200万")
        .otherwise("200万以上").alias("word_range")
    ).groupBy("word_range") \
        .agg(F.count("*").alias("count")) \
        .orderBy("word_range")
    return novelWordNumRange


# 需求10: 各类型鲜花Top
def getnovelallFlowerTop(spark, novelData):
    if "allFlower" not in novelData.columns:
        print("警告: 数据集中不存在 'allFlower' 列，无法完成需求10。")
        return spark.createDataFrame([], ["type", "title", "author", "allFlower"])
    # 使用窗口函数按类型分区，按鲜花数排序
    window_spec = Window.partitionBy("type").orderBy(F.desc("allFlower"))

    novelallFlowerTop = novelData.withColumn("rank", F.row_number().over(window_spec)) \
        .filter(F.col("rank") == 1) \
        .select("type", "title", "author", "allFlower") \
        .orderBy(F.desc("allFlower"))
    return novelallFlowerTop


# 需求11: 作者创作天数Top10
def getauthorDayTop(spark, novelData):
    if "updateTime" in novelData.columns:
        # 将updateTime转换为日期格式，如果转换失败则置为null
        novelData_with_date = novelData.withColumn(
            "update_date",
            F.to_date(F.col("updateTime"), "yyyy-MM-dd")
        ).filter(F.col("update_date").isNotNull())

        # 按作者分组，计算创作天数（去重后的日期数）
        authorDayTop = novelData_with_date.groupBy("author") \
            .agg(F.countDistinct("update_date").alias("创作天数")) \
            .orderBy(F.desc("创作天数")) \
            .limit(10)
    else:
        print("警告: 数据集中不存在 'updateTime' 列，使用作品数作为创作天数近似统计。")
        # 如果没有updateTime字段，使用作品数代替
        authorDayTop = novelData.groupBy("author") \
            .agg(F.count("*").alias("创作天数（作品数）")) \
            .orderBy(F.desc("创作天数（作品数）")) \
            .limit(10)
    return authorDayTop


# 需求12: 各类型作者最大字数
def getauthorMaxWord(spark, novelData):
    # 按类型和作者分组，计算总字数
    author_type_words = novelData.groupBy("type", "author") \
        .agg(F.sum("wordNum").alias("total_words"))

    # 按类型分组，找到最大字数的作者
    window_spec = Window.partitionBy("type").orderBy(F.desc("total_words"))

    authorMaxWord = author_type_words.withColumn("rank", F.row_number().over(window_spec)) \
        .filter(F.col("rank") == 1) \
        .select("type", "author", "total_words") \
        .orderBy(F.desc("total_words"))
    return authorMaxWord


# 需求13: 月度统计
def getnovelMonthCount(spark, novelData):
    if "updateTime" in novelData.columns:
        # 提取年月，转换失败的行将被过滤
        novelData_with_month = novelData.withColumn(
            "month",
            F.date_format(F.to_date(F.col("updateTime"), "yyyy-MM-dd"), "yyyy-MM")
        ).filter(F.col("month").isNotNull())

        novelMonthCount = novelData_with_month.groupBy("month") \
            .agg(F.count("*").alias("count")) \
            .orderBy("month")
    else:
        print("警告: 数据集中不存在 'updateTime' 列，无法完成需求13。")
        novelMonthCount = spark.createDataFrame([], ["month", "count"])
    return novelMonthCount


# 需求14: 月度最大阅读
def getnovelMonthRead(spark, novelData):
    if "updateTime" in novelData.columns:
        # 提取年月
        novelData_with_month = novelData.withColumn(
            "month",
            F.date_format(F.to_date(F.col("updateTime"), "yyyy-MM-dd"), "yyyy-MM")
        ).filter(F.col("month").isNotNull())

        # 按月份分组，找到最大阅读量
        max_read_by_month = novelData_with_month.groupBy("month") \
            .agg(F.max("allRead").alias("max_read"))

        # 找到对应的记录
        novelMonthRead = novelData_with_month.alias("n1") \
            .join(max_read_by_month.alias("n2"),
                  (F.col("n1.month") == F.col("n2.month")) &
                  (F.col("n1.allRead") == F.col("n2.max_read"))) \
            .select("n1.month", "n1.title", "n1.author", "n1.allRead") \
            .orderBy("n1.month")
    else:
        print("警告: 数据集中不存在 'updateTime' 列，无法完成需求14。")
        novelMonthRead = spark.createDataFrame([], ["month", "title", "author", "allRead"])
    return novelMonthRead


# 需求15: 年度最大阅读
def getnovelYearRead(spark, novelData):
    if "updateTime" in novelData.columns:
        # 提取年份
        novelData_with_year = novelData.withColumn(
            "year",
            F.year(F.to_date(F.col("updateTime"), "yyyy-MM-dd"))
        ).filter(F.col("year").isNotNull())

        # 按年份分组，找到最大阅读量
        max_read_by_year = novelData_with_year.groupBy("year") \
            .agg(F.max("allRead").alias("max_read"))

        # 找到对应的记录
        novelYearRead = novelData_with_year.alias("n1") \
            .join(max_read_by_year.alias("n2"),
                  (F.col("n1.year") == F.col("n2.year")) &
                  (F.col("n1.allRead") == F.col("n2.max_read"))) \
            .select("n1.year", "n1.title", "n1.author", "n1.allRead") \
            .orderBy("n1.year")
    else:
        print("警告: 数据集中不存在 'updateTime' 列，无法完成需求15。")
        novelYearRead = spark.createDataFrame([], ["year", "title", "author", "allRead"])
    return novelYearRead


def main():
    """主函数：执行所有需求分析"""
    try:
        # 创建SparkSession
        spark = SparkSession.builder \
            .appName("NovelDataAnalysis") \
            .master("local[*]") \
            .config("spark.driver.bindAddress", "127.0.0.1") \
            .config("spark.driver.host", "127.0.0.1") \
            .config("spark.sql.shuffle.partitions", "2") \
            .getOrCreate()

        print("✓ Spark 启动成功！")

        # 读取数据
        print("\n读取数据...")
        novelData = getnovelData(spark)
        print(f"数据行数: {novelData.count()}")
        print("数据列名:", novelData.columns)
        print("\n数据预览:")
        novelData.show(5, truncate=False)

        # 执行所有需求
        functions = [
            ("需求1: 总阅读量Top10", getTopRead),
            ("需求2: 总赞赏Top10", getTopReward),
            ("需求3: 各类型平均阅读量", gettypeAvgRead),
            ("需求4: 最高月票Top10", getTopMTicket),
            ("需求5: 各类型最大阅读和鲜花", getnovelTypeMRF),
            ("需求6: 各类型最大分享", getnovelMaxshareNum),
            ("需求7: 各类型小说数量", getnoveltype),
            ("需求8: 阅读量分布", getnovelReadRange),
            ("需求9: 字数分布", getnovelWordNumRange),
            ("需求10: 各类型鲜花Top", getnovelallFlowerTop),
            ("需求11: 作者创作天数Top10", getauthorDayTop),
            ("需求12: 各类型作者最大字数", getauthorMaxWord),
            ("需求13: 月度统计", getnovelMonthCount),
            ("需求14: 月度最大阅读", getnovelMonthRead),
            ("需求15: 年度最大阅读", getnovelYearRead),
        ]

        for name, func in functions:
            print("\n" + "=" * 60)
            print(name)
            print("=" * 60)
            result = func(spark, novelData)
            if result.count() > 0:
                result.show(truncate=False)
            else:
                print("无数据或列缺失，跳过显示。")

        # 关闭Spark
        spark.stop()
        print("\n" + "=" * 60)
        print("✅ 所有分析任务执行完毕！")
        print("=" * 60)

    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        traceback.print_exc()


if __name__ == "__main__":
    main()