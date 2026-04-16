import sys, os
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'E:/DjangoProjects/helloworld/helloworld')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'helloworld.settings')

import django
django.setup()

from myApp.models import History, User
import pandas as pd

# 1. History 记录
print('=== History records ===')
for h in History.objects.all():
    print(f'  id={h.id}, user_id={h.user_id}, novelId={h.novelId}, count={h.count}')

print()
# 2. CSV detailLink 示例
df = pd.read_csv('E:/DjangoProjects/helloworld/helloworld/novelData.csv', encoding='utf-8')
print(f'=== CSV detailLink examples ===')
for i in range(3):
    print(f'  row[{i}]: novelId={df.iloc[i]["title"]}, detailLink={df.iloc[i]["detailLink"]}')

print()
# 3. 尝试匹配
print('=== Matching History.novelId to CSV ===')
for h in History.objects.all():
    nid = h.novelId
    # 尝试直接匹配
    match = df[df['detailLink'].str.contains(str(nid), na=False)]
    print(f'  novelId={nid}: {len(match)} matches, title={match["title"].values if len(match)>0 else "none"}')

print()
# 4. collectData view 代码
print('=== collectData view ===')
with open('E:/DjangoProjects/helloworld/helloworld/myApp/views.py', 'r', encoding='utf-8') as f:
    content = f.read()
idx = content.find('def collectData')
end = content.find('\ndef ', idx+5)
if end < 0: end = len(content)
print(content[idx:end])
