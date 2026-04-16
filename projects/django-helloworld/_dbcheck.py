# Standalone script - run directly with venv python
import os, sys
sys.path.insert(0, r'E:\DjangoProjects\helloworld')
sys.stdout.reconfigure(encoding='utf-8')

import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'helloworld.settings')
django.setup()

from myApp.models import User, History
import pandas as pd

print("=== Database: all users and history counts ===")
for u in User.objects.all():
    cnt = History.objects.filter(user=u).count()
    novels = [(h.novelId, h.count) for h in History.objects.filter(user=u)]
    print(f"  User(id={u.id}, username={u.username}): {cnt} history records, novels={novels}")

print()
print("=== CSV matching check ===")
csv_path = r'E:\DjangoProjects\helloworld\helloworld\novelData.csv'
df = pd.read_csv(csv_path, encoding='utf-8')
print(f"CSV total rows: {len(df)}")
# Check how many History records match CSV
all_nids = set()
for h in History.objects.all():
    all_nids.add(h.novelId)
print(f"Unique novelIds in History: {all_nids}")
matched = []
unmatched = []
for nid in all_nids:
    s = str(nid)
    m = df[df['detailLink'].astype(str).str.contains('/'+s+'.html', na=False)]
    if len(m) > 0:
        matched.append((nid, m.iloc[0]['title']))
    else:
        unmatched.append(nid)
print(f"Matched in CSV: {matched}")
print(f"Not in CSV: {unmatched}")

print()
print("=== Session key check in views.py ===")
with open(r'E:\DjangoProjects\helloworld\helloworld\myApp\views.py', 'r', encoding='utf-8') as f:
    content = f.read()
# Find login function
idx = content.find('def login')
end = content.find('\ndef ', idx+5)
login_func = content[idx:end]
# Show session-related lines
for line in login_func.split('\n'):
    if 'session' in line.lower() or 'request.' in line.lower():
        print(repr(line))
