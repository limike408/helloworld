# sparkFir_simple.py - 简化版，确保能运行
import os
import sys

# 设置 Python 路径
os.environ['JAVA_HOME'] = '/usr/lib/jvm/java-1.8.0-openjdk-1.8.0.412.b08-1.el7_9.x86_64'
os.environ['PYSPARK_PYTHON'] = sys.executable


from pyspark.sql import SparkSession
from pyspark.sql.functions import monotonically_increasing_id
from pyspark.sql.types import StructField, StructType, StringType, IntegerType, FloatType

if __name__ == "__main__":
    try:
        # 1. 检查驱动是否存在
        driver_path = "/opt/spark/jars/mysql-connector-java-8.0.28.jar"
        if not os.path.exists(driver_path):
            print(f"❌ 驱动不存在: {driver_path}")
            print("请先执行: sudo cp /tmp/mysql-connector-java-8.0.28.jar /opt/spark/jars/")
            sys.exit(1)

        print(f"✓ MySQL JDBC 驱动: {driver_path}")

        # 2. 创建 SparkSession
        print("\n正在启动 Spark...")
        spark = SparkSession.builder \
            .appName("NovelDataToMySQL") \
            .master("local[*]") \
            .config("spark.driver.bindAddress", "127.0.0.1") \
            .config("spark.driver.host", "127.0.0.1") \
            .config("spark.sql.shuffle.partitions", "2") \
            .config("spark.jars", driver_path) \
            .getOrCreate()

        print("✓ Spark 启动成功！")

        # 3. 定义 schema
        print("\n定义数据 schema...")
        schema = StructType() \
            .add("type", StringType(), nullable=True) \
            .add("title", StringType(), nullable=True) \
            .add("cover", StringType(), nullable=True) \
            .add("author", StringType(), nullable=True) \
            .add("authorImg", StringType(), nullable=True) \
            .add("authorWork", IntegerType(), nullable=True) \
            .add("authorWords", IntegerType(), nullable=True) \
            .add("authorDays", IntegerType(), nullable=True) \
            .add("monthRead", IntegerType(), nullable=True) \
            .add("monthFlower", IntegerType(), nullable=True) \
            .add("allRead", IntegerType(), nullable=True) \
            .add("allFlower", IntegerType(), nullable=True) \
            .add("wordNum", IntegerType(), nullable=True) \
            .add("updateTicket", IntegerType(), nullable=True) \
            .add("reward", FloatType(), nullable=True) \
            .add("monthTicket", IntegerType(), nullable=True) \
            .add("shareNum", IntegerType(), nullable=True) \
            .add("rate", FloatType(), nullable=True) \
            .add("startTime", StringType(), nullable=True) \
            .add("updateTime", StringType(), nullable=True) \
            .add("detailLink", StringType(), nullable=True)

        # 4. 读取 CSV
        print("\n读取 CSV 文件...")
        csv_path = "novelData.csv"
        df = spark.read \
            .format("csv") \
            .option("sep", ",") \
            .option("header", True) \
            .option("encoding", "utf-8") \
            .schema(schema=schema) \
            .load(csv_path)

        print(f"读取到 {df.count()} 行数据")

        # 5. 数据清洗
        print("\n数据清洗...")
        initial_count = df.count()
        df = df.dropDuplicates()
        df = df.na.drop()
        df = df.withColumn("id", monotonically_increasing_id())
        final_count = df.count()

        print(f"清洗前: {initial_count} 行")
        print(f"清洗后: {final_count} 行")
        print(f"去除了 {initial_count - final_count} 行")

        # 6. 显示数据
        print("\n清洗后的数据:")
        df.show(3, truncate=False)

        # 7. MySQL 配置
        print("\n配置 MySQL 连接...")
        mysql_url = "jdbc:mysql://localhost:3306/bigdata"
        mysql_properties = {
            "user": "root",
            "password": "Root@123",  # 您的密码
            "driver": "com.mysql.cj.jdbc.Driver"
        }

        print(f"URL: {mysql_url}")
        print(f"用户: {mysql_properties['user']}")

        # 8. 写入 MySQL
        print("\n正在写入 MySQL...")
        try:
            # 使用 append 模式，避免表不存在的问题
            df.write \
                .mode("append") \
                .jdbc(url=mysql_url,
                      table="novelData",
                      properties=mysql_properties)

            print("✓ 数据成功写入 MySQL！")

            # 9. 验证
            print("\n验证写入的数据...")
            result_df = spark.read \
                .jdbc(url=mysql_url,
                      table="novelData",
                      properties=mysql_properties)

            print(f"MySQL 表中的记录数: {result_df.count()}")
            result_df.show(3, truncate=False)

        except Exception as e:
            print(f"✗ 写入失败: {e}")

            # 尝试创建表
            print("\n尝试创建表并写入...")
            try:
                df.write \
                    .mode("overwrite") \
                    .option("createTableColumnTypes", """
                        id BIGINT,
                        type VARCHAR(50),
                        title VARCHAR(255),
                        cover VARCHAR(500),
                        author VARCHAR(100),
                        authorImg VARCHAR(500),
                        authorWork INT,
                        authorWords INT,
                        authorDays INT,
                        monthRead INT,
                        monthFlower INT,
                        allRead INT,
                        allFlower INT,
                        wordNum INT,
                        updateTicket INT,
                        reward FLOAT,
                        monthTicket INT,
                        shareNum INT,
                        rate FLOAT,
                        startTime VARCHAR(50),
                        updateTime VARCHAR(50),
                        detailLink VARCHAR(500)
                    """) \
                    .jdbc(url=mysql_url,
                          table="novelData",
                          properties=mysql_properties)

                print("✓ 表创建并数据写入成功！")

            except Exception as e2:
                print(f"✗ 创建表也失败: {e2}")
                print("\n请手动创建表:")
                print("""
mysql -u root -pRoot@123 -e "
USE bigdata;
DROP TABLE IF EXISTS novelData;
CREATE TABLE novelData (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    type VARCHAR(50),
    title VARCHAR(255),
    cover VARCHAR(500),
    author VARCHAR(100),
    authorImg VARCHAR(500),
    authorWork INT,
    authorWords INT,
    authorDays INT,
    monthRead INT,
    monthFlower INT,
    allRead INT,
    allFlower INT,
    wordNum INT,
    updateTicket INT,
    reward FLOAT,
    monthTicket INT,
    shareNum INT,
    rate FLOAT,
    startTime VARCHAR(50),
    updateTime VARCHAR(50),
    detailLink VARCHAR(500)
);"
                """)

        # 10. 关闭 Spark
        spark.stop()

        print("\n" + "=" * 60)
        print("✅ 任务完成！")
        print("=" * 60)

    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)
