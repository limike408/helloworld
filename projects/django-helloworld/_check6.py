from myApp.models import History, User
import pandas as pd
import os

# 1. History records
print('=== History records ===')
for h in History.objects.all():
    print(f'  id={h.id}, user_id={h.user_id}, novelId={h.novelId}, count={h.count}')

# 2. CSV detailLink examples  
print()
print('=== CSV detailLink ===')
csv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'novelData.csv')
df = pd.read_csv(csv_path, encoding='utf-8')
print(f'Total CSV rows: {len(df)}')
print(f'detailLink examples:')
for i in range(3):
    dl = str(df.iloc[i]['detailLink'])
    title = df.iloc[i]['title']
    print(f'  [{i}] title={title}, detailLink={dl}')

# 3. Match
print()
print('=== Match History.novelId vs CSV ===')
for h in History.objects.all():
    nid = str(h.novelId)
    # try exact match in detailLink
    matches = df[df['detailLink'] == nid]
    if len(matches) == 0:
        # try contains
        matches = df[df['detailLink'].astype(str).str.contains(nid, na=False, regex=False)]
    print(f'  novelId={nid}: {len(matches)} matches', end='')
    if len(matches) > 0:
        print(f', title={matches.iloc[0]["title"]}')
    else:
        print()

# 4. Show collectData view
print()
print('=== collectData view code ===')
views_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'myApp', 'views.py')
with open(views_path, 'r', encoding='utf-8') as f:
    content = f.read()
idx = content.find('def collectData')
end = content.find('\ndef ', idx+5)
if end < 0: end = len(content)
print(content[idx:end])
