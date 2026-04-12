# sparkAna_complete.py
import os
import sys
from pyspark.sql import SparkSession
from pyspark.sql.functions import monotonically_increasing_id
from pyspark.sql.types import StructField,StructType,StringType,IntegerType,FloatType
from pyspark.sql.functions import count,avg,regexp_extract,max,month,year
import pyspark.sql.functions as F
# 设置环境变量
os.environ['JAVA_HOME'] = '/usr/lib/jvm/java-1.8.0-openjdk-1.8.0.412.b08-1.el7_9.x86_64'
os.environ['PYSPARK_PYTHON'] = sys.executable


from pyspark.sql import SparkSession
from pyspark.sql.functions import col, desc, avg, sum, count, round, min, max

if __name__ == "__main__":
    try:
        # 创建 SparkSession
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
        df = spark.read \
            .format("csv") \
            .option("sep", ",") \
            .option("header", True) \
            .option("encoding", "utf-8") \
            .option("inferSchema", "true") \
            .load("novelData.csv")

        print(f"数据行数: {df.count()}")
        print(f"数据列数: {len(df.columns)}")
        print("\n数据schema:")
        df.printSchema()

        # 显示前5行
        print("\n数据预览:")
        df.show(5, truncate=False)

        # 数据分析
        print("\n" + "=" * 60)
        print("数据分析结果")
        print("=" * 60)

        # 1. 各类型小说数量统计
        print("\n1. 各类型小说数量统计:")

        
        result1 = df.groupBy("type").count().orderBy(desc("count"))
        result1.show(truncate=False)

        # 2. 阅读量分析
        print("\n2. 阅读量分析:")
        result2 = df.select(
            round(avg("allRead"), 0).alias("平均总阅读量"),
            round(avg("monthRead"), 0).alias("平均月阅读量"),
            sum("allRead").alias("总阅读量")
        )
        result2.show()

        # 3. 作者分析
        print("\n3. 最活跃的作者（作品数最多）:")
        result3 = df.groupBy("author").agg(
            count("*").alias("作品数"),
            round(avg("allRead"), 0).alias("平均阅读量"),
            sum("allRead").alias("总阅读量")
        ).orderBy(desc("作品数"))
        result3.show(10, truncate=False)

        # 4. 字数分析
        print("\n4. 字数分析:")
        result4 = df.select(
            round(avg("wordNum"), 0).alias("平均字数"),
            sum("wordNum").alias("总字数")
        )
        result4.show()

        # 5. 打赏分析
        print("\n5. 打赏分析:")
        result5 = df.select(
            round(avg("reward"), 2).alias("平均打赏"),
            sum("reward").alias("总打赏")
        )
        result5.show()

        # 6. 评分分析
        print("\n6. 评分分析:")
        result6 = df.select(
            avg("rate").alias("平均评分"),
            count("*").alias("评分作品数")
        )
        result6.show()

        # 7. 时间分析
        print("\n7. 更新时间分析:")
        result7 = df.groupBy("updateTime").count().orderBy(desc("count"))
        result7.show(10, truncate=False)

        # 8. 创建临时视图用于SQL查询
        df.createOrReplaceTempView("novels")

        print("\n8. 使用SQL查询:")

        # 查询阅读量最高的10本小说（去重）
        result8 = spark.sql("""
            SELECT DISTINCT title, author, allRead, type 
            FROM novels 
            ORDER BY allRead DESC 
            LIMIT 10
        """)
        print("阅读量最高的10本小说（去重）:")
        result8.show(truncate=False)

        # 查询各类型平均阅读量
        result9 = spark.sql("""
            SELECT type, 
                   COUNT(*) as book_count,
                   AVG(allRead) as avg_read,
                   SUM(allRead) as total_read
            FROM novels
            GROUP BY type
            ORDER BY avg_read DESC
        """)
        print("\n各类型平均阅读量:")
        result9.show(truncate=False)

        # 更多SQL分析
        print("\n9. 更多分析:")

        # 字数最多的10本小说（去重）
        result10 = spark.sql("""
            SELECT DISTINCT title, author, wordNum, type
            FROM novels
            ORDER BY wordNum DESC
            LIMIT 10
        """)
        print("字数最多的10本小说（去重）:")
        result10.show(truncate=False)

        # 打赏最多的10本小说（去重）
        result11 = spark.sql("""
            SELECT DISTINCT title, author, reward, type
            FROM novels
            ORDER BY reward DESC
            LIMIT 10
        """)
        print("\n打赏最多的10本小说（去重）:")
        result11.show(truncate=False)

        # 月票最多的10本小说（去重）
        result12 = spark.sql("""
            SELECT DISTINCT title, author, monthTicket, type
            FROM novels
            ORDER BY monthTicket DESC
            LIMIT 10
        """)
        print("\n月票最多的10本小说（去重）:")
        result12.show(truncate=False)

        # 作者作品统计（去重）
        print("\n10. 作者作品统计（去重后）:")
        # 先去除重复数据
        df_distinct = df.dropDuplicates(["title", "author"])
        df_distinct.createOrReplaceTempView("novels_distinct")

        author_summary = spark.sql("""
            SELECT 
                author,
                COUNT(*) as book_count,
                AVG(allRead) as avg_read,
                SUM(allRead) as total_read,
                AVG(wordNum) as avg_words,
                SUM(wordNum) as total_words,
                AVG(reward) as avg_reward,
                SUM(reward) as total_reward
            FROM novels_distinct
            GROUP BY author
            HAVING COUNT(*) > 1
            ORDER BY book_count DESC, total_read DESC
            LIMIT 15
        """)
        author_summary.show(truncate=False)

        # 11. 数据质量检查
        print("\n11. 数据质量检查:")

        # 检查空值
        null_counts = {}
        for column in df.columns:
            null_count = df.filter(col(column).isNull()).count()
            if null_count > 0:
                null_counts[column] = null_count

        if null_counts:
            print("存在空值的列:")
            for col_name, count in null_counts.items():
                print(f"  {col_name}: {count} 个空值")
        else:
            print("✓ 没有空值")

        # 检查重复行
        duplicate_count = df.count() - df.dropDuplicates().count()
        if duplicate_count > 0:
            print(f"⚠ 存在 {duplicate_count} 行重复数据")
            print(f"  原始数据: {df.count()} 行")
            print(f"  去重后: {df.dropDuplicates().count()} 行")
        else:
            print("✓ 没有重复数据")

        # 检查数值范围
        print("\n数值范围检查:")
        numeric_columns = ['allRead', 'monthRead', 'wordNum', 'reward', 'monthTicket']

        for col_name in numeric_columns:
            if col_name in df.columns:
                # 修复：使用正确的列引用方式
                stats = df.select(
                    min(col(col_name)).alias("min"),
                    max(col(col_name)).alias("max"),
                    avg(col(col_name)).alias("avg")
                ).collect()[0]

                # 格式化输出
                if col_name in ['reward']:
                    print(
                        f"  {col_name}: 最小值={stats['min']:.2f}, 最大值={stats['max']:.2f}, 平均值={stats['avg']:.2f}")
                else:
                    print(f"  {col_name}: 最小值={stats['min']}, 最大值={stats['max']}, 平均值={stats['avg']:.2f}")

        # 12. 数据洞察
        print("\n12. 数据洞察:")

        # 计算去重后的统计数据
        df_unique = df.dropDuplicates(["title", "author"])

        # 各类型占比
        type_dist = df_unique.groupBy("type").count()
        total_books = df_unique.count()

        print(f"去重后总小说数: {total_books}")
        print("各类型占比:")
        for row in type_dist.collect():
            percentage = (row['count'] / total_books) * 100
            print(f"  {row['type']}: {row['count']} 本 ({percentage:.1f}%)")

        # 阅读量分布
        print("\n阅读量分布:")
        result13 = df_unique.select(
            (col("allRead") / 10000).cast("int").alias("read_10k")
        ).groupBy("read_10k").count().orderBy("read_10k")

        print("阅读量（万）区间分布:")
        for row in result13.collect():
            if row['count'] > 0:
                print(f"  {row['read_10k']}万-{row['read_10k'] + 1}万: {row['count']} 本")

        # 字数分布
        print("\n字数分布:")
        result14 = df_unique.select(
            (col("wordNum") / 10000).cast("int").alias("word_10k")
        ).groupBy("word_10k").count().orderBy("word_10k")

        print("字数（万）区间分布:")
        for row in result14.collect():
            if row['count'] > 0:
                print(f"  {row['word_10k']}万-{row['word_10k'] + 1}万: {row['count']} 本")
        #需求15
        print("\n字数分布:")
        result14 = df_unique.select(
            (col("wordNum") / 10000).cast("int").alias("word_10k")
        ).groupBy("word_10k").count().orderBy("word_10k")

        print("字数（万）区间分布:")
        for row in result14.collect():
            if row['count'] > 0:
                print(f"  {row['word_10k']}万-{row['word_10k'] + 1}万: {row['count']} 本")

        # 13. 保存分析结果
        print("\n13. 保存分析结果...")

        # 创建输出目录
        import os

        os.makedirs("analysis_results", exist_ok=True)

        # 保存各类型统计
        result1.write \
            .mode("overwrite") \
            .option("header", "true") \
            .csv("analysis_results/result1")

        # 保存作者统计
        result3.write \
            .mode("overwrite") \
            .option("header", "true") \
            .csv("analysis_results/result3")

        # 保存去重后的数据
        df_unique.write \
            .mode("overwrite") \
            .option("header", "true") \
            .csv("analysis_results/novels_unique")

        print("✓ 分析结果已保存到 analysis_results/ 目录")

        # 14. 生成分析报告
        print("\n" + "=" * 60)
        print("📊 分析报告摘要")
        print("=" * 60)

        # 收集关键指标
        total_books_unique = df_unique.count()
        total_read = result2.collect()[0]["总阅读量"]
        total_words = result4.collect()[0]["总字数"]
        total_reward = result5.collect()[0]["总打赏"]

        print(f"1. 数据总量:")
        print(f"   - 原始数据: {df.count()} 行")
        print(f"   - 去重后: {total_books_unique} 本小说")
        print(f"   - 重复数据: {duplicate_count} 行 ({duplicate_count / df.count() * 100:.1f}%)")

        print(f"\n2. 类型分布:")
        type_data = result1.collect()
        for row in type_data:
            print(f"   - {row['type']}: {row['count']} 本")

        print(f"\n3. 关键指标:")
        print(f"   - 总阅读量: {total_read:,}")
        print(f"   - 总字数: {total_words:,}")
        print(f"   - 总打赏: {total_reward:,.2f}")
        print(f"   - 平均每本阅读量: {total_read / total_books_unique:,.0f}")
        print(f"   - 平均每本字数: {total_words / total_books_unique:,.0f}")

        print(f"\n4. 作者统计:")
        print(f"   - 作者总数: {df.select('author').distinct().count()}")
        print(f"   - 最多产作者: {result3.collect()[0]['author']} ({result3.collect()[0]['作品数']} 本)")

        print(f"\n5. 数据质量:")
        print(f"   - 空值检查: {'通过' if not null_counts else '存在问题'}")
        print(f"   - 重复数据: {duplicate_count} 行")
        print(f"   - 评分数据: 全部为0（可能需要检查数据源）")

        # 关闭Spark
        spark.stop()

        print("\n" + "=" * 60)
        print("✅ 数据分析完成！")
        print("=" * 60)

    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback

        traceback.print_exc()
