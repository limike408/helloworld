import sys
sys.stdout.reconfigure(encoding='utf-8')
from myApp.models import History, User

print(f'History fields: {[f.name for f in History._meta.fields]}')
print(f'Total History records: {History.objects.count()}')
print()
for h in History.objects.all()[:10]:
    print(f'  id={h.id}, userId={h.userId}, novelId={h.novelId}, category={h.category}')
    print(f'    attrs: {[(a, getattr(h, a, None)) for a in dir(h) if not a.startswith("_") and not callable(getattr(h,a))]}')
    print()
print()
print('User records:')
for u in User.objects.all():
    h_count = History.objects.filter(userId=u.id).count()
    print(f'  id={u.id}, username={u.username}, history_count={h_count}')
