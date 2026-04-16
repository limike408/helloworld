import os, sys
sys.stdout.reconfigure(encoding='utf-8')
os.chdir(r'E:\DjangoProjects\helloworld\helloworld')
sys.path.insert(0, r'E:\DjangoProjects\helloworld\helloworld')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django; django.setup()

from myApp.models import User, History
from utils.getChartData import getUserHistory

user = User.objects.get(username='1')
result = getUserHistory(user)
print(f'getUserHistory returned: {len(result)} books')
for b in result:
    t = b.get('title', '?')
    c = b.get('cover', '')[:60]
    print(f'  title={t}, cover={c}')
