import sys
sys.stdout.reconfigure(encoding='utf-8')
from myApp.models import History, User
fields = [f.name for f in History._meta.fields]
print(f'History fields: {fields}')
print(f'Total History records: {History.objects.count()}')
for h in History.objects.all():
    print(f'  id={h.id}, userId={h.userId}, novelId={h.novelId}, category={h.category}')
    data = {a: getattr(h, a, None) for a in fields}
    print(f'    data: {data}')
print()
print('Users:')
for u in User.objects.all():
    h_count = History.objects.filter(userId=u.id).count()
    print(f'  id={u.id}, username={u.username}, history_count={h_count}')
