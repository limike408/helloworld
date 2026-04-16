import sys
sys.stdout.reconfigure(encoding='utf-8')
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'helloworld.settings')
import django
django.setup()

from myApp.models import History, User

total = History.objects.count()
print(f'Total History records: {total}')
print(f'Total User records: {User.objects.count()}')
print()

# Show first 10
for h in History.objects.all()[:10]:
    uid = h.userId if hasattr(h, 'userId') else (h.user.id if h.user else None)
    uname = h.user.username if h.user else 'NO_USER'
    print(f'  id={h.id}, userId={uid}, user={uname}, novelId={h.novelId}, title={h.title}, category={h.category}')

print()
# Check user
users = User.objects.all()[:5]
for u in users:
    h_count = History.objects.filter(user=u).count()
    print(f'User: id={u.id}, username={u.username}, history_count={h_count}')
