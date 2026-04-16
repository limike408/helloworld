import sys, os
sys.path.insert(0, r'E:\DjangoProjects\helloworld\helloworld')
sys.stdout.reconfigure(encoding='utf-8')
os.environ['DJANGO_SETTINGS_MODULE'] = 'helloworld.settings'

import django
django.setup()

from myApp.models import User, History
import pandas as pd

# 1. All users and their history
for u in User.objects.all():
    hist = History.objects.filter(user=u)
    novels = [(h.novelId, h.count) for h in hist]
    print("User(id=%s, name=%s): %s records %s" % (u.id, u.username, len(novels), novels))

# 2. CSV matching
csv_path = r'E:\DjangoProjects\helloworld\helloworld\novelData.csv'
df = pd.read_csv(csv_path, encoding='utf-8')
print("CSV rows: %s" % len(df))

all_nids = set(h.novelId for h in History.objects.all())
for nid in all_nids:
    s = str(nid)
    m = df[df['detailLink'].astype(str).str.contains('/'+s+'.html', na=False)]
    if len(m) > 0:
        print("OK: novelId=%s -> %s" % (nid, m.iloc[0]['title']))
    else:
        print("MISS: novelId=%s NOT in CSV" % nid)

# 3. Session key in login function
with open(r'E:\DjangoProjects\helloworld\helloworld\myApp\views.py', 'r', encoding='utf-8') as f:
    content = f.read()
idx = content.find('def login')
end = content.find('\ndef ', idx+5)
login_func = content[idx:end]
print("\n=== login session key ===")
for line in login_func.split('\n'):
    if 'session' in line.lower():
        print(repr(line))
