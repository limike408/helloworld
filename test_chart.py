import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

print("Testing getChartData...")

try:
    from utils.getChartData import getIndexData, getIndexLineChart
    print("Calling getIndexData...")
    result = getIndexData()
    print("getIndexData result:", result)
    
    print("\nCalling getIndexLineChart...")
    result2 = getIndexLineChart()
    print("getIndexLineChart result:", result2)
except Exception as e:
    print("Error:", e)
    import traceback
    traceback.print_exc()