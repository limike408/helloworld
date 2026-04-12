import sys
import os
sys.path.append(os.path.dirname(__file__))  # 确保能导入 utils

from utils.getChartData import getIndexData, getIndexLineChart

if __name__ == "__main__":
    print("测试 getIndexData...")
    data = getIndexData()
    print("结果:", data)
    print("\n测试 getIndexLineChart...")
    line_data = getIndexLineChart()
    print("结果:", line_data)