import sys, os
sys.stdout.reconfigure(encoding='utf-8')
os.chdir(r'E:\DjangoProjects\helloworld\helloworld')
sys.path.insert(0, r'E:\DjangoProjects\helloworld\helloworld')

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()

from myApp.models import User
from utils.getChartData import getUserHistory

user = User.objects.get(username='1')
result = getUserHistory(user)

out = []
out.append(f"Books count: {len(result)}\n")
for i, b in enumerate(result):
    out.append(f"=== Book {i+1} ===")
    for key in sorted(b.keys()):
        val = b[key]
        out.append(f"  {key}: {repr(val)[:150]}")
    out.append("")

with open(r'E:\DjangoProjects\helloworld\helloworld\_book_fields.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))

print("Done - wrote _book_fields.txt")
